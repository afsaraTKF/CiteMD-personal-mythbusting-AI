"""Checkpointed GPU inference. Resume requires identical frozen inputs, prompts and sampling."""
import argparse
import importlib.metadata
import json
import os
import platform
import subprocess
import time
from pathlib import Path

from common import HERE, digest, dump, messages, parse, read_jsonl, settings, unique, verify_inputs, write_csv, write_jsonl


def output(command):
    return subprocess.check_output(command, text=True).strip()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stage", choices=("rag", "stance", "noise", "ablation"), required=True)
    p.add_argument("--batch-size", type=int, default=16)
    p.add_argument("--max-model-len", type=int, default=8192)
    p.add_argument("--resume", action="store_true")
    a = p.parse_args()
    verify_inputs()
    os.environ["VLLM_USE_FLASHINFER_SAMPLER"] = "0"
    import torch
    from transformers import AutoTokenizer
    from vllm import LLM, SamplingParams
    if not torch.cuda.is_available():
        raise RuntimeError("Inference requires an allocated GPU")
    source = HERE / "inputs/requests" / (a.stage + ".jsonl")
    rows = read_jsonl(source)
    unique(rows)
    model = json.loads((HERE / "inputs/model_manifest.json").read_text())
    tokenizer = AutoTokenizer.from_pretrained(model["local_path"], local_files_only=True, trust_remote_code=False)
    template = {"enable_thinking": False}
    prompts = [tokenizer.apply_chat_template(messages(r, a.stage), tokenize=False, add_generation_prompt=True, **template) for r in rows]
    lengths = [len(tokenizer.encode(text, add_special_tokens=False)) for text in prompts]
    sample = settings(a.stage)
    if max(lengths) + sample["max_tokens"] > a.max_model_len:
        raise ValueError("Context overflow; never silently truncate an evidence bag")
    dest = HERE / "runs" / a.stage
    dest.mkdir(parents=True, exist_ok=True)
    raw = dest / "predictions.jsonl"
    sources = {name: digest(HERE / name) for name in ("run.py", "common.py")}
    manifest = dict(stage=a.stage, protocol="evidence_v1", model=model["model"], revision=model["revision"],
                    input_sha256=digest(source), freeze_sha256=digest(HERE / "inputs/freeze.json"), source_sha256=sources,
                    sampling=sample, template_kwargs=template, prompt_bundle_sha256=__import__("hashlib").sha256(json.dumps(prompts, ensure_ascii=False).encode()).hexdigest(),
                    n=len(rows), max_input_tokens=max(lengths), batch_size=a.batch_size, max_model_len=a.max_model_len,
                    dtype="bfloat16", quantization=None, tensor_parallel_size=1, enforce_eager=True,
                    gpu_memory_utilization=0.85, language_model_only=True, enable_prefix_caching=True,
                    gdn_prefill_backend="triton", sampler_backend="pytorch", python=platform.python_version(),
                    versions={x: importlib.metadata.version(x) for x in ("vllm", "torch", "transformers", "tokenizers")},
                    hostname=platform.node(), gpu=output(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"]),
                    git_commit=output(["git", "rev-parse", "HEAD"]), slurm_job_id=os.getenv("SLURM_JOB_ID"),
                    complete=False, resume_history=[])
    previous = None
    completed = 0
    if raw.exists():
        if not a.resume:
            raise FileExistsError(raw)
        previous = json.loads((dest / "manifest.json").read_text())
        for key in ("input_sha256", "freeze_sha256", "source_sha256", "sampling", "template_kwargs", "prompt_bundle_sha256", "batch_size", "max_model_len", "revision"):
            if manifest[key] != previous[key]:
                raise ValueError("Changed resume contract: " + key)
        existing = read_jsonl(raw)
        unique(existing)
        completed = len(existing)
        if [r["uid"] for r in existing] != [r["uid"] for r in rows[:completed]]:
            raise ValueError("Existing predictions are not the expected prefix")
        if previous["complete"]:
            if completed != len(rows) or digest(raw) != previous["predictions_sha256"]:
                raise ValueError("Completed run modified")
            print("Verified complete:", a.stage, flush=True)
            return
        manifest["resume_history"] = previous["resume_history"] + [dict(completed=completed, previous_job=previous["slurm_job_id"])]
    write_jsonl(dest / "prompts.jsonl", [dict(uid=r["uid"], messages=messages(r, a.stage), prompt=t) for r, t in zip(rows, prompts)])
    dump(dest / "manifest.json", manifest)
    start = time.monotonic()
    llm = LLM(model=model["local_path"], tokenizer=model["local_path"], dtype="bfloat16", trust_remote_code=False,
              tensor_parallel_size=1, max_model_len=a.max_model_len, gpu_memory_utilization=0.85,
              max_num_seqs=a.batch_size, seed=42, enforce_eager=True, language_model_only=True,
              enable_prefix_caching=True, gdn_prefill_backend="triton")
    manifest["load_seconds"] = time.monotonic() - start
    began = time.monotonic()
    with raw.open("a" if raw.exists() else "x", encoding="utf-8") as stream:
        for offset in range(completed, len(rows), a.batch_size):
            tick = time.monotonic()
            batch = rows[offset:offset + a.batch_size]
            results = llm.generate(prompts[offset:offset + a.batch_size], SamplingParams(**sample), use_tqdm=False)
            if len(results) != len(batch):
                raise ValueError("Missing generation results")
            for row, result in zip(batch, results):
                candidate = result.outputs[0]
                answer, error = parse(candidate.text, candidate.finish_reason, a.stage, [p["pid"] for p in row["passages"]])
                record = dict(uid=row["uid"], cid=row["cid"], condition=row["condition"], pid=row.get("pid"),
                              prediction=(answer.get("stance", answer.get("label")) if answer else "INVALID"),
                              confidence=answer["confidence"] if answer else None, reason=answer["reason"] if answer else None,
                              supporting_pids=answer.get("supporting_pids", []) if answer else [],
                              refuting_pids=answer.get("refuting_pids", []) if answer else [],
                              unshown_citation_ids=answer.get("unshown_citation_ids", []) if answer else [],
                              parse_error=error, finish_reason=candidate.finish_reason, input_tokens=len(result.prompt_token_ids),
                              output_tokens=len(candidate.token_ids), batch_seconds=time.monotonic() - tick, raw_output=candidate.text)
                stream.write(json.dumps(record, ensure_ascii=False, allow_nan=False) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
            print(a.stage, min(offset + len(batch), len(rows)), "/", len(rows), flush=True)
    records = read_jsonl(raw)
    unique(records)
    assert len(records) == len(rows)
    columns = ["uid", "cid", "pid", "condition", "prediction", "confidence", "reason", "parse_error", "finish_reason", "input_tokens", "output_tokens"]
    write_csv(dest / "predictions.csv", records, columns)
    if a.stage == "stance":
        write_csv(dest / "llm_stance.csv", [dict(r, stance=r["prediction"]) for r in records], ["cid", "pid", "stance", "confidence", "parse_error"])
    manifest.update(complete=True, generation_seconds=time.monotonic() - began, predictions_sha256=digest(raw),
                    total_seconds=time.monotonic() - start, prompts_sha256=digest(dest / "prompts.jsonl"),
                    invalid_outputs=sum(r["parse_error"] is not None for r in records))
    dump(dest / "manifest.json", manifest)
    print(json.dumps(manifest, indent=2), flush=True)


if __name__ == "__main__":
    main()

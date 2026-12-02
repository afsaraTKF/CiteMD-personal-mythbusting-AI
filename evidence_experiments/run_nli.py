"""Pinned complete NLI reproduction. Original unpinned upstream scores are retained separately."""
import importlib.metadata
import json
import math
import os
import platform
import subprocess
import time

from common import HERE, digest, dump, read_jsonl, unique, verify_inputs, write_csv


def main():
    verify_inputs()
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    if not torch.cuda.is_available():
        raise RuntimeError("Use an allocated GPU")
    torch.set_num_threads(8)
    spec = json.loads((HERE / "nli_model_manifest.json").read_text())
    from pathlib import Path
    for item in spec["files"]:
        if digest(Path(spec["local_path"]) / item["name"]) != item["sha256"]:
            raise ValueError("NLI model file changed")
    rows = read_jsonl(HERE / "inputs/requests/stance.jsonl")
    directory = HERE / "runs/nli"
    directory.mkdir(parents=True, exist_ok=True)
    raw = directory / "predictions.jsonl"
    manifest = dict(model=spec["model"], revision=spec["revision"], n=len(rows),
                    input_sha256=digest(HERE / "inputs/requests/stance.jsonl"),
                    model_manifest_sha256=digest(HERE / "nli_model_manifest.json"),
                    source_sha256={s: digest(HERE / s) for s in ("run_nli.py", "common.py")},
                    premise="passage", hypothesis="claim", max_length=512, truncation="only_first", batch_size=32,
                    dtype="float16", device="cuda", complete=False, python=platform.python_version(),
                    versions={x: importlib.metadata.version(x) for x in ("torch", "transformers", "tokenizers")},
                    slurm_job_id=os.getenv("SLURM_JOB_ID"), hostname=platform.node(),
                    gpu=subprocess.check_output(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"], text=True).strip())
    completed = 0
    if raw.exists():
        old = json.loads((directory / "manifest.json").read_text())
        for key in ("input_sha256", "model_manifest_sha256", "source_sha256", "max_length", "dtype", "batch_size"):
            if old[key] != manifest[key]:
                raise ValueError("NLI resume changed: " + key)
        records = read_jsonl(raw)
        unique(records)
        completed = len(records)
        assert [r["uid"] for r in records] == [r["uid"] for r in rows[:completed]]
        if old["complete"]:
            assert completed == len(rows) and digest(raw) == old["predictions_sha256"]
            print("Verified complete NLI run", flush=True)
            return
    dump(directory / "manifest.json", manifest)
    start = time.monotonic()
    tok = AutoTokenizer.from_pretrained(spec["local_path"], local_files_only=True, trust_remote_code=False)
    model = AutoModelForSequenceClassification.from_pretrained(spec["local_path"], local_files_only=True,
                                                             trust_remote_code=False).cuda().half().eval()
    mapping = {"entailment": "Supports", "contradiction": "Refutes", "neutral": "Neutral"}
    index = {mapping[v.lower()]: int(k) for k, v in model.config.id2label.items()}
    assert set(index) == set(mapping.values())
    manifest["id2label"] = model.config.id2label
    manifest["load_seconds"] = time.monotonic() - start
    began = time.monotonic()
    with raw.open("a" if raw.exists() else "x", encoding="utf-8") as stream, torch.inference_mode():
        for offset in range(completed, len(rows), 32):
            batch = rows[offset:offset + 32]
            premises = [r["passages"][0]["text"] for r in batch]
            hypotheses = [r["claim"] for r in batch]
            full = tok(premises, hypotheses, truncation=False, padding=False)["input_ids"]
            enc = tok(premises, hypotheses, truncation="only_first", max_length=512, padding=True, return_tensors="pt").to("cuda")
            probs = torch.softmax(model(**enc).logits.float(), dim=-1).cpu().tolist()
            for row, pr, original in zip(batch, probs, full):
                scores = {label: pr[idx] for label, idx in index.items()}
                assert all(math.isfinite(v) and 0 <= v <= 1 for v in scores.values())
                stance = max(scores, key=scores.get)
                record = dict(uid=row["uid"], cid=row["cid"], pid=row["pid"], prediction=stance, stance=stance,
                              confidence=scores[stance], p_support=scores["Supports"], p_refute=scores["Refutes"],
                              p_neutral=scores["Neutral"], original_tokens=len(original),
                              truncated=len(original) > 512, condition=row["condition"])
                stream.write(json.dumps(record, allow_nan=False) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
            print("nli", min(offset + len(batch), len(rows)), "/", len(rows), flush=True)
    records = read_jsonl(raw)
    assert len(unique(records)) == len(rows)
    write_csv(directory / "nli_stance.csv", records, ["cid", "pid", "stance", "confidence", "p_support", "p_refute", "p_neutral", "truncated"])
    manifest.update(complete=True, predictions_sha256=digest(raw), total_seconds=time.monotonic() - start,
                    generation_seconds=time.monotonic() - began, truncated_pairs=sum(r["truncated"] for r in records))
    dump(directory / "manifest.json", manifest)
    print(json.dumps(manifest, indent=2), flush=True)


if __name__ == "__main__":
    main()

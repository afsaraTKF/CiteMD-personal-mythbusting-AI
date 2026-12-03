"""CPU-only prompt/context, environment, frozen-input and actual model-file verification."""
import concurrent.futures
import importlib.metadata
import json
import platform
import sysconfig
from pathlib import Path

from common import HERE, digest, dump, messages, read_jsonl, settings, verify_inputs


def main():
    freeze = verify_inputs()
    from transformers import AutoTokenizer
    model = json.loads((HERE / "inputs/model_manifest.json").read_text())
    path = Path(model["local_path"])
    tok = AutoTokenizer.from_pretrained(path, local_files_only=True, trust_remote_code=False)
    def verify_file(item):
        file = path / item["name"]
        if file.stat().st_size != item["size"]:
            raise ValueError("Model size mismatch: " + str(file))
        got = digest(file)
        if item["sha256"] and got != item["sha256"]:
            raise ValueError("Model checksum mismatch: " + str(file))
        return {"name": item["name"], "sha256": got}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        verified = list(pool.map(verify_file, model["files"]))
    stages = {}
    for stage, count in freeze["counts"].items():
        rows = read_jsonl(HERE / "inputs/requests" / (stage + ".jsonl"))
        lengths = [len(tok.encode(tok.apply_chat_template(messages(r, stage), tokenize=False, add_generation_prompt=True, enable_thinking=False), add_special_tokens=False)) for r in rows]
        assert len(rows) == count
        if max(lengths) + settings(stage)["max_tokens"] > 8192:
            raise ValueError("Context overflow: " + stage)
        stages[stage] = dict(n=len(rows), max_prompt_tokens=max(lengths), reserved_output_tokens=settings(stage)["max_tokens"])
    old = json.loads((HERE / "inputs/legacy/thinking_low_manifest.json").read_text())
    assert old["sampling"] == settings("ablation")
    assert (Path(sysconfig.get_paths()["include"]) / "Python.h").is_file()
    dump(HERE / "preflight.json", dict(complete=True, hostname=platform.node(), python=platform.python_version(),
         versions={x: importlib.metadata.version(x) for x in ("vllm", "torch", "transformers", "tokenizers")},
         model_files=verified, stages=stages, thinking_sampling_exactly_matches_legacy=True,
         freeze_sha256=digest(HERE / "inputs/freeze.json")))
    print(json.dumps(stages, indent=2), flush=True)


if __name__ == "__main__":
    main()

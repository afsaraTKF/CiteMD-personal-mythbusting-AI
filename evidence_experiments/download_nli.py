"""Download a pinned, SHA-verified safetensors NLI checkpoint; never execute remote code."""
import concurrent.futures
import json
import urllib.request

from common import HERE, digest, dump

MODEL = "MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli"
REVISION = "b3546ea6b0346eb6f8d5d68b13c7dc6d0376b3d7"


def main():
    with urllib.request.urlopen(f"https://huggingface.co/api/models/{MODEL}/revision/{REVISION}?blobs=true", timeout=120) as response:
        info = json.load(response)
    assert info["sha"] == REVISION
    directory = HERE / "local/nli" / REVISION
    directory.mkdir(parents=True, exist_ok=True)
    names = {"model.safetensors", "config.json", "tokenizer.json", "tokenizer_config.json", "special_tokens_map.json", "spm.model", "added_tokens.json"}
    def fetch(item):
        name = item["rfilename"]
        target = directory / name
        expected = item.get("lfs", {}).get("sha256")
        if not target.exists() or target.stat().st_size != item["size"] or expected and digest(target) != expected:
            temporary = target.with_suffix(target.suffix + ".part")
            with urllib.request.urlopen(f"https://huggingface.co/{MODEL}/resolve/{REVISION}/{name}", timeout=300) as response, temporary.open("wb") as stream:
                while chunk := response.read(4 * 1024 * 1024):
                    stream.write(chunk)
            if temporary.stat().st_size != item["size"] or expected and digest(temporary) != expected:
                raise ValueError("Download verification failed: " + name)
            temporary.replace(target)
        return dict(name=name, size=target.stat().st_size, sha256=digest(target), upstream_lfs_sha256=expected)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        files = list(pool.map(fetch, [x for x in info["siblings"] if x["rfilename"] in names]))
    assert any(x["name"] == "model.safetensors" for x in files)
    dump(HERE / "nli_model_manifest.json", dict(model=MODEL, revision=REVISION, local_path=str(directory), files=files,
         note="Pinned NLI reproduction covering the complete evidence-pair collection."))
    print("Verified pinned NLI checkpoint", REVISION, flush=True)


if __name__ == "__main__":
    main()

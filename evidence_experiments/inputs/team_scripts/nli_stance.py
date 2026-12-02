import argparse, csv, json, time
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

MAP = {"entailment": "Supports", "contradiction": "Refutes", "neutral": "Neutral"}

def main(a):
    d = a.out_dir
    corpus = {json.loads(l)["pid"]: json.loads(l)["text"] for l in open(f"{d}/corpus.jsonl")}
    claims = {json.loads(l)["cid"]: json.loads(l)["claim"] for l in open(f"{d}/test_claims.jsonl")}
    pairs = set()
    with open(f"{d}/test_pairs.csv") as f:
        for r in csv.DictReader(f):
            pairs.add((r["cid"], r["pid"]))
    n_annot = len(pairs)
    for rf in a.retrieval:
        for l in open(f"{d}/{rf}"):
            r = json.loads(l)
            for x in r["retrieved"][:a.k]:
                pairs.add((r["cid"], x["pid"]))
    pairs = sorted(pairs)
    print(f"{n_annot} annotated pairs, {len(pairs)} total pairs to score", flush=True)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(a.model)
    model = AutoModelForSequenceClassification.from_pretrained(a.model).to(dev).eval()
    if dev == "cuda":
        model = model.half()
    id2label = {i: l.lower() for i, l in model.config.id2label.items()}
    assert set(id2label.values()) >= set(MAP), f"unexpected labels {id2label}"
    idx = {MAP[l]: i for i, l in id2label.items() if l in MAP}
    t0 = time.time()
    rows = []
    with torch.no_grad():
        for s in range(0, len(pairs), a.batch_size):
            batch = pairs[s:s + a.batch_size]
            enc = tok([corpus[p] for _, p in batch], [claims[c] for c, _ in batch],
                      truncation="only_first", max_length=512, padding=True, return_tensors="pt").to(dev)
            probs = torch.softmax(model(**enc).logits.float(), dim=-1).cpu()
            for (c, p), pr in zip(batch, probs):
                ps = {k: float(pr[i]) for k, i in idx.items()}
                st = max(ps, key=ps.get)
                rows.append({"cid": c, "pid": p, "stance": st, "confidence": round(ps[st], 4),
                             "p_support": round(ps["Supports"], 4), "p_refute": round(ps["Refutes"], 4),
                             "p_neutral": round(ps["Neutral"], 4)})
    with open(f"{d}/nli_stance.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    man = {"model": a.model, "revision": getattr(model.config, "_commit_hash", None), "device": dev,
           "pairs_total": len(pairs), "pairs_annotated": n_annot, "retrieval_files": a.retrieval, "k": a.k,
           "runtime_sec": round(time.time() - t0, 1), "premise": "passage", "hypothesis": "claim"}
    json.dump(man, open(f"{d}/nli_stance_manifest.json", "w"), indent=2)
    print(json.dumps(man, indent=2))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out_dir", default="outputs")
    ap.add_argument("--model", default="MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli")
    ap.add_argument("--retrieval", nargs="*", default=["bm25_top20.jsonl", "dense_top20.jsonl"])
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--batch_size", type=int, default=32)
    main(ap.parse_args())

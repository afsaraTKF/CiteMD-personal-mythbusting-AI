"""
Retrieval x verdict analysis: does RAG fail because retrieval missed the evidence, or because the
model misread evidence it had? Compares against the claim-only baseline on the same claims.

Usage:
  python rag_vs_retrieval.py --out_dir outputs \
      --rag PATH/rag_bm25_predictions.csv --baseline PATH/claim_only_predictions.csv \
      --retrieval bm25_top20.jsonl --k 5 [--cid_col cid] [--label_col prediction]

Prediction CSVs need a claim id column and a predicted-label column (Supported / Refuted /
Conflicting / Insufficient). Column names are configurable. Writes rag_vs_retrieval_<retrieval>.md.
"""
import argparse
import csv
import json
import os


def load_preds(path, cid_col, label_col):
    out = {}
    with open(path) as f:
        for r in csv.DictReader(f):
            out[r[cid_col]] = (r.get(label_col) or "").strip()
    return out


def main(a):
    d = a.out_dir
    claims = [json.loads(l) for l in open(f"{d}/test_claims.jsonl")]
    ret = {json.loads(l)["cid"]: [x["pid"] for x in json.loads(l)["retrieved"][:a.k]] for l in open(f"{d}/{a.retrieval}")}
    rag = load_preds(a.rag, a.cid_col, a.label_col)
    base = load_preds(a.baseline, a.cid_col, a.label_col) if a.baseline else {}

    def hit(c, decisive=False):
        g = set(c["decisive_gold"] if decisive else c["gold"])
        return bool(set(ret[c["cid"]]) & g)

    missing = [c["cid"] for c in claims if c["cid"] not in rag]
    rows = [c for c in claims if c["cid"] in rag]
    cell = {(h, ok): [] for h in (True, False) for ok in (True, False)}
    for c in rows:
        cell[(hit(c), rag[c["cid"]] == c["claim_label"])].append(c)

    n = len(rows)
    md = [f"# Retrieval x verdict ({a.retrieval}, top-{a.k})", "",
          f"Claims scored: {n} (missing from RAG predictions: {len(missing)})", "",
          "Retrieval hit = at least one annotated passage in the top k.", "",
          "| | RAG correct | RAG wrong | RAG accuracy |", "|---|---|---|---|"]
    for h, name in [(True, "retrieval hit"), (False, "retrieval miss")]:
        ok, bad = len(cell[(h, True)]), len(cell[(h, False)])
        md.append(f"| {name} ({ok + bad}) | {ok} | {bad} | {ok / max(ok + bad, 1):.3f} |")
    md += ["", f"Error attribution: retrieval failure (miss and wrong) = {len(cell[(False, False)])}, "
               f"reading failure (hit and wrong) = {len(cell[(True, False)])}", ""]

    if base:
        md += ["## Effect of adding passages vs claim-only, by retrieval outcome", "",
               "| group | n | claim-only acc | RAG acc | helped (wrong to right) | hurt (right to wrong) |",
               "|---|---|---|---|---|---|"]
        for h, name in [(True, "retrieval hit"), (False, "retrieval miss")]:
            g = [c for c in rows if hit(c) == h and c["cid"] in base]
            if not g:
                continue
            b = [base[c["cid"]] == c["claim_label"] for c in g]
            r = [rag[c["cid"]] == c["claim_label"] for c in g]
            md.append(f"| {name} | {len(g)} | {sum(b) / len(g):.3f} | {sum(r) / len(g):.3f} | "
                      f"{sum((not x) and y for x, y in zip(b, r))} | {sum(x and (not y) for x, y in zip(b, r))} |")
        md.append("")

    md += ["## RAG accuracy by claim label and retrieval outcome", "",
           "| claim label | hit: n / acc | miss: n / acc |", "|---|---|---|"]
    for lab in ["Supported", "Refuted", "Conflicting", "Insufficient"]:
        parts = []
        for h in (True, False):
            g = [c for c in rows if c["claim_label"] == lab and hit(c) == h]
            parts.append(f"{len(g)} / {sum(rag[c['cid']] == lab for c in g) / len(g):.3f}" if g else "0 / -")
        md.append(f"| {lab} | " + " | ".join(parts) + " |")

    with open(f"{d}/wrong_reading_cases.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cid", "claim_label", "rag_pred", "claim"])
        for c in cell[(True, False)]:
            w.writerow([c["cid"], c["claim_label"], rag[c["cid"]], c["claim"]])
    md += ["", "Reading-failure cases (had evidence, still wrong) written to wrong_reading_cases.csv for manual review."]
    tag = os.path.splitext(a.retrieval)[0]
    open(f"{d}/rag_vs_retrieval_{tag}.md", "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out_dir", default="outputs")
    ap.add_argument("--rag", required=True)
    ap.add_argument("--baseline")
    ap.add_argument("--retrieval", default="bm25_top20.jsonl")
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--cid_col", default="cid")
    ap.add_argument("--label_col", default="prediction")
    main(ap.parse_args())

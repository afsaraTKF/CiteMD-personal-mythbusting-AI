"""BM25 with Porter stemming vs plain BM25 (motivated by vocabulary-mismatch misses such as smokers/smoking).
Usage: python bm25_stem.py --out_dir outputs"""
import argparse, json, re
import numpy as np
from nltk.stem import PorterStemmer
from rank_bm25 import BM25Okapi
from prep_and_bm25 import STOP, KS

ps = PorterStemmer()
def tok(t, stem):
    w = [x for x in re.findall(r"[a-z0-9]+", str(t).lower()) if x not in STOP]
    return [ps.stem(x) for x in w] if stem else w

def run(a):
    d = a.out_dir
    corpus = [json.loads(l) for l in open(f"{d}/corpus.jsonl")]
    claims = [json.loads(l) for l in open(f"{d}/test_claims.jsonl")]
    pids = [p["pid"] for p in corpus]
    res = {}
    for name, stem in [("BM25", False), ("BM25 + stemming", True)]:
        bm = BM25Okapi([tok(p["text"], stem) for p in corpus])
        ranked = {c["cid"]: [pids[j] for j in np.argsort(-bm.get_scores(tok(c["claim"], stem)))[:20]] for c in claims}
        res[name] = ranked
        if stem:
            with open(f"{d}/bm25stem_top20.jsonl", "w") as f:
                for c in claims:
                    f.write(json.dumps({"cid": c["cid"], "claim": c["claim"],
                                        "retrieved": [{"pid": p, "is_gold": p in c["gold"]} for p in ranked[c["cid"]]]}) + "\n")
    labs = ["Supported", "Refuted", "Conflicting", "Insufficient"]
    md = ["# BM25 vs BM25 + Porter stemming", "", "| method | Hit@5 | Hit@10 | R@10 | MRR@20 | " + " | ".join(f"Hit@10 {l}" for l in labs) + " |",
          "|---|" + "---|" * (4 + len(labs))]
    def m(cs, r):
        hit = lambda k: np.mean([bool(set(r[c["cid"]][:k]) & set(c["gold"])) for c in cs])
        rec = np.mean([len(set(r[c["cid"]][:10]) & set(c["gold"])) / len(c["gold"]) for c in cs])
        mrr = np.mean([next((1 / (i + 1) for i, p in enumerate(r[c["cid"]]) if p in c["gold"]), 0) for c in cs])
        return hit(5), hit(10), rec, mrr
    for name, r in res.items():
        h5, h10, r10, mrr = m(claims, r)
        per = [m([c for c in claims if c["claim_label"] == l], r)[1] for l in labs]
        md.append(f"| {name} | {h5:.3f} | {h10:.3f} | {r10:.3f} | {mrr:.3f} | " + " | ".join(f"{x:.3f}" for x in per) + " |")
    base, st = res["BM25"], res["BM25 + stemming"]
    hit10 = lambda r, c: bool(set(r[c["cid"]][:10]) & set(c["gold"]))
    fixed = [c["cid"] for c in claims if not hit10(base, c) and hit10(st, c)]
    broke = [c["cid"] for c in claims if hit10(base, c) and not hit10(st, c)]
    md += ["", f"Top-10 misses fixed by stemming: {len(fixed)}; new misses introduced: {len(broke)}", f"Fixed: {', '.join(fixed)}", f"Broken: {', '.join(broke)}"]
    open(f"{d}/bm25_stemming.md", "w").write("\n".join(md) + "\n")
    print("\n".join(md))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out_dir", default="outputs"); run(ap.parse_args())

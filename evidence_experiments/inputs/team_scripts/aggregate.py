"""
Experiment 3: passage-level stance -> claim-level verdict via simple aggregation rules,
plus LLM-vs-NLI disagreement abstention.

Input: one or more stance prediction files (CSV), one row per claim-passage pair:
    cid, pid, stance, confidence
  stance     : Supports / Refutes / Neutral   (other strings count as invalid -> Neutral)
  confidence : float in [0, 1] (optional; used by the weighted rule, default 1.0)

Usage:
  # rules on one stance source (e.g. LLM), passages = all annotated gold passages per claim
  python aggregate.py --out_dir outputs --stance llm=runs/llm_stance.csv

  # passages = top-5 retrieved instead of gold
  python aggregate.py --out_dir outputs --stance llm=runs/llm_stance.csv --passages bm25_top20.jsonl --k 5

  # two sources -> also pair-level agreement and disagreement-abstention curve
  python aggregate.py --out_dir outputs --stance llm=runs/llm.csv --stance nli=runs/nli.csv

  # sanity check: gold pair labels as the stance source
  python aggregate.py --out_dir outputs --stance oracle=outputs/test_pairs.csv --oracle

Writes aggregation_results.md and aggregation_predictions.csv into --out_dir.

Claim label (reference) rule, same as prep_and_bm25.py:
  Supports & no Refutes -> Supported; Refutes & no Supports -> Refuted;
  both -> Conflicting; only Neutral -> Insufficient.
NOTE: the "conflict" rule below is the same rule as the reference, so with oracle stances it scores
100% by construction. Its score with *predicted* stances measures how well stance errors propagate,
not whether the rule is "right". Say this in the report.
"""
import argparse
import csv
import json
from collections import Counter, defaultdict

LABELS = ["Supported", "Refuted", "Conflicting", "Insufficient"]
STANCES = {"supports": "Supports", "support": "Supports", "refutes": "Refutes", "refute": "Refutes",
           "contradict": "Refutes", "contradiction": "Refutes", "entailment": "Supports",
           "neutral": "Neutral", "not_enough_info": "Neutral"}


def norm_stance(s):
    return STANCES.get(str(s).strip().lower(), "Neutral")


def load_stance(path, oracle=False):
    out = {}
    with open(path) as f:
        for r in csv.DictReader(f):
            key = (r["cid"], r["pid"])
            st = norm_stance(r["label"] if oracle else r["stance"])
            conf = 1.0 if oracle or not r.get("confidence") else float(r["confidence"])
            out[key] = (st, conf)
    return out


# ---------- aggregation rules ----------
def rule_conflict(stances):
    """Any Supports and any Refutes -> Conflicting (mirrors the reference definition)."""
    c = Counter(s for s, _ in stances)
    if c["Supports"] and c["Refutes"]:
        return "Conflicting"
    if c["Supports"]:
        return "Supported"
    if c["Refutes"]:
        return "Refuted"
    return "Insufficient"


def rule_majority(stances):
    """Majority of decisive passages; tie -> Conflicting; none decisive -> Insufficient. Never outputs
    Conflicting unless exactly tied, so it tests 'just go with the majority'."""
    c = Counter(s for s, _ in stances)
    if not (c["Supports"] or c["Refutes"]):
        return "Insufficient"
    if c["Supports"] == c["Refutes"]:
        return "Conflicting"
    return "Supported" if c["Supports"] > c["Refutes"] else "Refuted"


def make_weighted(margin):
    """Confidence-weighted vote: if the weaker side has at least `margin` of the stronger side's
    weight -> Conflicting, else the stronger side."""
    def rule(stances):
        w = defaultdict(float)
        for s, conf in stances:
            w[s] += conf
        sup, ref = w["Supports"], w["Refutes"]
        if sup == 0 and ref == 0:
            return "Insufficient"
        hi, lo = max(sup, ref), min(sup, ref)
        if lo > 0 and lo >= margin * hi:
            return "Conflicting"
        return "Supported" if sup >= ref else "Refuted"
    rule.__name__ = f"weighted_m{margin}"
    return rule


RULES = [rule_conflict, rule_majority, make_weighted(0.5), make_weighted(0.8)]


# ---------- metrics ----------
def macro_f1(y, p, labels):
    f1s = []
    for l in labels:
        tp = sum(a == l and b == l for a, b in zip(y, p))
        fp = sum(a != l and b == l for a, b in zip(y, p))
        fn = sum(a == l and b != l for a, b in zip(y, p))
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1s.append(2 * prec * rec / (prec + rec) if prec + rec else 0.0)
    return sum(f1s) / len(f1s)


def acc(y, p):
    return sum(a == b for a, b in zip(y, p)) / len(y) if y else float("nan")


def confusion(y, p):
    lines = ["| ref \\ pred | " + " | ".join(LABELS) + " |", "|---|" + "---|" * len(LABELS)]
    for a in LABELS:
        lines.append(f"| {a} | " + " | ".join(str(sum(1 for t, q in zip(y, p) if t == a and q == b)) for b in LABELS) + " |")
    return "\n".join(lines)


def main(a):
    d = a.out_dir
    claims = [json.loads(l) for l in open(f"{d}/test_claims.jsonl")]
    gold_pairs = {}
    with open(f"{d}/test_pairs.csv") as f:
        for r in csv.DictReader(f):
            gold_pairs[(r["cid"], r["pid"])] = r["label"]

    # which passages each claim is judged on
    if a.passages:
        ret = {json.loads(l)["cid"]: [x["pid"] for x in json.loads(l)["retrieved"][:a.k]]
               for l in open(f"{d}/{a.passages}")}
        passages = {c["cid"]: ret[c["cid"]] for c in claims}
        ptitle = f"top-{a.k} from {a.passages}"
    else:
        passages = {c["cid"]: list(c["gold"]) for c in claims}
        ptitle = "all annotated gold passages"

    sources = {}
    for spec in a.stance:
        name, path = spec.split("=", 1)
        sources[name] = load_stance(path, oracle=a.oracle)

    md = [f"# Aggregation results ({ptitle})", ""]
    pred_rows = []
    y = [c["claim_label"] for c in claims]

    for name, st in sources.items():
        # coverage of the stance file
        needed = [(c["cid"], p) for c in claims for p in passages[c["cid"]]]
        missing = sum(k not in st for k in needed)
        md += [f"## Stance source: {name}", "",
               f"Pairs needed: {len(needed)}; missing from stance file: {missing} (missing -> Neutral)", ""]

        # pair-level stance accuracy on annotated pairs (only meaningful when passages are gold)
        ann = [k for k in needed if k in gold_pairs]
        if ann:
            yt = [gold_pairs[k] for k in ann]
            yp = [st.get(k, ("Neutral", 0))[0] for k in ann]
            md += [f"Pair-level stance on {len(ann)} annotated pairs: accuracy {acc(yt, yp):.3f}, "
                   f"macro-F1 {macro_f1(yt, yp, ['Supports', 'Refutes', 'Neutral']):.3f}", ""]

        md += ["| rule | accuracy | macro-F1 (4 cls) | acc on Supported/Refuted refs | acc on Conflicting refs | acc on Insufficient refs |",
               "|---|---|---|---|---|---|"]
        best = None
        for rule in RULES:
            p = [rule([st.get((c["cid"], pid), ("Neutral", 1.0)) for pid in passages[c["cid"]]]) for c in claims]
            for c, q in zip(claims, p):
                pred_rows.append({"source": name, "rule": rule.__name__, "cid": c["cid"],
                                  "claim_label": c["claim_label"], "pred": q})
            sub = lambda labs: acc([t for t in y if t in labs], [q for t, q in zip(y, p) if t in labs])
            md.append(f"| {rule.__name__} | {acc(y, p):.3f} | {macro_f1(y, p, LABELS):.3f} | "
                      f"{sub({'Supported', 'Refuted'}):.3f} | {sub({'Conflicting'}):.3f} | {sub({'Insufficient'}):.3f} |")
            if rule is rule_majority:
                best = p
        md += ["", f"Confusion matrix (rule_majority, {name}):", "", confusion(y, best), ""]

    # ---- two sources: agreement + disagreement abstention ----
    if len(sources) >= 2:
        (n1, s1), (n2, s2) = list(sources.items())[:2]
        md += [f"## {n1} vs {n2}", ""]
        both = [(c["cid"], p) for c in claims for p in passages[c["cid"]] if (c["cid"], p) in s1 and (c["cid"], p) in s2]
        agree = sum(s1[k][0] == s2[k][0] for k in both)
        md += [f"Pair-level stance agreement: {agree}/{len(both)} = {agree / max(len(both), 1):.3f}", ""]
        md += ["Abstain on a claim when the two sources' claim verdicts differ (rule applied to each source). "
               "Coverage = fraction of claims answered; selective accuracy = accuracy on answered claims.", "",
               "| rule | coverage | selective accuracy | accuracy of " + n1 + " alone |", "|---|---|---|---|"]
        for rule in RULES:
            p1 = [rule([s1.get((c["cid"], pid), ("Neutral", 1.0)) for pid in passages[c["cid"]]]) for c in claims]
            p2 = [rule([s2.get((c["cid"], pid), ("Neutral", 1.0)) for pid in passages[c["cid"]]]) for c in claims]
            kept = [(t, q) for t, q, r in zip(y, p1, p2) if q == r]
            cov = len(kept) / len(y)
            sel = acc([t for t, _ in kept], [q for _, q in kept])
            md.append(f"| {rule.__name__} | {cov:.3f} | {sel:.3f} | {acc(y, p1):.3f} |")
        md.append("")

    open(f"{d}/aggregation_results.md", "w").write("\n".join(md) + "\n")
    with open(f"{d}/aggregation_predictions.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["source", "rule", "cid", "claim_label", "pred"])
        w.writeheader()
        w.writerows(pred_rows)
    print("\n".join(md))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out_dir", default="outputs")
    ap.add_argument("--stance", action="append", required=True, help="name=path.csv (repeatable)")
    ap.add_argument("--passages", help="retrieval file in out_dir (e.g. bm25_top20.jsonl); default = gold passages")
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--oracle", action="store_true", help="stance file is test_pairs.csv with gold labels")
    main(ap.parse_args())

"""Reference-based metrics and whole-topic paired bootstrap, without model dependencies."""
import math
import random
from collections import Counter, defaultdict

from common import LABELS, STANCES


def classification(rows, labels=LABELS):
    n = len(rows)
    if not n:
        return {"n": 0, "accuracy": None, "macro_f1": None}
    per = {}
    for label in labels:
        tp = sum(r["prediction"] == r["reference_label"] == label for r in rows)
        fp = sum(r["prediction"] == label and r["reference_label"] != label for r in rows)
        fn = sum(r["prediction"] != label and r["reference_label"] == label for r in rows)
        per[label] = dict(n=tp+fn, tp=tp, fp=fp, fn=fn, precision=tp/(tp+fp) if tp+fp else 0,
                          recall=tp/(tp+fn) if tp+fn else 0, f1=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0)
    allowed = STANCES if all(label in STANCES for label in labels) else LABELS
    decisive = [r for r in rows if r["prediction"] in ("Supported", "Refuted")]
    high = [r for r in rows if r.get("confidence") is not None and r["confidence"] >= 0.8 and r["prediction"] in allowed]
    return dict(n=n, correct=sum(r["prediction"] == r["reference_label"] for r in rows),
                accuracy=sum(r["prediction"] == r["reference_label"] for r in rows)/n,
                macro_f1=sum(p["f1"] for p in per.values())/len(labels), macro_f1_labels=list(labels), per_class=per,
                invalid_outputs=sum(r["prediction"] not in allowed and r["prediction"] != "ABSTAIN" for r in rows),
                abstentions=sum(r["prediction"] == "ABSTAIN" for r in rows),
                prediction_counts=dict(Counter(r["prediction"] for r in rows)),
                confusion_matrix={label: dict(Counter(r["prediction"] for r in rows if r["reference_label"] == label)) for label in labels},
                decisive_coverage=len(decisive)/n,
                decisive_reference_error_rate=sum(r["prediction"] != r["reference_label"] for r in decisive)/len(decisive) if decisive else None,
                high_confidence_n=len(high), high_confidence_disagreements=sum(r["prediction"] != r["reference_label"] for r in high),
                accuracy_95pct_cluster_bootstrap=bootstrap(rows))


def bootstrap(rows, second=None, repeats=1000):
    if not rows:
        return None
    groups = defaultdict(lambda: [0, 0, 0])
    for i, r in enumerate(rows):
        g = groups[r["cluster"]]
        g[0] += 1
        g[1] += r["prediction"] == r["reference_label"]
        if second is not None:
            g[2] += second[i]["prediction"] == r["reference_label"]
    items = list(groups.values())
    rng = random.Random(2026)
    values = []
    for _ in range(repeats):
        chosen = rng.choices(items, k=len(items))
        n = sum(g[0] for g in chosen)
        values.append(sum((g[2]-g[1]) if second is not None else g[1] for g in chosen)/n)
    values.sort()
    return dict(lower=values[int(0.025*repeats)], upper=values[min(int(0.975*repeats), repeats-1)],
                clusters=len(items), repeats=repeats, seed=2026, method="whole-cluster percentile bootstrap")


def paired(left, right):
    assert [r["cid"] for r in left] == [r["cid"] for r in right]
    assert [r["reference_label"] for r in left] == [r["reference_label"] for r in right]
    n = len(left)
    a = [r["prediction"] == r["reference_label"] for r in left]
    b = [r["prediction"] == r["reference_label"] for r in right]
    return dict(n=n, left_accuracy=sum(a)/n, right_accuracy=sum(b)/n, delta_right_minus_left=(sum(b)-sum(a))/n,
                corrections=sum(not x and y for x,y in zip(a,b)), regressions=sum(x and not y for x,y in zip(a,b)),
                label_changes=sum(x["prediction"] != y["prediction"] for x,y in zip(left,right)),
                delta_95pct_cluster_bootstrap=bootstrap(left, right))


def gate(source, checker):
    """Compute agreement retention, decisive coverage, and a matched confidence control."""
    assert [r["cid"] for r in source] == [r["cid"] for r in checker]
    keep = [a["prediction"] in LABELS and a["prediction"] == b["prediction"] for a,b in zip(source,checker)]
    valid = sorted([i for i,r in enumerate(source) if r["prediction"] in LABELS],
                   key=lambda i: (-(source[i].get("confidence") or 0), source[i]["cid"]))
    control = set(valid[:sum(keep)])
    decisive_keep = [k and r["prediction"] in ("Supported", "Refuted") for k,r in zip(keep,source)]
    decisive_candidates = [i for i in valid if source[i]["prediction"] in ("Supported", "Refuted")]
    decisive_control = set(decisive_candidates[:sum(decisive_keep)])
    selected = [dict(r, prediction=r["prediction"] if k else "ABSTAIN") for r,k in zip(source,keep)]
    def error(indices):
        return sum(source[i]["prediction"] != source[i]["reference_label"] for i in indices)/len(indices) if indices else None
    retained = [i for i,k in enumerate(keep) if k]
    retained_decisive = [i for i,k in enumerate(decisive_keep) if k]
    summary = dict(n=len(source), retained=len(retained), retention_coverage=len(retained)/len(source),
                   selective_reference_agreement=1-error(retained) if retained else None,
                   decisive_retained=len(retained_decisive), decisive_coverage=len(retained_decisive)/len(source),
                   decisive_reference_error_rate=error(retained_decisive),
                   errors_rejected=sum(not k and r["prediction"] != r["reference_label"] for r,k in zip(source,keep)),
                   valid_reference_disagreements_rejected=sum(not k and r["prediction"] in LABELS and r["prediction"]!=r["reference_label"] for r,k in zip(source,keep)),
                   invalid_source_outputs_rejected=sum(r["prediction"] not in LABELS for r in source),
                   correct_rejected=sum(not k and r["prediction"] == r["reference_label"] for r,k in zip(source,keep)),
                   remaining_errors=sum(k and r["prediction"] != r["reference_label"] for r,k in zip(source,keep)),
                   confidence_control_retained=len(control), confidence_control_reference_agreement=1-error(control) if control else None,
                   confidence_control_decisive_retained=len(decisive_control), confidence_control_decisive_error_rate=error(decisive_control),
                   matched_coverage_control="rank source confidence descending; CID tie-break; no reference labels used in selection")
    # Conditional uncertainty for the two fixed retention policies; whole topics are resampled.
    groups=defaultdict(lambda:[0,0,0,0])
    for i,r in enumerate(source):
        g=groups[r["cluster"]]
        correct=r["prediction"]==r["reference_label"]
        g[0]+=keep[i]; g[1]+=keep[i] and correct
        g[2]+=i in control; g[3]+=i in control and correct
    rng=random.Random(2026)
    items=list(groups.values())
    deltas=[]
    for _ in range(1000):
        sample=rng.choices(items,k=len(items))
        nk=sum(g[0] for g in sample); nc=sum(g[2] for g in sample)
        if nk and nc:
            deltas.append(sum(g[1] for g in sample)/nk-sum(g[3] for g in sample)/nc)
    deltas.sort()
    summary["selective_agreement_minus_confidence_control"]=summary["selective_reference_agreement"]-summary["confidence_control_reference_agreement"] if retained else None
    summary["selective_delta_95pct_cluster_bootstrap"]=(dict(lower=deltas[int(.025*len(deltas))],upper=deltas[min(int(.975*len(deltas)),len(deltas)-1)],
        clusters=len(items),valid_replicates=len(deltas),seed=2026,method="conditional fixed-policy whole-topic bootstrap") if deltas else None)
    return selected, summary

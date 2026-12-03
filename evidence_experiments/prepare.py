"""Snapshot reviewed upstream files and freeze model requests without exposing reference labels."""
import csv
import json
import shutil
import subprocess
from collections import Counter

from common import HERE, ROOT, aggregate, digest, dump, read_jsonl, unique, write_csv, write_jsonl


def main():
    out = HERE / "inputs"
    if (out / "freeze.json").exists():
        raise FileExistsError("Inputs already frozen; use a different experiment directory for changes")
    upstream = ROOT / "retrieval/outputs"
    files = ("corpus.jsonl", "test_claims.jsonl", "test_pairs.csv", "test_pairs_sample.csv",
             "bm25_top20.jsonl", "dense_top20.jsonl", "hybrid_top20.jsonl", "evidence_test_sets.jsonl",
             "nli_stance.csv", "nli_stance_manifest.json", "retrieval_comparison.md", "retrieval_misses_tagged.csv",
             "retrieval_miss_analysis.md", "dense_hybrid_fixes.md")
    (out / "upstream").mkdir(parents=True)
    for name in files:
        shutil.copyfile(upstream / name, out / "upstream" / name)
    (out / "team_scripts").mkdir()
    for name in ("aggregate.py", "rag_vs_retrieval.py", "dense_hybrid.py", "nli_stance.py", "build_test_sets.py"):
        shutil.copyfile(ROOT / "retrieval" / name, out / "team_scripts" / name)
    shutil.copyfile(ROOT / "baseline/results/model_manifest.json", out / "model_manifest.json")
    (out / "legacy").mkdir()
    legacy = ROOT / "baseline/results/23768711"
    shutil.copyfile(legacy / "evaluation.jsonl", out / "legacy/evaluation.jsonl")
    for mode in ("greedy", "thinking_low"):
        for name in ("manifest.json", "predictions.jsonl"):
            shutil.copyfile(legacy / mode / name, out / "legacy" / f"{mode}_{name}")
    claims = unique(read_jsonl(out / "upstream/test_claims.jsonl"), "cid")
    corpus = unique(read_jsonl(out / "upstream/corpus.jsonl"), "pid")
    assert len(claims) == 230 and len(corpus) == 734
    pair_rows = list(csv.DictReader((out / "upstream/test_pairs.csv").open()))
    gold = {}
    for r in pair_rows:
        key = r["cid"], r["pid"]
        if key in gold and gold[key] != r["label"]:
            raise ValueError("Inconsistent repeated gold pair")
        gold[key] = r["label"]
        assert r["claim"] == claims[r["cid"]]["claim"] and r["evidence"] == corpus[r["pid"]]["text"]
    assert len(gold) == 1694
    write_csv(out / "gold_pairs.csv", [dict(cid=c, pid=p, label=s) for (c, p), s in sorted(gold.items())], ["cid", "pid", "label"])
    requests, references = {k: [] for k in ("rag", "stance", "noise", "ablation")}, []

    def bag(cid, condition, pids, expected=None):
        c = claims[cid]
        return {"uid": condition + ":" + cid, "cid": cid, "claim": c["claim"], "condition": condition,
                "passages": [{"pid": p, "text": corpus[p]["text"]} for p in pids]}

    rankings = {}
    core_pairs = set(gold)
    for name in ("bm25", "dense", "hybrid"):
        rows = unique(read_jsonl(out / "upstream" / f"{name}_top20.jsonl"), "cid")
        assert set(rows) == set(claims)
        rankings[name] = rows
        for cid, r in rows.items():
            assert len(r["retrieved"]) == len({p["pid"] for p in r["retrieved"]}) == 20
            assert r["claim"] == claims[cid]["claim"]
            if name != "hybrid":
                pids = [p["pid"] for p in r["retrieved"][:5]]
                requests["rag"].append(bag(cid, name, pids))
                core_pairs.update((cid, p) for p in pids)
    for cid, c in claims.items():
        requests["rag"].append(bag(cid, "gold", sorted(c["gold"])))
        requests["rag"].append(bag(cid, "matched_no_evidence", []))
    for r in requests["rag"]:
        references.append(dict(uid=r["uid"], cid=r["cid"], reference_label=claims[r["cid"]]["claim_label"],
                               cluster=str(claims[r["cid"]]["topic"]), condition=r["condition"]))
    for r in read_jsonl(out / "upstream/evidence_test_sets.jsonl"):
        if r["condition"] not in ("clean", "noise_random", "noise_hard", "conflict_1S1R"):
            continue
        pids = [p["pid"] for p in r["passages"]]
        assert len(pids) == len(set(pids))
        assert all(p["text"] == corpus[p["pid"]]["text"] for p in r["passages"])
        requests["noise"].append(bag(r["cid"], r["condition"], pids))
        references.append(dict(uid=r["condition"] + ":" + r["cid"], cid=r["cid"], reference_label=r["expected_label"],
                               full_profile_reference=claims[r["cid"]]["claim_label"],
                               cluster=str(claims[r["cid"]]["topic"]), condition=r["condition"]))
    extended_pairs = core_pairs | {(r["cid"], p["pid"]) for r in requests["noise"] for p in r["passages"]}
    nli = list(csv.DictReader((out / "upstream/nli_stance.csv").open()))
    assert len(nli) == len({(r["cid"], r["pid"]) for r in nli}) == 3349
    assert {(r["cid"], r["pid"]) for r in nli} == core_pairs
    for cid, pid in sorted(extended_pairs):
        requests["stance"].append(dict(uid=cid + ":" + pid, cid=cid, pid=pid, claim=claims[cid]["claim"],
                                       condition="core" if (cid, pid) in core_pairs else "noise_extension",
                                       passages=[{"pid": pid, "text": corpus[pid]["text"]}]))
    legacy_refs = read_jsonl(out / "legacy/evaluation.jsonl")
    assert len(legacy_refs) == 530
    for r in legacy_refs:
        requests["ablation"].append(dict(uid=r["uid"], cid=r["cid"], claim=r["claim"], passages=[], condition=r["dataset"]))
    for stage, rows in requests.items():
        unique(rows)
        write_jsonl(out / "requests" / f"{stage}.jsonl", rows)
    write_jsonl(out / "references.jsonl", references)
    checksums = {str(p.relative_to(out)): digest(p) for p in sorted(out.rglob("*")) if p.is_file()}
    freeze = {"protocol": "evidence_v1", "base_git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
              "upstream_retrieval_commit": subprocess.check_output(["git", "rev-parse", "origin/aayushi"], text=True).strip(),
              "counts": {k: len(v) for k, v in requests.items()}, "core_pairs": len(core_pairs),
              "extra_noise_pairs": len(extended_pairs - core_pairs), "checksums": checksums,
              "interpretation": "Agreement with annotated passage stances and combined claim-level evidence profiles.",
              "noise_review": "Targets use the annotated base passages; added non-gold passages are reviewed for their relevance and contribution.",
              "nli_upstream_revision": None, "nli_upstream_provenance_limitation": "Original manifest records revision=null; the complete reproduction uses a separately pinned checkpoint."}
    dump(out / "freeze.json", freeze)
    print(json.dumps({k: v for k, v in freeze.items() if k != "checksums"}, indent=2))


if __name__ == "__main__":
    main()

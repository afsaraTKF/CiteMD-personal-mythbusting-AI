"""Strict evaluation and teammate-compatible exports. Requires complete, hash-verified runs."""
import csv
import json
from collections import Counter, defaultdict

from common import HERE, LABELS, RULES, STANCES, aggregate, digest, dump, read_jsonl, unique, verify_inputs, write_csv
from metrics import classification, gate, paired


def read_csv(path):
    with path.open(encoding="utf-8",newline="") as stream:
        return list(csv.DictReader(stream))


def load_run(stage):
    path = HERE / "runs" / stage
    manifest = json.loads((path / "manifest.json").read_text())
    requests = read_jsonl(HERE / "inputs/requests" / ("stance.jsonl" if stage == "nli" else stage + ".jsonl"))
    rows = read_jsonl(path / "predictions.jsonl")
    unique(rows)
    if not manifest["complete"] or len(rows) != len(requests) or [r["uid"] for r in rows] != [r["uid"] for r in requests]:
        raise ValueError("Incomplete or misaligned run: " + stage)
    if digest(path / "predictions.jsonl") != manifest["predictions_sha256"]:
        raise ValueError("Modified predictions: " + stage)
    if digest(HERE / "inputs/requests" / ("stance.jsonl" if stage == "nli" else stage + ".jsonl")) != manifest["input_sha256"]:
        raise ValueError("Modified inference inputs")
    return rows, manifest


def main():
    freeze = verify_inputs()
    claims = unique(read_jsonl(HERE / "inputs/upstream/test_claims.jsonl"), "cid")
    references = unique(read_jsonl(HERE / "inputs/references.jsonl"))
    gold = {(r["cid"],r["pid"]):r["label"] for r in read_csv(HERE / "inputs/gold_pairs.csv")}
    stages, manifests = {}, {}
    for stage in ("rag", "stance", "noise", "ablation", "nli"):
        stages[stage], manifests[stage] = load_run(stage)
    joined = []
    for stage in ("rag", "noise"):
        requests = unique(read_jsonl(HERE / "inputs/requests" / (stage + ".jsonl")))
        for r in stages[stage]:
            ref = references[r["uid"]]
            request = requests[r["uid"]]
            joined.append(dict(r, **{k:v for k,v in ref.items() if k not in r}, claim=request["claim"],
                               shown_pids=[p["pid"] for p in request["passages"]]))
    results = {"interpretation": "Agreement with annotated passage stances and combined claim-level evidence profiles.", "input_freeze_sha256": digest(HERE / "inputs/freeze.json"),
               "conditions": {}, "paired": {}, "stance": {}, "aggregation": {}, "gates": {}, "retrieval": {}, "ablation": {}}
    condition_rows = {c: sorted([r for r in joined if r["condition"]==c], key=lambda r:r["cid"]) for c in sorted({r["condition"] for r in joined})}
    for name, rows in condition_rows.items():
        results["conditions"][name] = dict(all=classification(rows),
            decisive_reference_subset=classification([r for r in rows if r["reference_label"] in ("Supported","Refuted")], ("Supported","Refuted")),
            unshown_citation_outputs=sum(bool(r["unshown_citation_ids"]) for r in rows),
            nondecisive_predictions=sum(r["prediction"] in ("Insufficient", "Conflicting") for r in rows))
        write_csv(HERE / "exports" / ("rag_" + name + ".csv"), rows,
                  ["cid","condition","prediction","confidence","reference_label","claim","reason","parse_error"])
    for name in ("bm25", "dense", "gold"):
        results["paired"]["matched_no_evidence_to_"+name] = paired(condition_rows["matched_no_evidence"], condition_rows[name])
    results["paired"]["bm25_to_dense"] = paired(condition_rows["bm25"], condition_rows["dense"])
    for name in ("noise_random", "noise_hard"):
        results["paired"]["clean_to_"+name] = paired(condition_rows["clean"], condition_rows[name])
    # Inputs were already frozen. Diagnose the upstream order confound rather than silently rewriting them.
    noise_requests=read_jsonl(HERE/"inputs/requests/noise.jsonl")
    clean_bags={r["cid"]:[p["pid"] for p in r["passages"]] for r in noise_requests if r["condition"]=="clean"}
    results["noise_order_sensitivity"]={}
    for name in ("noise_random","noise_hard"):
        preserved=[]
        for r in noise_requests:
            if r["condition"]!=name:
                continue
            base=clean_bags[r["cid"]]
            order=[p["pid"] for p in r["passages"] if p["pid"] in base]
            assert set(order)==set(base), "Noise condition changed the annotated base passage set"
            if order==base:
                preserved.append(r["cid"])
        selected=set(preserved)
        left=[r for r in condition_rows["clean"] if r["cid"] in selected]
        right=[r for r in condition_rows[name] if r["cid"] in selected]
        results["noise_order_sensitivity"][name]=dict(total=183,base_order_preserved=len(selected),
            base_order_changed=183-len(selected),paired_order_preserved=paired(left,right))
    # Explicitly preserve separate upstream and pinned NLI sources; never combine their rows.
    upstream = read_csv(HERE / "inputs/upstream/nli_stance.csv")
    sources = {"llm": {(r["cid"],r["pid"]):(r["prediction"],r["confidence"]) for r in stages["stance"]},
               "nli_pinned": {(r["cid"],r["pid"]):(r["prediction"],r["confidence"]) for r in stages["nli"]},
               "nli_upstream_unpinned": {(r["cid"],r["pid"]):(r["stance"],float(r["confidence"])) for r in upstream},
               "oracle": {key:(value,1.0) for key,value in gold.items()}}
    stance_scored = []
    for source, values in sources.items():
        rows = [dict(cid=c, pid=p, cluster=str(claims[c]["topic"]), reference_label=label,
                     prediction=values[(c,p)][0], confidence=values[(c,p)][1]) for (c,p),label in sorted(gold.items())]
        results["stance"][source] = classification(rows, STANCES)
        if source == "llm":
            stance_scored = rows
    write_csv(HERE / "results/stance_scored.csv", stance_scored, ["cid","pid","reference_label","prediction","confidence","cluster"])
    core = set(sources["nli_upstream_unpinned"])
    for name, filename in (("llm","llm_stance"),("nli_pinned","nli_stance_pinned")):
        rows = [dict(cid=c,pid=p,stance=s,confidence=conf) for (c,p),(s,conf) in sorted(sources[name].items())]
        write_csv(HERE / "exports" / (filename + "_all3922.csv"), rows, ["cid","pid","stance","confidence"])
        write_csv(HERE / "exports" / (filename + ".csv"), [r for r in rows if (r["cid"],r["pid"]) in core], ["cid","pid","stance","confidence"])
    comparison = [(key, sources["nli_upstream_unpinned"][key], sources["nli_pinned"][key]) for key in sorted(core)]
    results["nli_reproduction"] = dict(shared_pairs=len(core), stance_changes=sum(a[0]!=b[0] for _,a,b in comparison),
         max_winning_confidence_difference=max(abs(a[1]-b[1]) for _,a,b in comparison),
         upstream_revision=None, pinned_revision=manifests["nli"]["revision"],
         interpretation="Comparison of the original and pinned NLI runs on their shared claim–passage pairs.",
         truncated_pairs=manifests["nli"]["truncated_pairs"])
    # Propagate missing/invalid pairs visibly. Oracle is evaluated only on gold bags.
    bag_requests = read_jsonl(HERE / "inputs/requests/rag.jsonl") + read_jsonl(HERE / "inputs/requests/noise.jsonl")
    aggregation_rows = []
    aggregated = {}
    for source, values in sources.items():
        for name, target_rows in condition_rows.items():
            if name == "matched_no_evidence" or source=="oracle" and name!="gold":
                continue
            bags = {r["cid"]:r for r in bag_requests if r["condition"]==name}
            # Unpinned upstream has no complete noise coverage: report that fact, never fill Neutral.
            missing = [(r["cid"],p["pid"]) for r in bags.values() for p in r["passages"] if (r["cid"],p["pid"]) not in values]
            if missing:
                results["aggregation"][source+"/"+name] = dict(evaluated=False, missing_pairs=len(set(missing)))
                continue
            for rule in RULES:
                rows = []
                for ref in target_rows:
                    c = ref["cid"]
                    pairs = [values[(c,p["pid"])] for p in bags[c]["passages"]]
                    pred = aggregate(pairs,rule)
                    valid_conf = [conf for _,conf in pairs if conf is not None]
                    rows.append(dict(cid=c, condition=name, cluster=ref["cluster"], reference_label=ref["reference_label"],
                                     prediction=pred, confidence=sum(valid_conf)/len(valid_conf) if valid_conf else None,
                                     source=source, rule=rule))
                key = source+"/"+name+"/"+rule
                results["aggregation"][key] = classification(rows)
                aggregated[key] = rows
                aggregation_rows.extend(rows)
    write_csv(HERE / "results/aggregation_predictions.csv", aggregation_rows,
              ["source","condition","rule","cid","reference_label","prediction","confidence"])
    results["joint_vs_passagewise"]={}
    for name in ("bm25","dense","gold"):
        for rule in ("conflict","majority"):
            results["joint_vs_passagewise"][name+"/"+rule]=paired(condition_rows[name],aggregated["llm/"+name+"/"+rule])
    gated_rows = []
    for name in condition_rows:
        if name == "matched_no_evidence":
            continue
        for rule in RULES:
            nli_key = "nli_pinned/"+name+"/"+rule
            nli = aggregated[nli_key]
            for source_name, source_rows in (("joint_rag", condition_rows[name]), ("llm_aggregate", aggregated["llm/"+name+"/"+rule])):
                selected, summary = gate(source_rows,nli)
                key = source_name+"/"+name+"/"+rule
                results["gates"][key] = summary
                gated_rows.extend(dict(r,gate=key) for r in selected)
    write_csv(HERE / "results/gated_predictions.csv", gated_rows,
              ["gate","cid","reference_label","prediction","confidence"])
    # Track the annotated evidence sides supplied to each retrieved-evidence decision.
    diagnostic_rows = []
    for name in ("bm25","dense","hybrid"):
        ranking = read_jsonl(HERE / "inputs/upstream" / (name+"_top20.jsonl"))
        retrieval = {}
        for decisive in (False,True):
            subset = [r for r in ranking if claims[r["cid"]]["decisive_gold"] or not decisive]
            metrics = {"n":len(subset)}
            for k in (1,5,10,20):
                hits,recalls = [],[]
                for r in subset:
                    gold_ids = set(claims[r["cid"]]["decisive_gold"] if decisive else claims[r["cid"]]["gold"])
                    got = {p["pid"] for p in r["retrieved"][:k]} & gold_ids
                    hits.append(bool(got)); recalls.append(len(got)/len(gold_ids))
                metrics["hit@"+str(k)] = sum(hits)/len(hits)
                metrics["recall@"+str(k)] = sum(recalls)/len(recalls)
            retrieval["decisive" if decisive else "all_annotated"] = metrics
        results["retrieval"][name] = retrieval
        if name == "hybrid":
            continue
        predictions = {r["cid"]:r for r in condition_rows[name]}
        for r in ranking:
            cid = r["cid"]
            pids = [p["pid"] for p in r["retrieved"][:5]]
            known = [gold[(cid,p)] for p in pids if (cid,p) in gold]
            profile = aggregate([(s,1.0) for s in known],"conflict") if known else "no_annotated_passage"
            diagnostic_rows.append(dict(cid=cid,condition=name,reference_label=claims[cid]["claim_label"],
                                        prediction=predictions[cid]["prediction"], annotated_visible_profile=profile,
                                        annotated_passages=len(known), unannotated_passages=5-len(known),
                                        full_bag_annotated=len(known)==5,
                                        matches_full_reference=predictions[cid]["prediction"]==claims[cid]["claim_label"]))
    results["retrieval_diagnostic_groups"] = {}
    ranked={name:{r["cid"]:[p["pid"] for p in r["retrieved"]] for r in read_jsonl(HERE/"inputs/upstream"/(name+"_top20.jsonl"))} for name in ("bm25","dense","hybrid")}
    results["retrieval_paired"]={}
    for method in ("dense","hybrid"):
        for k in (5,10):
            sides=[]
            for name in ("bm25",method):
                sides.append([dict(cid=cid,cluster=str(c["topic"]),reference_label="hit",
                    prediction="hit" if set(ranked[name][cid][:k]) & set(c["gold"]) else "miss") for cid,c in sorted(claims.items())])
            results["retrieval_paired"]["bm25_to_"+method+"_hit@"+str(k)]=paired(*sides)
    for name in ("bm25","dense"):
        results["retrieval_diagnostic_groups"][name] = {}
        for profile in ("no_annotated_passage","Insufficient","Supported","Refuted","Conflicting"):
            group = [r for r in diagnostic_rows if r["condition"]==name and r["annotated_visible_profile"]==profile]
            results["retrieval_diagnostic_groups"][name][profile] = dict(n=len(group), reference_matches=sum(r["matches_full_reference"] for r in group))
    write_csv(HERE / "results/retrieval_diagnostics.csv", diagnostic_rows,
              ["cid","condition","reference_label","prediction","annotated_visible_profile","annotated_passages","unannotated_passages","full_bag_annotated","matches_full_reference"])
    # Thinking-only ablation: validate parameter and input equality before comparing scores.
    old_manifest = json.loads((HERE / "inputs/legacy/thinking_low_manifest.json").read_text())
    new_manifest = manifests["ablation"]
    if old_manifest["sampling"] != new_manifest["sampling"] or old_manifest["revision"] != new_manifest["revision"]:
        raise ValueError("Thinking ablation changed sampling or model")
    if old_manifest["versions"] != new_manifest["versions"]:
        raise ValueError("Thinking ablation changed inference package versions")
    legacy_refs = unique(read_jsonl(HERE / "inputs/legacy/evaluation.jsonl"))
    new = unique(stages["ablation"])
    old = unique(read_jsonl(HERE / "inputs/legacy/thinking_low_predictions.jsonl"))
    for dataset in ("healthver","scifact"):
        refs = [r for r in legacy_refs.values() if r["dataset"]==dataset]
        left = [dict(r,prediction=new[r["uid"]]["prediction"],confidence=new[r["uid"]]["confidence"]) for r in refs]
        right = [dict(r,prediction=old[r["uid"]]["prediction"] or "INVALID",confidence=old[r["uid"]]["confidence"]) for r in refs]
        labels = LABELS if dataset=="healthver" else LABELS[:3]
        results["ablation"][dataset] = dict(thinking_off=classification(left,labels), thinking_low=classification(right,labels),
                                           paired_off_to_low=paired(left,right))
    # Count stance-label confusions to locate errors passed into aggregation.
    failures = Counter()
    for r in stance_scored:
        if r["prediction"] == r["reference_label"]:
            failures["reference_match"] += 1
        elif r["prediction"] not in STANCES:
            failures["invalid"] += 1
        elif r["reference_label"]=="Neutral":
            failures["neutral_to_decisive"] += 1
        elif r["prediction"]=="Neutral":
            failures["decisive_to_neutral"] += 1
        else:
            failures["opposite_decisive_stance"] += 1
    results["stance_failure_counts"] = dict(failures)
    # Fixed purposive case-selection algorithm, no test-driven changes to the model or inputs.
    review = []
    for condition in ("bm25","dense","gold","clean","noise_random","noise_hard","conflict_1S1R"):
        candidates = [r for r in condition_rows[condition] if r["prediction"] != r["reference_label"]]
        review.extend(dict(r,review_type="disagreement",reviewer="",failure_type="",review_notes="") for r in candidates[:3])
    for condition in ("bm25","dense","gold"):
        candidates = [r for r in condition_rows[condition] if r["prediction"] == r["reference_label"]]
        review.extend(dict(r,review_type="reference_match",reviewer="",failure_type="",review_notes="") for r in candidates[:2])
    # Raw case packets preserve the actual passages so a human can audit semantics without guessing.
    request_index = {r["uid"]:r for r in bag_requests}
    packets = []
    for r in review:
        packets.append(dict(r, passages=[dict(p,annotated_stance=gold.get((r["cid"],p["pid"]))) for p in request_index[r["uid"]]["passages"]]))
    from common import write_jsonl
    write_jsonl(HERE / "results/review_packets.jsonl",packets)
    write_csv(HERE / "results/review_queue.csv",review,
              ["uid","cid","condition","review_type","claim","reference_label","prediction","confidence","reason","reviewer","failure_type","review_notes"])
    write_csv(HERE / "results/predictions_with_references.csv", joined,
              ["uid","cid","condition","claim","reference_label","prediction","confidence","reason","parse_error"])
    dump(HERE / "results/metrics.json", results)
    dump(HERE / "results/run_manifest_summary.json", manifests)
    print("All complete runs evaluated; exports and review packets created.")


if __name__ == "__main__":
    main()

"""Independent final audit. Never declares queued, partial or failed experiments complete."""
import argparse
import csv
import datetime
import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path

from common import HERE, ROOT, LABELS, STANCES, digest, dump, messages, parse, read_jsonl, settings, unique, verify_inputs


def read_csv(path):
    with path.open(encoding="utf-8",newline="") as stream:
        return list(csv.DictReader(stream))


def artifact_files():
    # The postprocessor cannot hash its own live stdout before it finishes writing.
    return [p for p in HERE.rglob("*") if p.is_file() and not set(p.relative_to(HERE).parts)&{"local","work","__pycache__"}
            and p!=HERE/"checksums.json" and p.suffix!=".pyc"
            and not (p.parent.name=="logs" and p.name.startswith("analysis-") and p.suffix==".log")]


def independently_check(rows, metrics, labels):
    n = len(rows)
    if not n:
        assert metrics["n"] == 0
        return
    counts = Counter((r["reference_label"],r["prediction"]) for r in rows)
    accuracy = sum(counts[(label,label)] for label in labels)/n
    f1s = []
    for label in labels:
        refs = sum(value for (true,pred),value in counts.items() if true==label)
        preds = sum(value for (true,pred),value in counts.items() if pred==label)
        f1s.append(2*counts[(label,label)]/(refs+preds) if refs+preds else 0)
    assert metrics["n"] == n
    assert math.isclose(metrics["accuracy"],accuracy,abs_tol=1e-12)
    assert math.isclose(metrics["macro_f1"],sum(f1s)/len(f1s),abs_tol=1e-12)
    for label in labels:
        for pred,count in metrics["confusion_matrix"][label].items():
            assert counts[(label,pred)] == count


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--refresh",action="store_true",help="Regenerate report/log artifact hashes after critical raw-input audits still pass")
    args = p.parse_args()
    freeze = verify_inputs()
    historical=ROOT/"baseline/results/23768711"
    assert digest(historical/"evaluation.jsonl")==digest(HERE/"inputs/legacy/evaluation.jsonl")
    for mode in ("greedy","thinking_low"):
        for name in ("manifest.json","predictions.jsonl"):
            assert digest(historical/mode/name)==digest(HERE/"inputs/legacy"/(mode+"_"+name)), "Historical baseline was modified"
    preflight = json.loads((HERE / "preflight.json").read_text())
    assert preflight["complete"] and preflight["freeze_sha256"]==digest(HERE / "inputs/freeze.json")
    metrics = json.loads((HERE / "results/metrics.json").read_text())
    qwen_spec=json.loads((HERE/"inputs/model_manifest.json").read_text())
    nli_spec=json.loads((HERE/"nli_model_manifest.json").read_text())
    assert metrics["input_freeze_sha256"] == digest(HERE / "inputs/freeze.json")
    actual = {}
    checked = 0
    for stage in ("rag","stance","noise","ablation","nli"):
        source = HERE / "inputs/requests" / ("stance.jsonl" if stage=="nli" else stage+".jsonl")
        requests = read_jsonl(source)
        path = HERE / "runs" / stage
        raw = read_jsonl(path / "predictions.jsonl")
        unique(raw)
        manifest = json.loads((path / "manifest.json").read_text())
        assert manifest["complete"] and len(raw)==len(requests)==manifest["n"]
        assert [r["uid"] for r in raw]==[r["uid"] for r in requests]
        assert manifest["predictions_sha256"]==digest(path / "predictions.jsonl")
        assert manifest["input_sha256"]==digest(source)
        assert manifest["revision"]==(nli_spec["revision"] if stage=="nli" else qwen_spec["revision"])
        assert manifest["model"]==(nli_spec["model"] if stage=="nli" else qwen_spec["model"])
        if stage=="nli":
            assert manifest["model_manifest_sha256"]==digest(HERE/"nli_model_manifest.json")
        else:
            assert manifest["dtype"]=="bfloat16" and manifest["batch_size"]==16 and manifest["max_model_len"]==8192
        for name,sha in manifest["source_sha256"].items():
            assert digest(HERE / name)==sha, "Inference source changed after run: "+name
        for record,request in zip(raw,requests):
            assert record["cid"]==request["cid"]
            if stage=="nli":
                assert record["prediction"] in STANCES
                scores=[record[k] for k in ("p_support","p_refute","p_neutral")]
                assert all(math.isfinite(x) and 0<=x<=1 for x in scores)
                assert abs(sum(scores)-1)<1e-5
                assert abs(max(scores)-record["confidence"])<1e-7
                score_map=dict(zip(STANCES,scores))
                assert score_map[record["prediction"]]>=max(scores)-1e-7
                assert record["truncated"]==(record["original_tokens"]>512)
            else:
                answer,error=parse(record["raw_output"],record["finish_reason"],stage,[p["pid"] for p in request["passages"]])
                assert error==record["parse_error"]
                assert record["prediction"]==(answer.get("stance",answer.get("label")) if answer else "INVALID")
                assert record["confidence"]==(answer["confidence"] if answer else None)
                assert record["reason"]==(answer["reason"] if answer else None)
                if stage in ("rag","noise"):
                    for key in ("supporting_pids","refuting_pids","unshown_citation_ids"):
                        assert record[key]==(answer.get(key,[]) if answer else [])
        if stage!="nli":
            assert manifest["sampling"]==settings(stage)
            prompts=read_jsonl(path / "prompts.jsonl")
            assert manifest["prompts_sha256"]==digest(path / "prompts.jsonl")
            assert len(prompts)==len(requests)
            assert hashlib.sha256(json.dumps([p["prompt"] for p in prompts],ensure_ascii=False).encode()).hexdigest()==manifest["prompt_bundle_sha256"]
            for prompt,request in zip(prompts,requests):
                assert prompt["uid"]==request["uid"]
                assert prompt["messages"]==messages(request,stage)
                assert all(message["content"] in prompt["prompt"] for message in prompt["messages"])
        actual[stage]=dict(n=len(raw),invalid=sum(r["prediction"]=="INVALID" for r in raw),job_id=manifest["slurm_job_id"])
    scored=read_csv(HERE / "results/predictions_with_references.csv")
    for condition,value in metrics["conditions"].items():
        rows=[r for r in scored if r["condition"]==condition]
        independently_check(rows,value["all"],LABELS)
        independently_check([r for r in rows if r["reference_label"] in LABELS[:2]],value["decisive_reference_subset"],LABELS[:2])
        checked+=2
    stance=read_csv(HERE / "results/stance_scored.csv")
    independently_check(stance,metrics["stance"]["llm"],STANCES)
    checked+=1
    gold=read_csv(HERE/"inputs/gold_pairs.csv")
    nli_actual={(r["cid"],r["pid"]):r["prediction"] for r in read_jsonl(HERE/"runs/nli/predictions.jsonl")}
    nli_upstream={(r["cid"],r["pid"]):r["stance"] for r in read_csv(HERE/"inputs/upstream/nli_stance.csv")}
    for name,lookup in (("nli_pinned",nli_actual),("nli_upstream_unpinned",nli_upstream)):
        rows=[dict(reference_label=r["label"],prediction=lookup[(r["cid"],r["pid"])]) for r in gold]
        independently_check(rows,metrics["stance"][name],STANCES)
        checked+=1
    aggregates=read_csv(HERE / "results/aggregation_predictions.csv")
    for key,value in metrics["aggregation"].items():
        if "accuracy" not in value:
            continue
        source,condition,rule=key.split("/")
        rows=[r for r in aggregates if (r["source"],r["condition"],r["rule"])==(source,condition,rule)]
        independently_check(rows,value,LABELS)
        checked+=1
    gated=read_csv(HERE/"results/gated_predictions.csv")
    for key,summary in metrics["gates"].items():
        rows=[r for r in gated if r["gate"]==key]
        assert len(rows)==summary["n"]
        keep=[r for r in rows if r["prediction"] in LABELS]
        decisive=[r for r in keep if r["prediction"] in LABELS[:2]]
        assert len(keep)==summary["retained"] and len(decisive)==summary["decisive_retained"]
        if keep:
            assert math.isclose(sum(r["prediction"]==r["reference_label"] for r in keep)/len(keep),summary["selective_reference_agreement"],abs_tol=1e-12)
        if decisive:
            assert math.isclose(sum(r["prediction"]!=r["reference_label"] for r in decisive)/len(decisive),summary["decisive_reference_error_rate"],abs_tol=1e-12)
        source_name,condition,rule=key.split("/")
        if source_name=="joint_rag":
            base=[r for r in scored if r["condition"]==condition]
        else:
            base=[r for r in aggregates if (r["source"],r["condition"],r["rule"])==("llm",condition,rule)]
        keep_ids={r["cid"] for r in keep}
        assert len(base)==len(rows)
        assert summary["errors_rejected"]==sum(r["cid"] not in keep_ids and r["prediction"]!=r["reference_label"] for r in base)
        assert summary["correct_rejected"]==sum(r["cid"] not in keep_ids and r["prediction"]==r["reference_label"] for r in base)
        assert summary["remaining_errors"]==sum(r["prediction"]!=r["reference_label"] for r in keep)
        assert summary["invalid_source_outputs_rejected"]==sum(r["prediction"] not in LABELS for r in base)
        assert summary["valid_reference_disagreements_rejected"]+summary["invalid_source_outputs_rejected"]==summary["errors_rejected"]
        ranked=sorted([r for r in base if r["prediction"] in LABELS],key=lambda r:(-float(r["confidence"]),r["cid"]))
        control=ranked[:len(keep)]
        if control:
            assert math.isclose(sum(r["prediction"]==r["reference_label"] for r in control)/len(control),summary["confidence_control_reference_agreement"],abs_tol=1e-12)
        decisive_control=[r for r in ranked if r["prediction"] in LABELS[:2]][:len(decisive)]
        if decisive_control:
            assert math.isclose(sum(r["prediction"]!=r["reference_label"] for r in decisive_control)/len(decisive_control),summary["confidence_control_decisive_error_rate"],abs_tol=1e-12)
        checked+=1
    legacy_refs=unique(read_jsonl(HERE/"inputs/legacy/evaluation.jsonl"))
    ablation=unique(read_jsonl(HERE/"runs/ablation/predictions.jsonl"))
    low=unique(read_jsonl(HERE/"inputs/legacy/thinking_low_predictions.jsonl"))
    for dataset,value in metrics["ablation"].items():
        labels=LABELS if dataset=="healthver" else LABELS[:3]
        refs=[r for r in legacy_refs.values() if r["dataset"]==dataset]
        for name,source in (("thinking_off",ablation),("thinking_low",low)):
            rows=[dict(reference_label=r["reference_label"],prediction=source[r["uid"]]["prediction"] or "INVALID") for r in refs]
            independently_check(rows,value[name],labels)
            checked+=1
    jobs=json.loads((HERE / "jobs.json").read_text())
    accounting=json.loads((HERE / "results/slurm_accounting.json").read_text())
    assert accounting["jobs"]==jobs
    accounted={r["JobID"]:r for r in accounting["records"]}
    for stage,job in jobs.items():
        assert job in accounted, "Missing scheduler accounting: "+stage
        assert accounted[job]["State"]=="COMPLETED" and accounted[job]["ExitCode"]=="0:0", "Job did not finish successfully: "+stage
        if stage!="preflight":
            assert actual[stage]["job_id"]==job
    exports={p.name:len(read_csv(p)) for p in (HERE / "exports").glob("*.csv")}
    assert exports["llm_stance.csv"]==3349 and exports["llm_stance_all3922.csv"]==3922
    assert exports["nli_stance_pinned.csv"]==3349 and exports["nli_stance_pinned_all3922.csv"]==3922
    for condition,value in metrics["conditions"].items():
        assert exports["rag_"+condition+".csv"]==value["all"]["n"]
    for name in ("README.md","REPORT.md"):
        path=HERE/name
        for link in re.findall(r"\]\(([^)]+)\)",path.read_text()):
            if "://" not in link and not link.startswith("#"):
                # Verification.json is written below after every other audit passes.
                assert (path.parent/link).exists() or link=="results/verification.json", (name,link)
    verification=HERE / "results/verification.json"
    checksums_path=HERE / "checksums.json"
    if checksums_path.exists() and not args.refresh:
        expected=json.loads(checksums_path.read_text())
        assert set(expected)=={str(p.relative_to(HERE)) for p in artifact_files()}, "Published artifact set changed; audit and refresh intentionally"
        for name,sha in expected.items():
            assert digest(HERE/name)==sha, "Artifact changed: "+name
        print("All published artifact hashes and scientific audits pass.")
        return
    dump(verification,dict(verified=True,verified_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
         stages=actual,independent_metric_tables_checked=checked,exports=exports,
         frozen_inputs_verified=True,raw_outputs_reparsed=True,exact_message_whitelist_verified=True,
         all_scheduler_jobs_completed_exit_zero=True,historical_baseline_modified=False,
         upstream_nli_revision_unknown=True,evaluation_target="Annotated passage stances and combined claim-level evidence profiles",
         artifact_hash_exclusions=["local/","work/","__pycache__/","checksums.json","logs/analysis-*.log (live postprocessor stdout)"],
         note="Verified execution, input/output integrity, exact prompts, and independently recomputed evidence-label metrics."))
    files=artifact_files()
    dump(checksums_path,{str(p.relative_to(HERE)):digest(p) for p in sorted(files)})
    print("VERIFIED:",actual,"; independently recomputed metric tables:",checked)


if __name__=="__main__":
    main()

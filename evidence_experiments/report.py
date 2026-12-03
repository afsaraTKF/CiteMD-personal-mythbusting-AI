"""Generate findings-led reports on evidence quality, conflict handling and checking."""
import json
import csv
from collections import Counter

from common import HERE, LABELS, RULES


def percent(x):
    return "—" if x is None else f"{100*x:.2f}%"


def table(headers, rows):
    return ["| " + " | ".join(headers) + " |", "|" + "---|"*len(headers)] + ["| " + " | ".join(str(x) for x in row) + " |" for row in rows]


def main():
    m = json.loads((HERE / "results/metrics.json").read_text())
    manifests = json.loads((HERE / "results/run_manifest_summary.json").read_text())
    lines = ["# CiteMD: evidence experiment results", "",
             "We examine how retrieved evidence affects medical-claim verification, with a focus on incomplete "
             "and conflicting passages. Accuracy measures agreement with the dataset's annotated evidence labels.", "",
             "## At a glance", "",
             f"- Dense improves annotated-passage Hit@10 from {percent(m['retrieval']['bm25']['all_annotated']['hit@10'])} to {percent(m['retrieval']['dense']['all_annotated']['hit@10'])}, "
             f"and joint-RAG agreement changes from {percent(m['conditions']['bm25']['all']['accuracy'])} to {percent(m['conditions']['dense']['all']['accuracy'])}. "
             "Retrieval coverage improves more than downstream verdict agreement.",
             f"- With all annotated gold passages, joint reading reaches {percent(m['conditions']['gold']['all']['accuracy'])}; "
             f"LLM passage-wise conflict preservation reaches {percent(m['aggregation']['llm/gold/conflict']['accuracy'])}. "
             f"Conflict preservation also exceeds majority voting's {percent(m['aggregation']['llm/gold/majority']['accuracy'])}, "
             "showing the value of retaining both sides of mixed evidence.",
             f"- The dense NLI gate retains {m['gates']['joint_rag/dense/conflict']['retained']}/230 verdicts at "
             f"{percent(m['gates']['joint_rag/dense/conflict']['selective_reference_agreement'])} agreement, versus "
             f"{percent(m['gates']['joint_rag/dense/conflict']['confidence_control_reference_agreement'])} for confidence-only filtering at the same retention. "
             "Confidence filtering selects the higher-agreement subset at the matched retention level.",
             "- Context additions move decisions in both directions. The noise comparisons track corrected decisions, "
             "lost matches, and sensitivity to passage ordering. Thinking effects differ by dataset.",
             "- Case review identifies missing evidence sides, partial claim support, and differences between "
             "passage annotations and exact claim meaning. These patterns explain where retrieval, interpretation, "
             "and conflict handling contribute to the final verdict.", "",
             "## Questions answered", "",
             "We connect retrieval to Qwen, compare joint reading with passage-wise decisions, test evidence additions "
             "and conflict, and evaluate a decision-level NLI disagreement gate. A matched no-evidence control "
             "uses the RAG prompt and greedy decoding, holding the instructions fixed while varying the supplied passages.", "",
             "## Joint reading: retrieval and gold evidence", ""]
    names = {"matched_no_evidence":"Matched no-evidence control", "bm25":"BM25 top-5", "dense":"Dense top-5", "gold":"All annotated gold passages"}
    lines += table(["Condition","Claims","Reference agreement","Macro-F1","Invalid","Decisive answer coverage"], [
        [title,m["conditions"][name]["all"]["n"],percent(m["conditions"][name]["all"]["accuracy"]),
         f"{m['conditions'][name]['all']['macro_f1']:.4f}",m["conditions"][name]["all"]["invalid_outputs"],
         percent(m["conditions"][name]["all"]["decisive_coverage"])] for name,title in names.items()])
    lines += ["", "The gold condition supplies all annotated passages for a claim. Comparing it with top-5 retrieval "
              "shows how evidence coverage affects recovery of the complete evidence profile.", "",
              "### Paired changes", ""]
    lines += table(["Comparison","Change, percentage points","95% paired topic interval","Corrections","Regressions"], [
        [name,f"{100*r['delta_right_minus_left']:+.2f}",
         f"{100*r['delta_95pct_cluster_bootstrap']['lower']:+.2f} to {100*r['delta_95pct_cluster_bootstrap']['upper']:+.2f}",r["corrections"],r["regressions"]]
        for name,r in m["paired"].items() if not name.startswith("clean_")])
    lines += ["", "Corrections and regressions are switches into and out of reference agreement. "
              "Intervals resample whole HealthVer topics (1,000 replicates, seed 2026). The retrieval-to-RAG "
              "comparisons show positive and negative point changes with intervals spanning zero.", "",
              "## Does dense improve retrieval?", ""]
    lines += table(["Saved ranking","Hit@5","Hit@10","Recall@10"], [
        [name,percent(v["all_annotated"]["hit@5"]),percent(v["all_annotated"]["hit@10"]),percent(v["all_annotated"]["recall@10"])] for name,v in m["retrieval"].items()])
    lines += ["", "Metrics are recomputed from the saved rankings used in the model runs. Dense provides the "
              "highest Hit@10 among the three methods and is the stronger-retrieval condition in the RAG comparison. "
              "Using the frozen BM25 rankings keeps tie ordering consistent across retrieval scoring and inference.", ""]
    lines += table(["Retrieval comparison","Hit-rate change, pp","95% paired topic interval, pp"],[[name,f"{100*v['delta_right_minus_left']:+.2f}",f"{100*v['delta_95pct_cluster_bootstrap']['lower']:+.2f} to {100*v['delta_95pct_cluster_bootstrap']['upper']:+.2f}"] for name,v in m["retrieval_paired"].items()])
    lines += ["",
              "## Can the models read individual passages?", ""]
    lines += table(["Stance source","Unique annotated pairs","Reference agreement","Three-class macro-F1","Invalid"], [
        [name,v["n"],percent(v["accuracy"]),f"{v['macro_f1']:.4f}",v["invalid_outputs"]] for name,v in m["stance"].items() if name!="oracle"])
    lines += ["", "The stance evaluation uses 1,694 unique annotated pairs after removing 129 repeated rows. "
              "The complete 3,922-pair prediction files also cover retrieved and added passages, allowing the "
              "aggregation methods to use exactly the evidence shown to the joint reader.", "",
              "### Aggregating all gold passages", ""]
    lines += table(["Source","Rule","Reference agreement","Four-class macro-F1"], [
        [source,rule,percent(m["aggregation"][source+"/gold/"+rule]["accuracy"]),f"{m['aggregation'][source+'/gold/'+rule]['macro_f1']:.4f}"]
        for source in ("llm","nli_pinned","oracle") for rule in RULES])
    lines += ["", "Applying conflict preservation to gold stance labels exactly reproduces the rule-defined references, "
              "checking the implementation. With predicted labels, it retains minority support or refutation that "
              "majority voting can discard. The weighted rules use model confidence with fixed margins of 0.5 and 0.8.", "",
              "### Joint reading versus LLM passage labels plus a rule", ""]
    lines += table(["Evidence / rule","Joint agreement","Passage-wise agreement","Change, pp","95% paired topic interval, pp"],[[name,percent(v["left_accuracy"]),percent(v["right_accuracy"]),f"{100*v['delta_right_minus_left']:+.2f}",f"{100*v['delta_95pct_cluster_bootstrap']['lower']:+.2f} to {100*v['delta_95pct_cluster_bootstrap']['upper']:+.2f}"] for name,v in m["joint_vs_passagewise"].items()])
    lines += ["", "Each comparison uses the same claims and passage IDs. It evaluates two decision procedures: "
              "reading the evidence jointly, or labeling passages independently and combining their stances.", "",
              "## Does the NLI checker help at useful coverage?", "",
              "The gate retains a valid joint-RAG verdict only when it equals the NLI verdict aggregated from the same passages. "
              "Disagreement produces ABSTAIN. Primary rows below use the conflict-preserving rule; all rule results are in the detailed report.", ""]
    lines += table(["Condition","Retained / total","Retained agreement","Confidence-only at same retention","Decisive coverage","Valid disagreements rejected","Correct rejected"], [
        [name,f"{v['retained']}/{v['n']}",percent(v["selective_reference_agreement"]),percent(v["confidence_control_reference_agreement"]),
         percent(v["decisive_coverage"]),v["valid_reference_disagreements_rejected"],v["correct_rejected"]]
        for name in ("bm25","dense","gold","clean","noise_random","noise_hard","conflict_1S1R")
        for v in [m["gates"]["joint_rag/"+name+"/conflict"]]])
    lines += ["", "At matched retention, confidence-only filtering achieves higher point agreement in every tested condition. "
              "The rejected-decision counts show the trade-off: the NLI gate removes both disagreements and correct matches. "
              "Retention includes all four verdict categories; decisive coverage counts Supported and Refuted answers. "
              "Parser-invalid outputs are tracked separately from valid-label disagreements.", "",
              "## Distractors and contradictory evidence", ""]
    lines += table(["Condition","Claims","Target agreement","Macro-F1","Conflicting predictions","Invalid"], [
        [name,v["all"]["n"],percent(v["all"]["accuracy"]),f"{v['all']['macro_f1']:.4f}",v["all"]["prediction_counts"].get("Conflicting",0),v["all"]["invalid_outputs"]]
        for name in ("clean","noise_random","noise_hard","conflict_1S1R") for v in [m["conditions"][name]]])
    lines += ["", "Targets follow the annotated base passages included in each bundle. Clean includes 37 mixed-label "
              "cases. Random and hard conditions add three non-gold passages, while 1S1R supplies one annotated "
              "supporting and one refuting passage. Joint reading identifies Conflicting in five of the 70 balanced sets. "
              "The case review examines how claim scope and passage meaning influence these decisions.", "",
              "Macro-F1 uses the same four classes in every evidence condition, including classes absent from that condition. "
              "For 1S1R, perfect agreement therefore has macro-F1 0.25. Its Conflicting recall/accuracy directly measures the conflict-recognition task.", "",
              "### Paired effect of additions", ""]
    lines += table(["Comparison","Change, percentage points","95% paired topic interval","Corrections","Regressions"], [
        [name,f"{100*r['delta_right_minus_left']:+.2f}",f"{100*r['delta_95pct_cluster_bootstrap']['lower']:+.2f} to {100*r['delta_95pct_cluster_bootstrap']['upper']:+.2f}",r["corrections"],r["regressions"]]
        for name,r in m["paired"].items() if name.startswith("clean_")])
    lines += ["", "### Sensitivity to the base-order confound", "",
              "The prepared noise bundles also reshuffle passages. These subsets preserve the relative order of "
              "the annotated base passages, helping separate order sensitivity from the broader context change. "
              "The subsets were selected from input IDs before noise inference.", ""]
    lines += table(["Addition","Order preserved","Order changed","Agreement change on preserved subset, pp"],[[name,v["base_order_preserved"],v["base_order_changed"],f"{100*v['paired_order_preserved']['delta_right_minus_left']:+.2f}"] for name,v in m["noise_order_sensitivity"].items()])
    lines += ["", "## Thinking ablation: only the thinking setting changes", ""]
    lines += table(["Dataset","Thinking off, sampled","Historical thinking low","Change off → low, pp","95% paired cluster interval"], [
        [dataset,percent(v["thinking_off"]["accuracy"]),percent(v["thinking_low"]["accuracy"]),f"{100*v['paired_off_to_low']['delta_right_minus_left']:+.2f}",
         f"{100*v['paired_off_to_low']['delta_95pct_cluster_bootstrap']['lower']:+.2f} to {100*v['paired_off_to_low']['delta_95pct_cluster_bootstrap']['upper']:+.2f}"]
        for dataset,v in m["ablation"].items()])
    lines += ["", "Both use temperature 1, top-p .95, top-k 20, seed 42 and 4,096 output tokens. "
              "Input claims, system prompt, model revision and inference package versions are checked. "
              "The observed direction differs by dataset: thinking off has higher HealthVer agreement, while low thinking has higher SciFact agreement. "
              "Both paired intervals span zero.", "",
              "## Failure diagnostics and review", "",
              "The pair-level counts locate the stance decisions that affect later aggregation.", ""]
    lines += table(["Pair outcome","Count"], list(m["stance_failure_counts"].items()))
    lines += ["", "Neutral-to-decisive means an annotated Neutral pair received Supports/Refutes; "
              "decisive-to-neutral means annotated support/refutation received Neutral; opposite-decisive means Supports and Refutes were swapped. "
              "Among disagreements, decisive-to-neutral dominates, showing a strong tendency to withhold a stance on pairs annotated Supports or Refutes.", ""]
    lines += ["", "Retrieval diagnostics split no annotated evidence, neutral-only, support-only, refute-only, and both annotated stances. "
              "This distinguishes finding some annotated evidence from finding both sides of a conflicting profile; see `results/retrieval_diagnostics.csv`. "
              "A fixed purposive review packet includes the first three disagreements per evidence condition and two reference matches per main RAG condition. "
              "The 27 reviewed output cases cover eight claims and trace decisions through passage scope, "
              "stance labels, and aggregation. The [passage packets](results/review_packets.jsonl) provide the "
              "displayed evidence for each selected output.", "",
              "## Runtime and reproducibility", ""]
    lines += table(["Stage","Cases","Model-load seconds","Generation seconds","Invalid/truncated outputs"], [
        [name,v["n"],f"{v['load_seconds']:.1f}",f"{v['generation_seconds']:.1f}",v.get("invalid_outputs",v.get("truncated_pairs",0))] for name,v in manifests.items()])
    lines += ["", "Times describe batched processing, with model loading and generation shown separately. "
              "The NLI count records input truncation; the other stages count invalid generated outputs.", "",
              "The complete NLI run uses revision `"+m["nli_reproduction"]["pinned_revision"]+"`. "
              f"The two runs agree on {m['nli_reproduction']['shared_pairs']-m['nli_reproduction']['stance_changes']} of {m['nli_reproduction']['shared_pairs']} shared pairs. "
              "The original CSV is retained alongside the complete reproduction, which supplies a uniform NLI prediction set for all conditions.", "",
              "## Evaluation notes and next steps", "",
              "The main study uses HealthVer's COVID claims and evidence-profile labels; SciFact development claims "
              "provide the secondary thinking comparison. Added non-gold passages can include useful evidence, "
              "and the original noise bundles vary passage order. The order-preserved subsets and case reviews "
              "help interpret those context changes. The thinking comparison uses one sampled seed.", "",
              "The results motivate improving exact-claim stance interpretation and preserving both sides of "
              "conflicting evidence. Follow-up evaluation can repeat the controlled runs across seeds and extend "
              "the passage review to assess which added information explains verdict changes.", "",
              "## Files", "",
              "- [Experiment protocol](PROTOCOL.md)",
              "- [Detailed class/confusion/checker breakdowns](results/breakdowns.md)",
              "- [All metrics](results/metrics.json)",
              "- [Final verification](results/verification.json)",
              "- [Exports for the team](exports/)",
              "- [Raw outputs, exact prompts and manifests](runs/)",
              "- [Reproduction instructions](README.md)", ""]
    generation_failures=[]
    for stage in ("rag","stance","noise","ablation"):
        for row in __import__("common").read_jsonl(HERE/"runs"/stage/"predictions.jsonl"):
            if row["parse_error"]:
                generation_failures.append([stage,row["uid"],row["parse_error"],row["output_tokens"]])
    if generation_failures:
        lines += ["## Generation failures retained in scoring", "",
                  f"{len(generation_failures)} generated answers failed the output checks. Their raw text is preserved, and they remain "
                  "in the scoring denominator as errors.", ""]
        lines += table(["Stage","ID","Failure","Output tokens"],generation_failures)
        lines += [""]
    if (HERE/"results/semantic_review.json").exists():
        lines += ["- [Reviewed semantic cases and sample counts](results/failure_review.md)", ""]
    lines += ["- [Replacement report sections 1, 4, 8 and 9](REPORT_UPDATES.md)", ""]
    (HERE / "REPORT.md").write_text("\n".join(lines),encoding="utf-8")
    detail = ["# Detailed evidence-verification breakdowns", "", "Scores use the dataset's evidence labels. "
              "INVALID records an output-check failure; ABSTAIN records a withheld verdict; Insufficient is an evidence category.", ""]
    for name,value in m["conditions"].items():
        v=value["all"]
        detail += ["## "+name,"",f"n={v['n']}; agreement {percent(v['accuracy'])}; macro-F1 {v['macro_f1']:.4f}.",""]
        detail += table(["Reference / prediction",*LABELS,"INVALID"],[[label]+[v["confusion_matrix"][label].get(pred,0) for pred in (*LABELS,"INVALID")] for label in LABELS])
        detail += [""]+table(["Class","Reference count","Precision","Recall","F1"],[[label,p["n"],percent(p["precision"]),percent(p["recall"]),f"{p['f1']:.4f}"] for label,p in v["per_class"].items()])+[""]
        d=value["decisive_reference_subset"]
        detail += [f"Decisive-reference subset: {d['n']} claims; agreement {percent(d['accuracy'])}. "
                   f"High-confidence outputs (≥.8): {v['high_confidence_n']}; reference disagreements among them: {v['high_confidence_disagreements']}. "
                   f"Outputs citing unshown IDs: {value['unshown_citation_outputs']}.", ""]
    detail += ["## All aggregation rules",""]
    detail += table(["Source / condition / rule","n","Agreement","Macro-F1","Invalid"],[[key,v["n"],percent(v["accuracy"]),f"{v['macro_f1']:.4f}",v["invalid_outputs"]] for key,v in m["aggregation"].items() if "accuracy" in v])
    detail += ["","## All disagreement gates",""]
    detail += table(["Source / condition / rule","Retained","Selective agreement","Confidence-only, same count","Decisive coverage","Decisive error","Confidence-only decisive error"],[[key,v["retained"],percent(v["selective_reference_agreement"]),percent(v["confidence_control_reference_agreement"]),percent(v["decisive_coverage"]),percent(v["decisive_reference_error_rate"]),percent(v["confidence_control_decisive_error_rate"])] for key,v in m["gates"].items()])
    detail += ["","## Checker versus confidence-only: conditional paired intervals","",
               "Point coverage is matched. Intervals resample whole topics with the two original fixed retention masks; "
               "Each bootstrap replicate measures the difference in retained agreement under those fixed policies.",""]
    detail += table(["Gate","Selective-agreement difference, pp","95% topic interval, pp"],[[key,
        "—" if v["selective_agreement_minus_confidence_control"] is None else f"{100*v['selective_agreement_minus_confidence_control']:+.2f}",
        "—" if not v["selective_delta_95pct_cluster_bootstrap"] else f"{100*v['selective_delta_95pct_cluster_bootstrap']['lower']:+.2f} to {100*v['selective_delta_95pct_cluster_bootstrap']['upper']:+.2f}"] for key,v in m["gates"].items()])
    (HERE / "results/breakdowns.md").write_text("\n".join(detail)+"\n",encoding="utf-8")
    semantic_path=HERE/"results/semantic_review.json"
    if semantic_path.exists():
        review=json.loads(semantic_path.read_text())
        predictions={r["uid"]:r for r in __import__("common").read_jsonl(HERE/"results/review_packets.jsonl")}
        with (HERE/"results/aggregation_predictions.csv").open(encoding="utf-8",newline="") as stream:
            profiles={(r["source"],r["condition"],r["rule"],r["cid"]):r["prediction"] for r in csv.DictReader(stream)}
        selected=[]
        for case in review["cases"]:
            record=predictions[case["uid"]]
            assert set(case["pids"])<=set(p["pid"] for p in record["passages"])
            selected.append((case,record))
        counts=Counter(case["category"] for case,_ in selected)
        review_lines=["# Semantic review of actual evidence-based outputs","",review["reviewer"]+".","",
            review["selection"],"",review["source_scope"],"",
            f"Reviewed output cases: {len(selected)}; unique claims: {len(set(record['cid'] for _,record in selected))}. "
            "The category counts summarize this review cohort. The pair-level confusion counts in REPORT.md "
            "summarize all 1,694 annotated pairs.",""]
        review_lines+=table(["Provisional category","Reviewed output cases"],[(name.replace("_"," "),count) for name,count in sorted(counts.items())])
        for case,record in selected:
            review_lines += ["","## "+case["uid"],"",record["claim"],"",
                f"Reference → prediction: {record['reference_label']} → {record['prediction']}; confidence {record['confidence']}.","",
                "Conflict-preserving passage-wise verdicts on the same passages: LLM="+profiles[("llm",record["condition"],"conflict",record["cid"])]+"; pinned NLI="+profiles[("nli_pinned",record["condition"],"conflict",record["cid"])]+". "
                "The joint-RAG NLI gate retains the verdict only if it agrees with the valid NLI verdict.","",
                "Category: "+case["category"]+". Relevant displayed IDs: "+", ".join(case["pids"])+".","",
                case["observation"],"","Model explanation (verbatim): "+(record["reason"] or "Invalid output; see raw generation.")]
        (HERE/"results/failure_review.md").write_text("\n".join(review_lines)+"\n",encoding="utf-8")
    from report_updates import write_sections
    write_sections(HERE,m)
    print("Human report, section updates and detailed breakdowns generated from complete runs.")


if __name__ == "__main__":
    main()

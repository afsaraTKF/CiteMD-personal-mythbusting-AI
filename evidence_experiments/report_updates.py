"""Generate replacements for the four outdated submitted-report sections."""


def write_sections(directory,m):
    from report import percent,table
    delta=m["paired"]["bm25_to_dense"]
    gate=m["gates"]["joint_rag/dense/conflict"]
    lines=["# Suggested replacements for submitted report sections 1, 4, 8 and 9","",
        "These sections summarize the completed experiments on evidence quality, conflict handling, and claim verification.","",
        "## 1. System implemented so far","",
        "The search and language-model components are connected and evaluated on 230 HealthVer test claims. "
        "Qwen/Qwen3.8-27B reads BM25 top-5, dense top-5, or all annotated gold passages and produces a verdict, confidence, explanation and passage IDs. "
        "A matched no-evidence control uses the same instructions and decoding. Passage-wise inference labels 3,922 unique claim–passage pairs: "
        "the original 3,349-pair annotated/retrieved union plus 573 pairs needed for the controlled evidence conditions. "
        "Majority, conflict-preserving and fixed confidence-weighted rules are evaluated. A separately pinned NLI reproduction covers the same 3,922 pairs. "
        "The original NLI CSV is retained for comparison with the complete reproduction.","",
        "## 4. Experiments and comparisons completed",""]
    lines+=table(["Condition","Claims","Reference agreement","Macro-F1"],[[name,m["conditions"][name]["all"]["n"],percent(m["conditions"][name]["all"]["accuracy"]),f"{m['conditions'][name]['all']['macro_f1']:.4f}"] for name in ("matched_no_evidence","bm25","dense","gold","clean","noise_random","noise_hard","conflict_1S1R")])
    lines += ["","Additional completed comparisons include stance evaluation on 1,694 deduplicated annotated pairs; "
        "all aggregation rules; NLI disagreement gating versus confidence-only filtering at equal coverage; "
        "retrieval evidence-profile diagnostics; whole-topic paired intervals; and a corrected thinking ablation on the original 530 claims. "
        "The fixed four-class macro-F1 includes absent classes; 1S1R is primarily interpreted using conflict recall/accuracy.","",
        "## 8. Changes attempted and their effects","",
        f"Dense raises saved-ranking Hit@10 from {percent(m['retrieval']['bm25']['all_annotated']['hit@10'])} to {percent(m['retrieval']['dense']['all_annotated']['hit@10'])}. "
        f"Joint-reading agreement changes from {percent(m['conditions']['bm25']['all']['accuracy'])} to {percent(m['conditions']['dense']['all']['accuracy'])} "
        f"({100*delta['delta_right_minus_left']:+.2f} percentage points; 95% paired topic interval "
        f"[{100*delta['delta_95pct_cluster_bootstrap']['lower']:+.2f}, {100*delta['delta_95pct_cluster_bootstrap']['upper']:+.2f}]). "
        f"Supplying all annotated gold passages gives {percent(m['conditions']['gold']['all']['accuracy'])} agreement. "
        "The difference between retrieval coverage and verdict agreement places the next challenge at evidence interpretation and combination.","",
        f"For dense joint RAG with the conflict-preserving NLI gate, {gate['retained']}/{gate['n']} verdicts are retained "
        f"with {percent(gate['selective_reference_agreement'])} agreement, versus {percent(gate['confidence_control_reference_agreement'])} "
        f"for confidence-only filtering at the same retention. Decisive answer coverage is {percent(gate['decisive_coverage'])}; "
        f"the gate rejects {gate['valid_reference_disagreements_rejected']} valid reference-disagreeing and {gate['correct_rejected']} reference-matching decisions, "
        f"plus {gate['invalid_source_outputs_rejected']} parser-invalid outputs. "
        "Together, retention, remaining errors, and rejected correct decisions describe the checker's accuracy–coverage trade-off.","",
        "Noise comparisons preserve the prepared bundles, disclose changes in base-passage order, and include an order-preserved sensitivity analysis. "
        "The thinking-off ablation holds temperature, top-p, top-k, seed, output budget, inputs and prompt fixed against the historical low-thinking run.",""]
    lines+=table(["Thinking comparison","Off, sampled","Low thinking","Change off → low, pp"],[[name,percent(v["thinking_off"]["accuracy"]),percent(v["thinking_low"]["accuracy"]),f"{100*v['paired_off_to_low']['delta_right_minus_left']:+.2f}"] for name,v in m["ablation"].items()])
    lines += ["","## 9. Remaining gaps relative to success criteria","",
        "The evidence-reading, retrieved-evidence, aggregation, controlled-context and NLI-gating components have now been evaluated. "
        "The results identify concrete follow-up work: improve exact-claim stance interpretation, retain minority evidence when passages conflict, "
        "and tune the trade-off between rejected errors and retained correct decisions. "
        "Further review of added passages can distinguish useful extra evidence from distracting context, and repeated seeds can assess the stability "
        "of the thinking results. HealthVer provides the COVID evidence-verification study; SciFact provides the secondary thinking comparison. "
        "See REPORT.md and results/metrics.json for the complete comparisons and paired intervals.",""]
    (directory/"REPORT_UPDATES.md").write_text("\n".join(lines),encoding="utf-8")

# Suggested replacements for submitted report sections 1, 4, 8 and 9

These sections summarize the completed experiments on evidence quality, conflict handling, and claim verification.

## 1. System implemented so far

The search and language-model components are connected and evaluated on 230 HealthVer test claims. Qwen/Qwen3.8-27B reads BM25 top-5, dense top-5, or all annotated gold passages and produces a verdict, confidence, explanation and passage IDs. A matched no-evidence control uses the same instructions and decoding. Passage-wise inference labels 3,922 unique claim–passage pairs: the original 3,349-pair annotated/retrieved union plus 573 pairs needed for the controlled evidence conditions. Majority, conflict-preserving and fixed confidence-weighted rules are evaluated. A separately pinned NLI reproduction covers the same 3,922 pairs. The original NLI CSV is retained for comparison with the complete reproduction.

## 4. Experiments and comparisons completed

| Condition | Claims | Reference agreement | Macro-F1 |
|---|---|---|---|
| matched_no_evidence | 230 | 42.17% | 0.3462 |
| bm25 | 230 | 39.57% | 0.3624 |
| dense | 230 | 43.48% | 0.3958 |
| gold | 230 | 50.87% | 0.4945 |
| clean | 183 | 44.81% | 0.3530 |
| noise_random | 183 | 42.08% | 0.3634 |
| noise_hard | 183 | 48.09% | 0.3572 |
| conflict_1S1R | 70 | 7.14% | 0.0333 |

Additional completed comparisons include stance evaluation on 1,694 deduplicated annotated pairs; all aggregation rules; NLI disagreement gating versus confidence-only filtering at equal coverage; retrieval evidence-profile diagnostics; whole-topic paired intervals; and a corrected thinking ablation on the original 530 claims. The fixed four-class macro-F1 includes absent classes; 1S1R is primarily interpreted using conflict recall/accuracy.

## 8. Changes attempted and their effects

Dense raises saved-ranking Hit@10 from 57.83% to 70.43%. Joint-reading agreement changes from 39.57% to 43.48% (+3.91 percentage points; 95% paired topic interval [-1.55, +9.36]). Supplying all annotated gold passages gives 50.87% agreement. The difference between retrieval coverage and verdict agreement places the next challenge at evidence interpretation and combination.

For dense joint RAG with the conflict-preserving NLI gate, 136/230 verdicts are retained with 45.59% agreement, versus 50.00% for confidence-only filtering at the same retention. Decisive answer coverage is 35.22%; the gate rejects 56 valid reference-disagreeing and 38 reference-matching decisions, plus 0 parser-invalid outputs. Together, retention, remaining errors, and rejected correct decisions describe the checker's accuracy–coverage trade-off.

Noise comparisons preserve the prepared bundles, disclose changes in base-passage order, and include an order-preserved sensitivity analysis. The thinking-off ablation holds temperature, top-p, top-k, seed, output budget, inputs and prompt fixed against the historical low-thinking run.

| Thinking comparison | Off, sampled | Low thinking | Change off → low, pp |
|---|---|---|---|
| healthver | 41.30% | 39.13% | -2.17 |
| scifact | 47.67% | 51.67% | +4.00 |

## 9. Remaining gaps relative to success criteria

The evidence-reading, retrieved-evidence, aggregation, controlled-context and NLI-gating components have now been evaluated. The results identify concrete follow-up work: improve exact-claim stance interpretation, retain minority evidence when passages conflict, and tune the trade-off between rejected errors and retained correct decisions. Further review of added passages can distinguish useful extra evidence from distracting context, and repeated seeds can assess the stability of the thinking results. HealthVer provides the COVID evidence-verification study; SciFact provides the secondary thinking comparison. See REPORT.md and results/metrics.json for the complete comparisons and paired intervals.

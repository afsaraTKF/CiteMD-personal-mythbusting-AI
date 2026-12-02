# CiteMD: evidence experiment results

We examine how retrieved evidence affects medical-claim verification, with a focus on incomplete and conflicting passages. Accuracy measures agreement with the dataset's annotated evidence labels.

## At a glance

- Dense improves annotated-passage Hit@10 from 57.83% to 70.43%, and joint-RAG agreement changes from 39.57% to 43.48%. Retrieval coverage improves more than downstream verdict agreement.
- With all annotated gold passages, joint reading reaches 50.87%; LLM passage-wise conflict preservation reaches 50.43%. Conflict preservation also exceeds majority voting's 43.91%, showing the value of retaining both sides of mixed evidence.
- The dense NLI gate retains 136/230 verdicts at 45.59% agreement, versus 50.00% for confidence-only filtering at the same retention. Confidence filtering selects the higher-agreement subset at the matched retention level.
- Context additions move decisions in both directions. The noise comparisons track corrected decisions, lost matches, and sensitivity to passage ordering. Thinking effects differ by dataset.
- Case review identifies missing evidence sides, partial claim support, and differences between passage annotations and exact claim meaning. These patterns explain where retrieval, interpretation, and conflict handling contribute to the final verdict.

## Questions answered

We connect retrieval to Qwen, compare joint reading with passage-wise decisions, test evidence additions and conflict, and evaluate a decision-level NLI disagreement gate. A matched no-evidence control uses the RAG prompt and greedy decoding, holding the instructions fixed while varying the supplied passages.

## Joint reading: retrieval and gold evidence

| Condition | Claims | Reference agreement | Macro-F1 | Invalid | Decisive answer coverage |
|---|---|---|---|---|---|
| Matched no-evidence control | 230 | 42.17% | 0.3462 | 0 | 75.65% |
| BM25 top-5 | 230 | 39.57% | 0.3624 | 0 | 52.61% |
| Dense top-5 | 230 | 43.48% | 0.3958 | 0 | 64.35% |
| All annotated gold passages | 230 | 50.87% | 0.4945 | 0 | 51.74% |

The gold condition supplies all annotated passages for a claim. Comparing it with top-5 retrieval shows how evidence coverage affects recovery of the complete evidence profile.

### Paired changes

| Comparison | Change, percentage points | 95% paired topic interval | Corrections | Regressions |
|---|---|---|---|---|
| matched_no_evidence_to_bm25 | -2.61 | -9.96 to +4.98 | 26 | 32 |
| matched_no_evidence_to_dense | +1.30 | -6.17 to +9.05 | 27 | 24 |
| matched_no_evidence_to_gold | +8.70 | -2.67 to +20.00 | 51 | 31 |
| bm25_to_dense | +3.91 | -1.55 to +9.36 | 22 | 13 |

Corrections and regressions are switches into and out of reference agreement. Intervals resample whole HealthVer topics (1,000 replicates, seed 2026). The retrieval-to-RAG comparisons show positive and negative point changes with intervals spanning zero.

## Does dense improve retrieval?

| Saved ranking | Hit@5 | Hit@10 | Recall@10 |
|---|---|---|---|
| bm25 | 48.70% | 57.83% | 17.93% |
| dense | 60.00% | 70.43% | 26.41% |
| hybrid | 59.13% | 68.70% | 24.12% |

Metrics are recomputed from the saved rankings used in the model runs. Dense provides the highest Hit@10 among the three methods and is the stronger-retrieval condition in the RAG comparison. Using the frozen BM25 rankings keeps tie ordering consistent across retrieval scoring and inference.

| Retrieval comparison | Hit-rate change, pp | 95% paired topic interval, pp |
|---|---|---|
| bm25_to_dense_hit@5 | +11.30 | +2.91 to +19.28 |
| bm25_to_dense_hit@10 | +12.61 | +5.57 to +19.53 |
| bm25_to_hybrid_hit@5 | +10.43 | +4.21 to +15.88 |
| bm25_to_hybrid_hit@10 | +10.87 | +5.86 to +16.56 |

## Can the models read individual passages?

| Stance source | Unique annotated pairs | Reference agreement | Three-class macro-F1 | Invalid |
|---|---|---|---|---|
| llm | 1694 | 54.49% | 0.5151 | 0 |
| nli_pinned | 1694 | 48.47% | 0.4426 | 0 |
| nli_upstream_unpinned | 1694 | 48.47% | 0.4426 | 0 |

The stance evaluation uses 1,694 unique annotated pairs after removing 129 repeated rows. The complete 3,922-pair prediction files also cover retrieved and added passages, allowing the aggregation methods to use exactly the evidence shown to the joint reader.

### Aggregating all gold passages

| Source | Rule | Reference agreement | Four-class macro-F1 |
|---|---|---|---|
| llm | conflict | 50.43% | 0.5006 |
| llm | majority | 43.91% | 0.4030 |
| llm | weighted_0.5 | 46.96% | 0.4542 |
| llm | weighted_0.8 | 43.91% | 0.4030 |
| nli_pinned | conflict | 43.04% | 0.4216 |
| nli_pinned | majority | 38.26% | 0.3508 |
| nli_pinned | weighted_0.5 | 40.00% | 0.3799 |
| nli_pinned | weighted_0.8 | 37.83% | 0.3428 |
| oracle | conflict | 100.00% | 1.0000 |
| oracle | majority | 73.04% | 0.6950 |
| oracle | weighted_0.5 | 82.61% | 0.8269 |
| oracle | weighted_0.8 | 73.04% | 0.6950 |

Applying conflict preservation to gold stance labels exactly reproduces the rule-defined references, checking the implementation. With predicted labels, it retains minority support or refutation that majority voting can discard. The weighted rules use model confidence with fixed margins of 0.5 and 0.8.

### Joint reading versus LLM passage labels plus a rule

| Evidence / rule | Joint agreement | Passage-wise agreement | Change, pp | 95% paired topic interval, pp |
|---|---|---|---|---|
| bm25/conflict | 39.57% | 32.17% | -7.39 | -13.39 to -1.38 |
| bm25/majority | 39.57% | 32.61% | -6.96 | -13.01 to -1.42 |
| dense/conflict | 43.48% | 41.74% | -1.74 | -7.95 to +4.57 |
| dense/majority | 43.48% | 40.43% | -3.04 | -9.13 to +2.85 |
| gold/conflict | 50.87% | 50.43% | -0.43 | -5.14 to +4.83 |
| gold/majority | 50.87% | 43.91% | -6.96 | -12.32 to -1.25 |

Each comparison uses the same claims and passage IDs. It evaluates two decision procedures: reading the evidence jointly, or labeling passages independently and combining their stances.

## Does the NLI checker help at useful coverage?

The gate retains a valid joint-RAG verdict only when it equals the NLI verdict aggregated from the same passages. Disagreement produces ABSTAIN. Primary rows below use the conflict-preserving rule; all rule results are in the detailed report.

| Condition | Retained / total | Retained agreement | Confidence-only at same retention | Decisive coverage | Valid disagreements rejected | Correct rejected |
|---|---|---|---|---|---|---|
| bm25 | 144/230 | 38.19% | 44.44% | 27.39% | 50 | 36 |
| dense | 136/230 | 45.59% | 50.00% | 35.22% | 56 | 38 |
| gold | 154/230 | 53.25% | 62.34% | 30.43% | 41 | 35 |
| clean | 120/183 | 37.50% | 55.00% | 32.24% | 26 | 37 |
| noise_random | 123/183 | 37.40% | 47.15% | 32.24% | 29 | 31 |
| noise_hard | 118/183 | 44.92% | 60.17% | 39.34% | 29 | 35 |
| conflict_1S1R | 38/70 | 2.63% | 5.26% | 25.71% | 28 | 4 |

At matched retention, confidence-only filtering achieves higher point agreement in every tested condition. The rejected-decision counts show the trade-off: the NLI gate removes both disagreements and correct matches. Retention includes all four verdict categories; decisive coverage counts Supported and Refuted answers. Parser-invalid outputs are tracked separately from valid-label disagreements.

## Distractors and contradictory evidence

| Condition | Claims | Target agreement | Macro-F1 | Conflicting predictions | Invalid |
|---|---|---|---|---|---|
| clean | 183 | 44.81% | 0.3530 | 4 | 0 |
| noise_random | 183 | 42.08% | 0.3634 | 5 | 0 |
| noise_hard | 183 | 48.09% | 0.3572 | 8 | 1 |
| conflict_1S1R | 70 | 7.14% | 0.0333 | 5 | 0 |

Targets follow the annotated base passages included in each bundle. Clean includes 37 mixed-label cases. Random and hard conditions add three non-gold passages, while 1S1R supplies one annotated supporting and one refuting passage. Joint reading identifies Conflicting in five of the 70 balanced sets. The case review examines how claim scope and passage meaning influence these decisions.

Macro-F1 uses the same four classes in every evidence condition, including classes absent from that condition. For 1S1R, perfect agreement therefore has macro-F1 0.25. Its Conflicting recall/accuracy directly measures the conflict-recognition task.

### Paired effect of additions

| Comparison | Change, percentage points | 95% paired topic interval | Corrections | Regressions |
|---|---|---|---|---|
| clean_to_noise_random | -2.73 | -6.99 to +1.57 | 7 | 12 |
| clean_to_noise_hard | +3.28 | -2.86 to +9.88 | 16 | 10 |

### Sensitivity to the base-order confound

The prepared noise bundles also reshuffle passages. These subsets preserve the relative order of the annotated base passages, helping separate order sensitivity from the broader context change. The subsets were selected from input IDs before noise inference.

| Addition | Order preserved | Order changed | Agreement change on preserved subset, pp |
|---|---|---|---|
| noise_random | 99 | 84 | -5.05 |
| noise_hard | 100 | 83 | +4.00 |

## Thinking ablation: only the thinking setting changes

| Dataset | Thinking off, sampled | Historical thinking low | Change off → low, pp | 95% paired cluster interval |
|---|---|---|---|---|
| healthver | 41.30% | 39.13% | -2.17 | -5.69 to +1.84 |
| scifact | 47.67% | 51.67% | +4.00 | -1.37 to +9.40 |

Both use temperature 1, top-p .95, top-k 20, seed 42 and 4,096 output tokens. Input claims, system prompt, model revision and inference package versions are checked. The observed direction differs by dataset: thinking off has higher HealthVer agreement, while low thinking has higher SciFact agreement. Both paired intervals span zero.

## Failure diagnostics and review

The pair-level counts locate the stance decisions that affect later aggregation.

| Pair outcome | Count |
|---|---|
| decisive_to_neutral | 707 |
| reference_match | 923 |
| opposite_decisive_stance | 42 |
| neutral_to_decisive | 22 |

Neutral-to-decisive means an annotated Neutral pair received Supports/Refutes; decisive-to-neutral means annotated support/refutation received Neutral; opposite-decisive means Supports and Refutes were swapped. Among disagreements, decisive-to-neutral dominates, showing a strong tendency to withhold a stance on pairs annotated Supports or Refutes.


Retrieval diagnostics split no annotated evidence, neutral-only, support-only, refute-only, and both annotated stances. This distinguishes finding some annotated evidence from finding both sides of a conflicting profile; see `results/retrieval_diagnostics.csv`. A fixed purposive review packet includes the first three disagreements per evidence condition and two reference matches per main RAG condition. The 27 reviewed output cases cover eight claims and trace decisions through passage scope, stance labels, and aggregation. The [passage packets](results/review_packets.jsonl) provide the displayed evidence for each selected output.

## Runtime and reproducibility

| Stage | Cases | Model-load seconds | Generation seconds | Invalid/truncated outputs |
|---|---|---|---|---|
| rag | 920 | 146.8 | 406.2 | 0 |
| stance | 3922 | 141.1 | 783.4 | 0 |
| noise | 619 | 140.2 | 242.0 | 1 |
| ablation | 530 | 141.2 | 255.5 | 1 |
| nli | 3922 | 2.6 | 5.8 | 0 |

Times describe batched processing, with model loading and generation shown separately. The NLI count records input truncation; the other stages count invalid generated outputs.

The complete NLI run uses revision `b3546ea6b0346eb6f8d5d68b13c7dc6d0376b3d7`. The two runs agree on 3348 of 3349 shared pairs. The original CSV is retained alongside the complete reproduction, which supplies a uniform NLI prediction set for all conditions.

## Evaluation notes and next steps

The main study uses HealthVer's COVID claims and evidence-profile labels; SciFact development claims provide the secondary thinking comparison. Added non-gold passages can include useful evidence, and the original noise bundles vary passage order. The order-preserved subsets and case reviews help interpret those context changes. The thinking comparison uses one sampled seed.

The results motivate improving exact-claim stance interpretation and preserving both sides of conflicting evidence. Follow-up evaluation can repeat the controlled runs across seeds and extend the passage review to assess which added information explains verdict changes.

## Files

- [Experiment protocol](PROTOCOL.md)
- [Detailed class/confusion/checker breakdowns](results/breakdowns.md)
- [All metrics](results/metrics.json)
- [Final verification](results/verification.json)
- [Exports for the team](exports/)
- [Raw outputs, exact prompts and manifests](runs/)
- [Reproduction instructions](README.md)

## Generation failures retained in scoring

2 generated answers failed the output checks. Their raw text is preserved, and they remain in the scoring denominator as errors.

| Stage | ID | Failure | Output tokens |
|---|---|---|---|
| noise | noise_hard:C0184 | generation_length | 512 |
| ablation | scifact:636 | invalid_json | 1949 |

- [Reviewed semantic cases and sample counts](results/failure_review.md)

- [Replacement report sections 1, 4, 8 and 9](REPORT_UPDATES.md)

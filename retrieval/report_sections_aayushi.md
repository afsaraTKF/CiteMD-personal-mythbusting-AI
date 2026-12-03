# Aayushi's sections: retrieval, miss analysis, aggregation (final report draft)

All numbers below come from runs in the repo (branch aayushi, retrieval/). Miss-analysis tags are a single-annotator draft: spot-check before submitting.

---

## Retrieval: BM25 vs dense vs hybrid

The collection is the 734 unique HealthVer evidence passages; each test claim (230) is the query, and its annotated passages are the gold set. We compare BM25 (rank_bm25, default k1/b), dense retrieval with all-MiniLM-L6-v2 (cosine similarity), and a hybrid that fuses both rankings with reciprocal rank fusion (k = 60).

| Method | Hit@1 | Hit@5 | Hit@10 | Recall@10 | MRR@20 |
|---|---|---|---|---|---|
| BM25 | 0.209 | 0.487 | 0.578 | 0.179 | 0.325 |
| BM25 + stemming | – | 0.491 | 0.596 | 0.190 | 0.330 |
| Dense (MiniLM) | 0.283 | **0.600** | **0.704** | **0.264** | 0.421 |
| Hybrid (RRF) | **0.300** | 0.591 | 0.687 | 0.241 | **0.430** |

Hit@10 by claim label:

| Method | Supported | Refuted | Conflicting | Insufficient |
|---|---|---|---|---|
| BM25 | 0.581 | 0.538 | 0.786 | 0.298 |
| Dense | 0.730 | 0.718 | 0.914 | 0.340 |
| Hybrid | 0.743 | 0.615 | 0.857 | 0.404 |

Dense retrieval improves Hit@10 by 12.6 points over BM25 and is the best method at k = 5 and 10. Hybrid is slightly better at the very top (Hit@1, MRR) but does not beat dense alone at k ≥ 5, so adding BM25 back mostly reintroduces its keyword errors further down the list. Insufficient claims stay the hardest for every method. On decisive (Supports/Refutes) passages only, dense reaches Hit@10 0.787 vs 0.634 for BM25. We use dense top-5 as the "better retriever" input for RAG.

Stemming (Porter) was a targeted fix for word-form mismatches found in the miss analysis (e.g. "smokers" vs "smoking"). It fixed 14 BM25 misses but introduced 10 new ones, a net gain of 1.8 points Hit@10. This is a small effect from a single run, so we do not treat it as a meaningful improvement.

## Retrieval failure analysis

We tagged all 97 claims where BM25 had no annotated passage in its top 10, using one primary tag per claim (applied in this order: non-verifiable, relevant-but-unannotated, weak gold link, vocabulary mismatch, lexical drift). We then checked which misses dense and hybrid retrieval fix.

| Failure type | Definition | BM25 misses | Fixed by dense |
|---|---|---|---|
| Relevant but unannotated | a top-3 passage would help verify the claim but is not annotated for it | 47 (48%) | 15 (32%) |
| Lexical drift | top passages share surface words but answer a different question | 22 (23%) | 13 (59%) |
| Vocabulary mismatch | gold evidence uses different terms (hypertension vs high blood pressure, cannabis vs marijuana, acetic acid vs vinegar) | 12 (12%) | 9 (75%) |
| Non-verifiable claim | fragment, advice or headline with no checkable statement | 12 (12%) | 4 (33%) |
| Weak gold link | annotated passages are only loosely related to the claim | 4 (4%) | 2 (50%) |
| **Total** | | **97** | **43 (44%)** |

Three findings:

1. **About half of BM25's misses are annotation gaps, not retrieval failures.** In 47 of 97 cases BM25 did return a relevant passage; it just isn't annotated for that claim. Recall@k therefore underestimates real retrieval quality, and "irrelevant" distractors are not guaranteed to be irrelevant.
2. **Dense retrieval fixes the failures it should.** It fixes 75% of vocabulary-mismatch misses and 59% of lexical-drift misses, exactly the cases where keyword matching breaks. It fixes far fewer of the annotation-gap cases (32%), which is expected: there BM25 was not really wrong.
3. **Insufficient claims are hard partly because of the claims themselves.** 11 of the 12 non-verifiable claims have an Insufficient reference, so low retrieval scores on that class partly reflect claims with nothing to retrieve.

## Evidence combination: are simple aggregation rules enough?

Before running the model, we tested the aggregation rules with the dataset's own passage labels in place of model predictions. This isolates the rule from stance errors.

| Rule (gold passage labels, gold passages) | Accuracy | Conflicting claims correct |
|---|---|---|
| Conflict rule (any support + any refutation → Conflicting) | 1.000* | 1.000* |
| Majority vote | 0.730 | 0.114 |
| Confidence-weighted (margin 0.5) | 0.826 | 0.429 |

*The conflict rule is the same rule that defines the reference label, so it is correct by construction here; its real test is with predicted stances.

Even with perfect passage labels, majority vote gets only 11.4% of conflicting claims right, so simple majority aggregation is not sufficient when evidence disagrees. Retrieval also caps the whole pipeline. With BM25 top-5 passages and perfect stance labels, the best rule reaches only 0.465 accuracy, because many claims retrieve no annotated passage (unannotated passages count as Neutral, so this ceiling is conservative).

### Entailment checker: pretrained NLI as the passage-level stance model

We ran a pretrained NLI model (MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli, no fine-tuning) on every claim–passage pair, with the passage as premise and the claim as hypothesis (entailment → Supports, contradiction → Refutes, neutral → Neutral). It scored 3,349 pairs: the 1,694 unique annotated test pairs plus the BM25 and dense top-5 passages for each claim (one A100, 6.3 s of inference).

**Passage level.** NLI agrees with the HealthVer pair label 48.5% of the time (macro-F1 0.443) on the 1,694 annotated pairs.

| gold \ NLI | Supports | Refutes | Neutral |
|---|---|---|---|
| Supports (670) | 149 | 33 | 488 |
| Refutes (424) | 8 | 126 | 290 |
| Neutral (600) | 20 | 34 | 546 |

The model is precise but very conservative. When it predicts Supports it is right 84% of the time (149/177), but it labels 73% of supporting passages and 68% of refuting passages as Neutral. HealthVer annotators mark a passage as supporting when it is evidence for the claim, while NLI models are trained to call entailment only when the passage states the claim almost directly. That definitional gap, not random noise, explains most of the errors.

**Claim level.**

| Rule | Gold passages, oracle stance | Gold passages, NLI stance | Dense top-5, NLI stance |
|---|---|---|---|
| Conflict rule | 1.000* | 0.430 | 0.361 |
| Majority vote | 0.730 | 0.383 | 0.348 |
| Weighted (m = 0.5) | 0.826 | 0.400 | 0.348 |
| Conflicting claims, conflict rule | 1.000* | 0.229 | 0.086 |
| Conflicting claims, majority vote | 0.114 | 0.057 | 0.000 |

*Correct by construction (same rule as the reference label).

Three takeaways:

1. **Passage-level stance is the main bottleneck.** Swapping perfect labels for NLI predictions costs 57 points with the conflict rule, while the choice of rule changes results by only a few points.
2. **The conflict rule is still the better rule.** Even with noisy stances it gets 4× as many conflicting claims right as majority vote (22.9% vs 5.7% on gold passages), and majority vote gets none right on retrieved passages.
3. **An off-the-shelf NLI checker does not beat the claim-only LLM.** On retrieved (dense top-5) passages the full pipeline reaches 36.1%, compared with 40.0% for the claim-only LLM. This is not a like-for-like comparison (different models and inputs), but it shows that adding an entailment model is not automatically beneficial. Its conservative bias pushes many decisive claims to Insufficient (on gold passages, 33 of 74 Supported and 18 of 39 Refuted claims). Two limitations apply: dense top-5 passages that are relevant but unannotated are judged by NLI, yet the reference only reflects annotated passages; and we did not tune NLI thresholds, which would require a held-out split.

(LLM stance, LLM vs NLI and the NLI gate are reported in Afsara's sections.)

## Does finding the evidence translate into a correct verdict?

For each claim we cross two things: whether retrieval put at least one annotated passage in the top 5, and whether the joint-RAG verdict matched the reference. We compare against the matched no-evidence control (same prompt, no passages).

| Top-5 retrieval | Retrieval hit: n / RAG acc | Retrieval miss: n / RAG acc | Errors with a hit ("had evidence, still wrong") | Errors with a miss |
|---|---|---|---|---|
| BM25 | 112 / 0.339 | 118 / 0.449 | 74 | 65 |
| Dense | 138 / 0.377 | 92 / 0.522 | 86 | 44 |

At first glance RAG is *worse* when retrieval succeeds. That comes from which claims fall in each group, and breaking it down gives three findings:

1. **Most "had the evidence but still wrong" errors are Conflicting claims:** 54 of 86 with dense (46 of 74 with BM25). Conflicting claims make up most retrieval hits, because they have more annotated passages, but the model almost never answers Conflicting (3 of 57 with dense).
2. **Retrieval usually finds only one side of a conflict.** Of the 57 Conflicting claims where dense retrieved annotated evidence, 39 got only supporting or only refuting passages, so answering Supported or Refuted is a reasonable reading of what the model saw. Only 18 got both sides, and even then the model said Conflicting just twice. So conflict errors are mainly a retrieval-coverage problem (missing the other side), and secondarily a reading problem (ignoring the other side when it is there).
3. **For non-conflicting claims, finding annotated evidence barely changes accuracy:** 60.5% with a dense hit vs 60.8% with a miss (BM25: 56.9% vs 54.7%). Adding passages helps and hurts about equally (dense hits: 15 corrections, 15 regressions vs the no-evidence control). This matches the small overall RAG gain (42.2% no-evidence → 43.5% dense) and suggests the model leans mostly on prior knowledge for decisive claims.

Together with the retrieval results: dense retrieval finds annotated evidence for 13 points more claims, but that turns into only ~4 points of verdict agreement over BM25. Better retrieval alone is not enough. Retrieving both sides of a conflict, and getting the model to use them, matter more.

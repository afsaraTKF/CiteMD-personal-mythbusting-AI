# Detailed evidence-verification breakdowns

Scores use the dataset's evidence labels. INVALID records an output-check failure; ABSTAIN records a withheld verdict; Insufficient is an evidence category.

## bm25

n=230; agreement 39.57%; macro-F1 0.3624.

| Reference / prediction | Supported | Refuted | Insufficient | Conflicting | INVALID |
|---|---|---|---|---|---|
| Supported | 38 | 5 | 29 | 2 | 0 |
| Refuted | 7 | 18 | 12 | 2 | 0 |
| Insufficient | 9 | 4 | 33 | 1 | 0 |
| Conflicting | 30 | 10 | 28 | 2 | 0 |

| Class | Reference count | Precision | Recall | F1 |
|---|---|---|---|---|
| Supported | 74 | 45.24% | 51.35% | 0.4810 |
| Refuted | 39 | 48.65% | 46.15% | 0.4737 |
| Insufficient | 47 | 32.35% | 70.21% | 0.4430 |
| Conflicting | 70 | 28.57% | 2.86% | 0.0519 |

Decisive-reference subset: 113 claims; agreement 49.56%. High-confidence outputs (≥.8): 230; reference disagreements among them: 139. Outputs citing unshown IDs: 0.

## clean

n=183; agreement 44.81%; macro-F1 0.3530.

| Reference / prediction | Supported | Refuted | Insufficient | Conflicting | INVALID |
|---|---|---|---|---|---|
| Supported | 50 | 6 | 39 | 1 | 0 |
| Refuted | 1 | 29 | 20 | 0 | 0 |
| Insufficient | 0 | 0 | 0 | 0 | 0 |
| Conflicting | 14 | 5 | 15 | 3 | 0 |

| Class | Reference count | Precision | Recall | F1 |
|---|---|---|---|---|
| Supported | 96 | 76.92% | 52.08% | 0.6211 |
| Refuted | 50 | 72.50% | 58.00% | 0.6444 |
| Insufficient | 0 | 0.00% | 0.00% | 0.0000 |
| Conflicting | 37 | 75.00% | 8.11% | 0.1463 |

Decisive-reference subset: 146 claims; agreement 54.11%. High-confidence outputs (≥.8): 183; reference disagreements among them: 101. Outputs citing unshown IDs: 0.

## conflict_1S1R

n=70; agreement 7.14%; macro-F1 0.0333.

| Reference / prediction | Supported | Refuted | Insufficient | Conflicting | INVALID |
|---|---|---|---|---|---|
| Supported | 0 | 0 | 0 | 0 | 0 |
| Refuted | 0 | 0 | 0 | 0 | 0 |
| Insufficient | 0 | 0 | 0 | 0 | 0 |
| Conflicting | 27 | 13 | 25 | 5 | 0 |

| Class | Reference count | Precision | Recall | F1 |
|---|---|---|---|---|
| Supported | 0 | 0.00% | 0.00% | 0.0000 |
| Refuted | 0 | 0.00% | 0.00% | 0.0000 |
| Insufficient | 0 | 0.00% | 0.00% | 0.0000 |
| Conflicting | 70 | 100.00% | 7.14% | 0.1333 |

Decisive-reference subset: 0 claims; agreement —. High-confidence outputs (≥.8): 70; reference disagreements among them: 65. Outputs citing unshown IDs: 0.

## dense

n=230; agreement 43.48%; macro-F1 0.3958.

| Reference / prediction | Supported | Refuted | Insufficient | Conflicting | INVALID |
|---|---|---|---|---|---|
| Supported | 47 | 5 | 21 | 1 | 0 |
| Refuted | 7 | 22 | 7 | 3 | 0 |
| Insufficient | 13 | 5 | 28 | 1 | 0 |
| Conflicting | 32 | 17 | 18 | 3 | 0 |

| Class | Reference count | Precision | Recall | F1 |
|---|---|---|---|---|
| Supported | 74 | 47.47% | 63.51% | 0.5434 |
| Refuted | 39 | 44.90% | 56.41% | 0.5000 |
| Insufficient | 47 | 37.84% | 59.57% | 0.4628 |
| Conflicting | 70 | 37.50% | 4.29% | 0.0769 |

Decisive-reference subset: 113 claims; agreement 61.06%. High-confidence outputs (≥.8): 229; reference disagreements among them: 129. Outputs citing unshown IDs: 0.

## gold

n=230; agreement 50.87%; macro-F1 0.4945.

| Reference / prediction | Supported | Refuted | Insufficient | Conflicting | INVALID |
|---|---|---|---|---|---|
| Supported | 37 | 5 | 31 | 1 | 0 |
| Refuted | 3 | 25 | 10 | 1 | 0 |
| Insufficient | 4 | 0 | 43 | 0 | 0 |
| Conflicting | 30 | 15 | 13 | 12 | 0 |

| Class | Reference count | Precision | Recall | F1 |
|---|---|---|---|---|
| Supported | 74 | 50.00% | 50.00% | 0.5000 |
| Refuted | 39 | 55.56% | 64.10% | 0.5952 |
| Insufficient | 47 | 44.33% | 91.49% | 0.5972 |
| Conflicting | 70 | 85.71% | 17.14% | 0.2857 |

Decisive-reference subset: 113 claims; agreement 54.87%. High-confidence outputs (≥.8): 230; reference disagreements among them: 113. Outputs citing unshown IDs: 0.

## matched_no_evidence

n=230; agreement 42.17%; macro-F1 0.3462.

| Reference / prediction | Supported | Refuted | Insufficient | Conflicting | INVALID |
|---|---|---|---|---|---|
| Supported | 62 | 3 | 9 | 0 | 0 |
| Refuted | 9 | 19 | 11 | 0 | 0 |
| Insufficient | 26 | 5 | 16 | 0 | 0 |
| Conflicting | 36 | 14 | 20 | 0 | 0 |

| Class | Reference count | Precision | Recall | F1 |
|---|---|---|---|---|
| Supported | 74 | 46.62% | 83.78% | 0.5990 |
| Refuted | 39 | 46.34% | 48.72% | 0.4750 |
| Insufficient | 47 | 28.57% | 34.04% | 0.3107 |
| Conflicting | 70 | 0.00% | 0.00% | 0.0000 |

Decisive-reference subset: 113 claims; agreement 71.68%. High-confidence outputs (≥.8): 229; reference disagreements among them: 132. Outputs citing unshown IDs: 0.

## noise_hard

n=183; agreement 48.09%; macro-F1 0.3572.

| Reference / prediction | Supported | Refuted | Insufficient | Conflicting | INVALID |
|---|---|---|---|---|---|
| Supported | 56 | 6 | 31 | 3 | 0 |
| Refuted | 5 | 29 | 13 | 2 | 1 |
| Insufficient | 0 | 0 | 0 | 0 | 0 |
| Conflicting | 17 | 4 | 13 | 3 | 0 |

| Class | Reference count | Precision | Recall | F1 |
|---|---|---|---|---|
| Supported | 96 | 71.79% | 58.33% | 0.6437 |
| Refuted | 50 | 74.36% | 58.00% | 0.6517 |
| Insufficient | 0 | 0.00% | 0.00% | 0.0000 |
| Conflicting | 37 | 37.50% | 8.11% | 0.1333 |

Decisive-reference subset: 146 claims; agreement 58.22%. High-confidence outputs (≥.8): 182; reference disagreements among them: 94. Outputs citing unshown IDs: 0.

## noise_random

n=183; agreement 42.08%; macro-F1 0.3634.

| Reference / prediction | Supported | Refuted | Insufficient | Conflicting | INVALID |
|---|---|---|---|---|---|
| Supported | 42 | 8 | 46 | 0 | 0 |
| Refuted | 1 | 30 | 19 | 0 | 0 |
| Insufficient | 0 | 0 | 0 | 0 | 0 |
| Conflicting | 12 | 3 | 17 | 5 | 0 |

| Class | Reference count | Precision | Recall | F1 |
|---|---|---|---|---|
| Supported | 96 | 76.36% | 43.75% | 0.5563 |
| Refuted | 50 | 73.17% | 60.00% | 0.6593 |
| Insufficient | 0 | 0.00% | 0.00% | 0.0000 |
| Conflicting | 37 | 100.00% | 13.51% | 0.2381 |

Decisive-reference subset: 146 claims; agreement 49.32%. High-confidence outputs (≥.8): 183; reference disagreements among them: 106. Outputs citing unshown IDs: 0.

## All aggregation rules

| Source / condition / rule | n | Agreement | Macro-F1 | Invalid |
|---|---|---|---|---|
| llm/bm25/conflict | 230 | 32.17% | 0.2895 | 0 |
| llm/bm25/majority | 230 | 32.61% | 0.2831 | 0 |
| llm/bm25/weighted_0.5 | 230 | 32.17% | 0.2879 | 0 |
| llm/bm25/weighted_0.8 | 230 | 32.61% | 0.2831 | 0 |
| llm/clean/conflict | 183 | 33.33% | 0.2998 | 0 |
| llm/clean/majority | 183 | 33.33% | 0.2998 | 0 |
| llm/clean/weighted_0.5 | 183 | 33.33% | 0.2998 | 0 |
| llm/clean/weighted_0.8 | 183 | 33.33% | 0.2998 | 0 |
| llm/conflict_1S1R/conflict | 70 | 5.71% | 0.0270 | 0 |
| llm/conflict_1S1R/majority | 70 | 5.71% | 0.0270 | 0 |
| llm/conflict_1S1R/weighted_0.5 | 70 | 5.71% | 0.0270 | 0 |
| llm/conflict_1S1R/weighted_0.8 | 70 | 5.71% | 0.0270 | 0 |
| llm/dense/conflict | 230 | 41.74% | 0.4032 | 0 |
| llm/dense/majority | 230 | 40.43% | 0.3788 | 0 |
| llm/dense/weighted_0.5 | 230 | 40.87% | 0.3892 | 0 |
| llm/dense/weighted_0.8 | 230 | 40.43% | 0.3788 | 0 |
| llm/gold/conflict | 230 | 50.43% | 0.5006 | 0 |
| llm/gold/majority | 230 | 43.91% | 0.4030 | 0 |
| llm/gold/weighted_0.5 | 230 | 46.96% | 0.4542 | 0 |
| llm/gold/weighted_0.8 | 230 | 43.91% | 0.4030 | 0 |
| llm/noise_hard/conflict | 183 | 34.97% | 0.2759 | 0 |
| llm/noise_hard/majority | 183 | 36.61% | 0.2592 | 0 |
| llm/noise_hard/weighted_0.5 | 183 | 34.43% | 0.2651 | 0 |
| llm/noise_hard/weighted_0.8 | 183 | 36.61% | 0.2592 | 0 |
| llm/noise_random/conflict | 183 | 33.33% | 0.2964 | 0 |
| llm/noise_random/majority | 183 | 33.33% | 0.2964 | 0 |
| llm/noise_random/weighted_0.5 | 183 | 33.33% | 0.2964 | 0 |
| llm/noise_random/weighted_0.8 | 183 | 33.33% | 0.2964 | 0 |
| nli_pinned/bm25/conflict | 230 | 35.22% | 0.3338 | 0 |
| nli_pinned/bm25/majority | 230 | 34.78% | 0.3245 | 0 |
| nli_pinned/bm25/weighted_0.5 | 230 | 34.78% | 0.3245 | 0 |
| nli_pinned/bm25/weighted_0.8 | 230 | 34.78% | 0.3245 | 0 |
| nli_pinned/clean/conflict | 183 | 31.15% | 0.2713 | 0 |
| nli_pinned/clean/majority | 183 | 31.15% | 0.2713 | 0 |
| nli_pinned/clean/weighted_0.5 | 183 | 31.15% | 0.2713 | 0 |
| nli_pinned/clean/weighted_0.8 | 183 | 31.15% | 0.2713 | 0 |
| nli_pinned/conflict_1S1R/conflict | 70 | 5.71% | 0.0270 | 0 |
| nli_pinned/conflict_1S1R/majority | 70 | 5.71% | 0.0270 | 0 |
| nli_pinned/conflict_1S1R/weighted_0.5 | 70 | 5.71% | 0.0270 | 0 |
| nli_pinned/conflict_1S1R/weighted_0.8 | 70 | 4.29% | 0.0205 | 0 |
| nli_pinned/dense/conflict | 230 | 36.09% | 0.3408 | 0 |
| nli_pinned/dense/majority | 230 | 34.78% | 0.3054 | 0 |
| nli_pinned/dense/weighted_0.5 | 230 | 34.78% | 0.3127 | 0 |
| nli_pinned/dense/weighted_0.8 | 230 | 34.78% | 0.3054 | 0 |
| nli_pinned/gold/conflict | 230 | 43.04% | 0.4216 | 0 |
| nli_pinned/gold/majority | 230 | 38.26% | 0.3508 | 0 |
| nli_pinned/gold/weighted_0.5 | 230 | 40.00% | 0.3799 | 0 |
| nli_pinned/gold/weighted_0.8 | 230 | 37.83% | 0.3428 | 0 |
| nli_pinned/noise_hard/conflict | 183 | 36.61% | 0.2975 | 0 |
| nli_pinned/noise_hard/majority | 183 | 37.70% | 0.2870 | 0 |
| nli_pinned/noise_hard/weighted_0.5 | 183 | 37.70% | 0.2870 | 0 |
| nli_pinned/noise_hard/weighted_0.8 | 183 | 37.70% | 0.2870 | 0 |
| nli_pinned/noise_random/conflict | 183 | 31.69% | 0.2730 | 0 |
| nli_pinned/noise_random/majority | 183 | 32.24% | 0.2764 | 0 |
| nli_pinned/noise_random/weighted_0.5 | 183 | 32.24% | 0.2773 | 0 |
| nli_pinned/noise_random/weighted_0.8 | 183 | 32.24% | 0.2764 | 0 |
| nli_upstream_unpinned/bm25/conflict | 230 | 35.22% | 0.3338 | 0 |
| nli_upstream_unpinned/bm25/majority | 230 | 34.78% | 0.3245 | 0 |
| nli_upstream_unpinned/bm25/weighted_0.5 | 230 | 34.78% | 0.3245 | 0 |
| nli_upstream_unpinned/bm25/weighted_0.8 | 230 | 34.78% | 0.3245 | 0 |
| nli_upstream_unpinned/clean/conflict | 183 | 31.15% | 0.2713 | 0 |
| nli_upstream_unpinned/clean/majority | 183 | 31.15% | 0.2713 | 0 |
| nli_upstream_unpinned/clean/weighted_0.5 | 183 | 31.15% | 0.2713 | 0 |
| nli_upstream_unpinned/clean/weighted_0.8 | 183 | 31.15% | 0.2713 | 0 |
| nli_upstream_unpinned/conflict_1S1R/conflict | 70 | 5.71% | 0.0270 | 0 |
| nli_upstream_unpinned/conflict_1S1R/majority | 70 | 5.71% | 0.0270 | 0 |
| nli_upstream_unpinned/conflict_1S1R/weighted_0.5 | 70 | 5.71% | 0.0270 | 0 |
| nli_upstream_unpinned/conflict_1S1R/weighted_0.8 | 70 | 4.29% | 0.0205 | 0 |
| nli_upstream_unpinned/dense/conflict | 230 | 36.09% | 0.3408 | 0 |
| nli_upstream_unpinned/dense/majority | 230 | 34.78% | 0.3054 | 0 |
| nli_upstream_unpinned/dense/weighted_0.5 | 230 | 34.78% | 0.3127 | 0 |
| nli_upstream_unpinned/dense/weighted_0.8 | 230 | 34.78% | 0.3054 | 0 |
| nli_upstream_unpinned/gold/conflict | 230 | 43.04% | 0.4216 | 0 |
| nli_upstream_unpinned/gold/majority | 230 | 38.26% | 0.3508 | 0 |
| nli_upstream_unpinned/gold/weighted_0.5 | 230 | 40.00% | 0.3799 | 0 |
| nli_upstream_unpinned/gold/weighted_0.8 | 230 | 37.83% | 0.3428 | 0 |
| oracle/gold/conflict | 230 | 100.00% | 1.0000 | 0 |
| oracle/gold/majority | 230 | 73.04% | 0.6950 | 0 |
| oracle/gold/weighted_0.5 | 230 | 82.61% | 0.8269 | 0 |
| oracle/gold/weighted_0.8 | 230 | 73.04% | 0.6950 | 0 |

## All disagreement gates

| Source / condition / rule | Retained | Selective agreement | Confidence-only, same count | Decisive coverage | Decisive error | Confidence-only decisive error |
|---|---|---|---|---|---|---|
| joint_rag/bm25/conflict | 144 | 38.19% | 44.44% | 27.39% | 50.79% | 52.38% |
| llm_aggregate/bm25/conflict | 157 | 35.03% | 29.94% | 26.52% | 59.02% | 67.21% |
| joint_rag/bm25/majority | 145 | 37.93% | 44.83% | 28.26% | 52.31% | 52.31% |
| llm_aggregate/bm25/majority | 159 | 34.59% | 28.30% | 28.70% | 59.09% | 68.18% |
| joint_rag/bm25/weighted_0.5 | 145 | 37.93% | 44.83% | 28.26% | 52.31% | 52.31% |
| llm_aggregate/bm25/weighted_0.5 | 156 | 34.62% | 28.85% | 27.39% | 58.73% | 68.25% |
| joint_rag/bm25/weighted_0.8 | 145 | 37.93% | 44.83% | 28.26% | 52.31% | 52.31% |
| llm_aggregate/bm25/weighted_0.8 | 159 | 34.59% | 28.30% | 28.70% | 59.09% | 68.18% |
| joint_rag/clean/conflict | 120 | 37.50% | 55.00% | 32.24% | 25.42% | 18.64% |
| llm_aggregate/clean/conflict | 126 | 32.54% | 33.33% | 28.42% | 23.08% | 25.00% |
| joint_rag/clean/majority | 120 | 37.50% | 55.00% | 32.24% | 25.42% | 18.64% |
| llm_aggregate/clean/majority | 126 | 32.54% | 33.33% | 28.42% | 23.08% | 25.00% |
| joint_rag/clean/weighted_0.5 | 120 | 37.50% | 55.00% | 32.24% | 25.42% | 18.64% |
| llm_aggregate/clean/weighted_0.5 | 126 | 32.54% | 33.33% | 28.42% | 23.08% | 25.00% |
| joint_rag/clean/weighted_0.8 | 120 | 37.50% | 55.00% | 32.24% | 25.42% | 18.64% |
| llm_aggregate/clean/weighted_0.8 | 126 | 32.54% | 33.33% | 28.42% | 23.08% | 25.00% |
| joint_rag/conflict_1S1R/conflict | 38 | 2.63% | 5.26% | 25.71% | 100.00% | 100.00% |
| llm_aggregate/conflict_1S1R/conflict | 42 | 4.76% | 7.14% | 22.86% | 100.00% | 100.00% |
| joint_rag/conflict_1S1R/majority | 38 | 2.63% | 5.26% | 25.71% | 100.00% | 100.00% |
| llm_aggregate/conflict_1S1R/majority | 42 | 4.76% | 7.14% | 22.86% | 100.00% | 100.00% |
| joint_rag/conflict_1S1R/weighted_0.5 | 38 | 2.63% | 5.26% | 25.71% | 100.00% | 100.00% |
| llm_aggregate/conflict_1S1R/weighted_0.5 | 42 | 4.76% | 7.14% | 22.86% | 100.00% | 100.00% |
| joint_rag/conflict_1S1R/weighted_0.8 | 37 | 0.00% | 5.41% | 25.71% | 100.00% | 100.00% |
| llm_aggregate/conflict_1S1R/weighted_0.8 | 41 | 2.44% | 7.32% | 22.86% | 100.00% | 100.00% |
| joint_rag/dense/conflict | 136 | 45.59% | 50.00% | 35.22% | 50.62% | 46.91% |
| llm_aggregate/dense/conflict | 138 | 45.65% | 42.03% | 32.17% | 54.05% | 59.46% |
| joint_rag/dense/majority | 140 | 44.29% | 50.71% | 37.83% | 52.87% | 48.28% |
| llm_aggregate/dense/majority | 139 | 43.88% | 39.57% | 35.65% | 56.10% | 60.98% |
| joint_rag/dense/weighted_0.5 | 139 | 44.60% | 50.36% | 37.39% | 52.33% | 47.67% |
| llm_aggregate/dense/weighted_0.5 | 140 | 44.29% | 40.71% | 34.78% | 55.00% | 60.00% |
| joint_rag/dense/weighted_0.8 | 140 | 44.29% | 50.71% | 37.83% | 52.87% | 48.28% |
| llm_aggregate/dense/weighted_0.8 | 139 | 43.88% | 39.57% | 35.65% | 56.10% | 60.98% |
| joint_rag/gold/conflict | 154 | 53.25% | 62.34% | 30.43% | 45.71% | 41.43% |
| llm_aggregate/gold/conflict | 147 | 53.74% | 52.38% | 26.09% | 45.00% | 51.67% |
| joint_rag/gold/majority | 151 | 50.33% | 63.58% | 32.17% | 47.30% | 40.54% |
| llm_aggregate/gold/majority | 153 | 47.06% | 45.10% | 32.61% | 53.33% | 57.33% |
| joint_rag/gold/weighted_0.5 | 153 | 51.63% | 62.75% | 31.30% | 47.22% | 41.67% |
| llm_aggregate/gold/weighted_0.5 | 147 | 49.66% | 49.66% | 28.70% | 50.00% | 54.55% |
| joint_rag/gold/weighted_0.8 | 151 | 50.33% | 63.58% | 32.17% | 47.30% | 40.54% |
| llm_aggregate/gold/weighted_0.8 | 153 | 47.06% | 45.10% | 32.61% | 53.33% | 57.33% |
| joint_rag/noise_hard/conflict | 118 | 44.92% | 60.17% | 39.34% | 26.39% | 25.00% |
| llm_aggregate/noise_hard/conflict | 116 | 37.93% | 36.21% | 35.52% | 33.85% | 35.38% |
| joint_rag/noise_hard/majority | 120 | 45.83% | 60.83% | 40.98% | 26.67% | 24.00% |
| llm_aggregate/noise_hard/majority | 123 | 39.84% | 35.77% | 40.44% | 33.78% | 39.19% |
| joint_rag/noise_hard/weighted_0.5 | 120 | 45.83% | 60.83% | 40.98% | 26.67% | 24.00% |
| llm_aggregate/noise_hard/weighted_0.5 | 117 | 38.46% | 35.90% | 37.16% | 33.82% | 36.76% |
| joint_rag/noise_hard/weighted_0.8 | 120 | 45.83% | 60.83% | 40.98% | 26.67% | 24.00% |
| llm_aggregate/noise_hard/weighted_0.8 | 123 | 39.84% | 35.77% | 40.44% | 33.78% | 39.19% |
| joint_rag/noise_random/conflict | 123 | 37.40% | 47.15% | 32.24% | 23.73% | 18.64% |
| llm_aggregate/noise_random/conflict | 121 | 33.88% | 31.40% | 28.42% | 23.08% | 30.77% |
| joint_rag/noise_random/majority | 125 | 37.60% | 46.40% | 33.33% | 24.59% | 18.03% |
| llm_aggregate/noise_random/majority | 123 | 34.15% | 30.89% | 29.51% | 24.07% | 31.48% |
| joint_rag/noise_random/weighted_0.5 | 124 | 37.90% | 46.77% | 32.79% | 23.33% | 18.33% |
| llm_aggregate/noise_random/weighted_0.5 | 122 | 34.43% | 31.15% | 28.96% | 22.64% | 30.19% |
| joint_rag/noise_random/weighted_0.8 | 125 | 37.60% | 46.40% | 33.33% | 24.59% | 18.03% |
| llm_aggregate/noise_random/weighted_0.8 | 123 | 34.15% | 30.89% | 29.51% | 24.07% | 31.48% |

## Checker versus confidence-only: conditional paired intervals

Point coverage is matched. Intervals resample whole topics with the two original fixed retention masks; Each bootstrap replicate measures the difference in retained agreement under those fixed policies.

| Gate | Selective-agreement difference, pp | 95% topic interval, pp |
|---|---|---|
| joint_rag/bm25/conflict | -6.25 | -13.32 to +1.55 |
| llm_aggregate/bm25/conflict | +5.10 | +0.00 to +10.93 |
| joint_rag/bm25/majority | -6.90 | -13.77 to +0.39 |
| llm_aggregate/bm25/majority | +6.29 | +0.85 to +12.37 |
| joint_rag/bm25/weighted_0.5 | -6.90 | -13.77 to +0.39 |
| llm_aggregate/bm25/weighted_0.5 | +5.77 | +0.42 to +11.71 |
| joint_rag/bm25/weighted_0.8 | -6.90 | -13.77 to +0.39 |
| llm_aggregate/bm25/weighted_0.8 | +6.29 | +0.85 to +12.37 |
| joint_rag/clean/conflict | -17.50 | -24.81 to -9.81 |
| llm_aggregate/clean/conflict | -0.79 | -6.81 to +5.02 |
| joint_rag/clean/majority | -17.50 | -24.81 to -9.81 |
| llm_aggregate/clean/majority | -0.79 | -6.81 to +5.02 |
| joint_rag/clean/weighted_0.5 | -17.50 | -24.81 to -9.81 |
| llm_aggregate/clean/weighted_0.5 | -0.79 | -6.81 to +5.02 |
| joint_rag/clean/weighted_0.8 | -17.50 | -24.81 to -9.81 |
| llm_aggregate/clean/weighted_0.8 | -0.79 | -6.81 to +5.02 |
| joint_rag/conflict_1S1R/conflict | -2.63 | -7.49 to +0.00 |
| llm_aggregate/conflict_1S1R/conflict | -2.38 | -7.47 to +0.48 |
| joint_rag/conflict_1S1R/majority | -2.63 | -7.49 to +0.00 |
| llm_aggregate/conflict_1S1R/majority | -2.38 | -7.47 to +0.48 |
| joint_rag/conflict_1S1R/weighted_0.5 | -2.63 | -7.49 to +0.00 |
| llm_aggregate/conflict_1S1R/weighted_0.5 | -2.38 | -7.47 to +0.48 |
| joint_rag/conflict_1S1R/weighted_0.8 | -5.41 | -17.14 to +0.00 |
| llm_aggregate/conflict_1S1R/weighted_0.8 | -4.88 | -15.23 to +0.42 |
| joint_rag/dense/conflict | -4.41 | -14.23 to +4.88 |
| llm_aggregate/dense/conflict | +3.62 | -2.51 to +9.30 |
| joint_rag/dense/majority | -6.43 | -15.18 to +2.70 |
| llm_aggregate/dense/majority | +4.32 | -2.08 to +9.86 |
| joint_rag/dense/weighted_0.5 | -5.76 | -14.36 to +3.22 |
| llm_aggregate/dense/weighted_0.5 | +3.57 | -3.56 to +9.75 |
| joint_rag/dense/weighted_0.8 | -6.43 | -15.18 to +2.70 |
| llm_aggregate/dense/weighted_0.8 | +4.32 | -2.08 to +9.86 |
| joint_rag/gold/conflict | -9.09 | -16.24 to -2.14 |
| llm_aggregate/gold/conflict | +1.36 | -4.34 to +6.86 |
| joint_rag/gold/majority | -13.25 | -20.41 to -6.08 |
| llm_aggregate/gold/majority | +1.96 | -4.35 to +8.14 |
| joint_rag/gold/weighted_0.5 | -11.11 | -18.38 to -3.85 |
| llm_aggregate/gold/weighted_0.5 | +0.00 | -5.56 to +5.65 |
| joint_rag/gold/weighted_0.8 | -13.25 | -20.41 to -6.08 |
| llm_aggregate/gold/weighted_0.8 | +1.96 | -4.35 to +8.14 |
| joint_rag/noise_hard/conflict | -15.25 | -21.60 to -7.29 |
| llm_aggregate/noise_hard/conflict | +1.72 | -4.77 to +8.20 |
| joint_rag/noise_hard/majority | -15.00 | -21.82 to -7.07 |
| llm_aggregate/noise_hard/majority | +4.07 | -2.60 to +11.54 |
| joint_rag/noise_hard/weighted_0.5 | -15.00 | -21.82 to -7.07 |
| llm_aggregate/noise_hard/weighted_0.5 | +2.56 | -3.90 to +8.98 |
| joint_rag/noise_hard/weighted_0.8 | -15.00 | -21.82 to -7.07 |
| llm_aggregate/noise_hard/weighted_0.8 | +4.07 | -2.60 to +11.54 |
| joint_rag/noise_random/conflict | -9.76 | -16.55 to -3.41 |
| llm_aggregate/noise_random/conflict | +2.48 | -5.46 to +10.82 |
| joint_rag/noise_random/majority | -8.80 | -15.81 to -2.19 |
| llm_aggregate/noise_random/majority | +3.25 | -4.56 to +11.53 |
| joint_rag/noise_random/weighted_0.5 | -8.87 | -15.92 to -2.48 |
| llm_aggregate/noise_random/weighted_0.5 | +3.28 | -4.40 to +11.30 |
| joint_rag/noise_random/weighted_0.8 | -8.80 | -15.81 to -2.19 |
| llm_aggregate/noise_random/weighted_0.8 | +3.25 | -4.56 to +11.53 |

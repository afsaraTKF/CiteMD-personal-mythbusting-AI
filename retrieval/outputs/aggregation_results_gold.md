# Aggregation results (all annotated gold passages)

## Stance source: nli

Pairs needed: 1694; missing from stance file: 0 (missing -> Neutral)

Pair-level stance on 1694 annotated pairs: accuracy 0.485, macro-F1 0.443

| rule | accuracy | macro-F1 (4 cls) | acc on Supported/Refuted refs | acc on Conflicting refs | acc on Insufficient refs |
|---|---|---|---|---|---|
| rule_conflict | 0.430 | 0.422 | 0.398 | 0.229 | 0.809 |
| rule_majority | 0.383 | 0.351 | 0.407 | 0.057 | 0.809 |
| weighted_m0.5 | 0.400 | 0.380 | 0.398 | 0.129 | 0.809 |
| weighted_m0.8 | 0.378 | 0.343 | 0.407 | 0.043 | 0.809 |

Confusion matrix (rule_majority, nli):

| ref \ pred | Supported | Refuted | Conflicting | Insufficient |
|---|---|---|---|---|
| Supported | 27 | 11 | 3 | 33 |
| Refuted | 1 | 19 | 1 | 18 |
| Conflicting | 27 | 21 | 4 | 18 |
| Insufficient | 5 | 4 | 0 | 38 |


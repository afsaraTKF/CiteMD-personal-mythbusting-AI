# Aggregation results (top-5 from dense_top20.jsonl)

## Stance source: nli

Pairs needed: 1150; missing from stance file: 0 (missing -> Neutral)

Pair-level stance on 273 annotated pairs: accuracy 0.429, macro-F1 0.435

| rule | accuracy | macro-F1 (4 cls) | acc on Supported/Refuted refs | acc on Conflicting refs | acc on Insufficient refs |
|---|---|---|---|---|---|
| rule_conflict | 0.361 | 0.341 | 0.416 | 0.086 | 0.638 |
| rule_majority | 0.348 | 0.305 | 0.442 | 0.000 | 0.638 |
| weighted_m0.5 | 0.348 | 0.313 | 0.434 | 0.014 | 0.638 |
| weighted_m0.8 | 0.348 | 0.305 | 0.442 | 0.000 | 0.638 |

Confusion matrix (rule_majority, nli):

| ref \ pred | Supported | Refuted | Conflicting | Insufficient |
|---|---|---|---|---|
| Supported | 31 | 14 | 0 | 29 |
| Refuted | 6 | 19 | 0 | 14 |
| Conflicting | 22 | 22 | 0 | 26 |
| Insufficient | 11 | 6 | 0 | 30 |


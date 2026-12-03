# Retrieval x verdict (dense_top20.jsonl, top-5)

Claims scored: 230 (missing from RAG predictions: 0)

Retrieval hit = at least one annotated passage in the top k.

| | RAG correct | RAG wrong | RAG accuracy |
|---|---|---|---|
| retrieval hit (138) | 52 | 86 | 0.377 |
| retrieval miss (92) | 48 | 44 | 0.522 |

Error attribution: retrieval failure (miss and wrong) = 44, reading failure (hit and wrong) = 86

## Effect of adding passages vs claim-only, by retrieval outcome

| group | n | claim-only acc | RAG acc | helped (wrong to right) | hurt (right to wrong) |
|---|---|---|---|---|---|
| retrieval hit | 138 | 0.377 | 0.377 | 15 | 15 |
| retrieval miss | 92 | 0.489 | 0.522 | 12 | 9 |

## RAG accuracy by claim label and retrieval outcome

| claim label | hit: n / acc | miss: n / acc |
|---|---|---|
| Supported | 44 / 0.591 | 30 / 0.700 |
| Refuted | 25 / 0.560 | 14 / 0.571 |
| Conflicting | 57 / 0.053 | 13 / 0.000 |
| Insufficient | 12 / 0.750 | 35 / 0.543 |

Reading-failure cases (had evidence, still wrong) written to wrong_reading_cases.csv for manual review.

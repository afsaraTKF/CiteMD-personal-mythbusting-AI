# Retrieval x verdict (bm25_top20.jsonl, top-5)

Claims scored: 230 (missing from RAG predictions: 0)

Retrieval hit = at least one annotated passage in the top k.

| | RAG correct | RAG wrong | RAG accuracy |
|---|---|---|---|
| retrieval hit (112) | 38 | 74 | 0.339 |
| retrieval miss (118) | 53 | 65 | 0.449 |

Error attribution: retrieval failure (miss and wrong) = 65, reading failure (hit and wrong) = 74

## Effect of adding passages vs claim-only, by retrieval outcome

| group | n | claim-only acc | RAG acc | helped (wrong to right) | hurt (right to wrong) |
|---|---|---|---|---|---|
| retrieval hit | 112 | 0.384 | 0.339 | 9 | 14 |
| retrieval miss | 118 | 0.458 | 0.449 | 17 | 18 |

## RAG accuracy by claim label and retrieval outcome

| claim label | hit: n / acc | miss: n / acc |
|---|---|---|
| Supported | 38 / 0.526 | 36 / 0.500 |
| Refuted | 15 / 0.533 | 24 / 0.417 |
| Conflicting | 47 / 0.021 | 23 / 0.043 |
| Insufficient | 12 / 0.750 | 35 / 0.686 |

Reading-failure cases (had evidence, still wrong) written to wrong_reading_cases.csv for manual review.

# BM25 misses fixed by dense / hybrid retrieval

Source: the 97 claims in retrieval_misses_tagged.csv (no annotated passage in BM25 top 10).
A miss counts as fixed when at least one annotated (gold) passage from test_claims.jsonl appears in the method's top 10
(dense_top20.jsonl / hybrid_top20.jsonl; dense = sentence-transformers/all-MiniLM-L6-v2, hybrid = BM25 + dense RRF, k=60).
Failure types are the draft tags in retrieval_misses_tagged.csv.

| failure type | BM25 misses | fixed by dense | fixed by hybrid | fixed by both | fixed by either | still missed by both |
|---|---|---|---|---|---|---|
| relevant_but_unannotated | 47 | 15 (32%) | 10 (21%) | 8 (17%) | 17 (36%) | 30 (64%) |
| lexical_drift | 22 | 13 (59%) | 9 (41%) | 9 (41%) | 13 (59%) | 9 (41%) |
| non_verifiable_claim | 12 | 4 (33%) | 4 (33%) | 4 (33%) | 4 (33%) | 8 (67%) |
| vocabulary_mismatch | 12 | 9 (75%) | 7 (58%) | 7 (58%) | 9 (75%) | 3 (25%) |
| weak_gold_link | 4 | 2 (50%) | 0 (0%) | 0 (0%) | 2 (50%) | 2 (50%) |
| total | 97 | 43 (44%) | 30 (31%) | 28 (29%) | 45 (46%) | 52 (54%) |

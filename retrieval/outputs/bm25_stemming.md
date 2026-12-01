# BM25 vs BM25 + Porter stemming

| method | Hit@5 | Hit@10 | R@10 | MRR@20 | Hit@10 Supported | Hit@10 Refuted | Hit@10 Conflicting | Hit@10 Insufficient |
|---|---|---|---|---|---|---|---|---|
| BM25 | 0.487 | 0.578 | 0.179 | 0.324 | 0.581 | 0.538 | 0.786 | 0.298 |
| BM25 + stemming | 0.491 | 0.596 | 0.190 | 0.330 | 0.608 | 0.513 | 0.786 | 0.362 |

Top-10 misses fixed by stemming: 14; new misses introduced: 10
Fixed: C0001, C0013, C0040, C0078, C0083, C0107, C0112, C0123, C0128, C0142, C0149, C0159, C0178, C0191
Broken: C0086, C0109, C0116, C0143, C0146, C0174, C0198, C0201, C0216, C0217

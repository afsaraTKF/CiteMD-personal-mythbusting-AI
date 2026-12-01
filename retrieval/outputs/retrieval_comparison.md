# Retrieval comparison (dense model: sentence-transformers/all-MiniLM-L6-v2, RRF k=60)

### Gold = all annotated passages

| method | n | R@5 | R@10 | R@20 | Hit@1 | Hit@5 | Hit@10 | MRR@20 |
|---|---|---|---|---|---|---|---|---|
| BM25 | 230 | 0.116 | 0.179 | 0.262 | 0.209 | 0.487 | 0.578 | 0.325 |
| Dense | 230 | 0.168 | 0.264 | 0.376 | 0.283 | 0.600 | 0.704 | 0.421 |
| Hybrid (RRF) | 230 | 0.155 | 0.241 | 0.361 | 0.300 | 0.591 | 0.687 | 0.430 |

### Gold = decisive passages (Supports/Refutes)

| method | n | R@5 | R@10 | R@20 | Hit@1 | Hit@5 | Hit@10 | MRR@20 |
|---|---|---|---|---|---|---|---|---|
| BM25 | 183 | 0.170 | 0.241 | 0.335 | 0.235 | 0.525 | 0.634 | 0.360 |
| Dense | 183 | 0.231 | 0.359 | 0.494 | 0.295 | 0.667 | 0.787 | 0.451 |
| Hybrid (RRF) | 183 | 0.223 | 0.323 | 0.455 | 0.333 | 0.667 | 0.749 | 0.477 |

### Hit@10 by claim label (all gold)

| method | Supported | Refuted | Conflicting | Insufficient |
|---|---|---|---|---|
| BM25 | 0.581 | 0.538 | 0.786 | 0.298 |
| Dense | 0.730 | 0.718 | 0.914 | 0.340 |
| Hybrid (RRF) | 0.743 | 0.615 | 0.857 | 0.404 |

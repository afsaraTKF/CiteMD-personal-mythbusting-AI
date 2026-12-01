# HealthVer data + retrieval (Aayushi's part)

Data: https://github.com/sarrouti/HealthVer (data/ folder)

```
pip install pandas rank_bm25 sentence-transformers
python prep_and_bm25.py   --data_dir HealthVer/data --out_dir outputs   # data prep + BM25
python build_test_sets.py --out_dir outputs                              # noise / conflict test sets
python make_miss_list.py  outputs                                        # BM25 misses for tagging
python dense_hybrid.py    --out_dir outputs                              # dense + RRF (needs model download; run on HPC/laptop)
```

## Files in outputs/

| file | for | what |
|---|---|---|
| corpus.jsonl | everyone | 734 unique evidence passages (pid, text) |
| test_claims.jsonl | everyone | 230 test claims, gold passages + pair labels, claim_label |
| test_pairs_sample.csv | Afsara | 300 unique claim–passage pairs, 100 per label, with label column (fixed Nov 20: earlier version had no label column and 2 duplicate pairs) |
| test_pairs.csv | Afsara | all 1,823 test pairs |
| bm25_top20.jsonl | Afsara | top-20 BM25 passages per claim (standard RAG input; use top 5) |
| evidence_test_sets.jsonl | Afsara | clean / noise_random / noise_hard / noise_only / conflict conditions, each with expected_label |
| retrieval_results.md, stats.json | Riddhi / report | BM25 metrics and dataset stats |
| retrieval_misses.csv | Aayushi | 97 claims with no gold in BM25 top 10, to tag failure types |

Claim-level label rule: Supports and no Refutes = Supported; Refutes and no Supports = Refuted; both = Conflicting; only Neutral = Insufficient.

Passage text is in corpus.jsonl; look it up by pid.

## Experiment 3: aggregation (added Nov 24)

```
python aggregate.py --out_dir outputs --stance llm=PATH/llm_stance.csv --stance nli=PATH/nli_stance.csv
python aggregate.py --out_dir outputs --stance oracle=outputs/test_pairs.csv --oracle     # gold-stance upper bound
```
Stance files Afsara's runs should produce: CSV with columns `cid,pid,stance,confidence`
(stance = Supports / Refutes / Neutral; confidence in [0,1]). One row per unique claim–passage pair (1,694),
plus any retrieved top-5 pairs that are not annotated if running on retrieved passages.

## Added Dec 1

| file | what |
|---|---|
| outputs/retrieval_misses_tagged.csv | 97 BM25 misses with a draft failure type (verify before reporting) |
| outputs/retrieval_miss_analysis.md | failure-type counts and definitions |
| bm25_stem.py, outputs/bm25_stemming.md, outputs/bm25stem_top20.jsonl | BM25 vs BM25 + Porter stemming |
| rag_vs_retrieval.py | retrieval x verdict 2x2 + RAG vs claim-only by retrieval outcome (needs RAG predictions) |

```
pip install nltk
python bm25_stem.py --out_dir outputs
python rag_vs_retrieval.py --out_dir outputs --rag RAG_PREDS.csv --baseline CLAIM_ONLY_PREDS.csv --retrieval bm25_top20.jsonl --k 5 --label_col <predicted label column>
```

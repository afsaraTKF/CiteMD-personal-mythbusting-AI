# Review before committing

1. Start with `REPORT.md`, then `PROTOCOL.md` and `REPORT_UPDATES.md`.
2. Confirm `results/verification.json` says verified=true and that `jobs.json`
   matches completed scheduler records in `results/slurm_accounting.json`.
3. Inspect `exports/rag_bm25.csv`, `rag_dense.csv`, `rag_gold.csv` and the matched
   no-evidence control. References were joined only after inference.
4. Inspect `exports/llm_stance.csv`: 3,349 rows with cid,pid,stance,confidence.
   The 3,922-row extension and pinned NLI counterparts cover the noise passages.
5. Compare checker retention, decisive answer coverage, and confidence-only filtering
   at equal coverage to assess the accuracy–coverage trade-off.
6. Read `results/failure_review.md` and the raw review packets. Check passage scope,
   omitted qualifiers, and reported belief versus author assertion. The category
   counts describe the 27 reviewed output cases.
7. Check the paired noise results alongside the order-preserved subsets and the
   relevance of added passages.
8. Run `python3 evidence_experiments/verify.py` from the repository root. It must
   validate completed runs, IDs, input/output hashes, and recomputed scores.
9. Inspect the folder before staging. `local/` weights are ignored; frozen inputs,
   raw responses, and exact prompts are included for reproducibility.
10. Stage and commit this folder yourself after review. Root `retrieval/` changes
    are fetched teammate updates. This folder includes the snapshots used in its
    evaluation and can be reviewed and committed independently.

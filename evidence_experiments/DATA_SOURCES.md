# Datasets and model versions

HealthVer claim/evidence text and annotations: Mourad Sarrouti, Asma Ben Abacha,
Yassine Mrabet and Dina Demner-Fushman (2021), *Evidence-based Fact-Checking of
Health-related Claims*, Findings of EMNLP, 3499–3512.
[Paper](https://aclanthology.org/2021.findings-emnlp.297/),
[dataset and license](https://github.com/sarrouti/HealthVer).
HealthVer is distributed under CC BY 4.0. Original annotations are preserved;
deduplication, derived evidence profiles and selected evidence bundles are
documented in `PROTOCOL.md`.

SciFact claims/references in the historical thinking comparison: David Wadden,
Shanchuan Lin, Kyle Lo, Lucy Lu Wang, Madeleine van Zuylen, Arman Cohan and
Hannaneh Hajishirzi (2020), *Fact or Fiction: Verifying Scientific Claims*.
[Project and original license](https://github.com/allenai/scifact).
The thinking comparison uses its labeled development split.

Retrieval preparation, ranking files, NLI outputs and aggregation source:
Aayushi's `6232ce5d45bcc0a510a197d37db4ece2cea0477d` revision in the team's
[repository](https://github.com/afsaraTKF/CiteMD-personal-mythbusting-AI).
Snapshots are under `inputs/upstream/` and `inputs/team_scripts/`, with hashes
in `inputs/freeze.json`. Our aggregation preserves her valid-input rules but
changes missing/invalid handling to prevent silent Neutral defaults.

Qwen model:
[Qwen/Qwen3.8-27B](https://huggingface.co/Qwen/Qwen3.8-27B), pinned revision
`37561816e66b5b9153b1b64c10968c18c1e6f4a0`. Weights are stored in the local cache.

NLI model:
[MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli](https://huggingface.co/MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli),
pinned reproduction revision `b3546ea6b0346eb6f8d5d68b13c7dc6d0376b3d7`.
The complete reproduction scores all 3,922 pairs. The original upstream CSV
is retained as a comparison run. Local weights and download hashes are recorded
in `nli_model_manifest.json`.

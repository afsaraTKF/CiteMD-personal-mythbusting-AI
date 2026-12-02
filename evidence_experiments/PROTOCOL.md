# Evidence experiment protocol

The experiment design was recorded before inference. The study examines how
retrieval coverage, passage interpretation, and evidence-combination rules affect
claim verification on HealthVer. Scores measure agreement with passage labels
and their combined claim-level evidence profiles.

## Conditions and unchanged components

Use the existing pinned Qwen/Qwen3.8-27B revision, BF16, and one H200.
BM25 top-5, dense top-5, all unique gold
passages and a matched no-evidence control use identical system instructions and
greedy decoding (512 output tokens). The matched control holds the prompt fixed
while varying supplied evidence; the earlier closed-book run remains a historical
comparison. The gold condition supplies every unique annotated passage for a
claim. Prompts contain the claim, passage IDs, and passage text. Evaluation labels
and retrieval annotations are kept in the scoring files.

LLM stance uses each passage as premise and exact claim as hypothesis, with
Supports/Refutes/Neutral, confidence and a short reason. Score the 1,694 unique
annotated pairs after deduplication. The 3,349-pair upstream union is extended
by the 573 pairs needed for complete controlled-noise coverage (3,922 total).
Annotated pairs provide the stance-scoring set; the full union supplies predictions
for every displayed passage. Missing or invalid predictions are recorded explicitly.

Noise conditions preserve Aayushi's frozen passage selections: clean (183),
random non-gold additions (183), hard non-gold additions (183), 1S1R (70).
Targets are computed from the annotated base passages included in each bundle.
The added passages are non-gold selections: random passages or highly ranked
BM25 passages. The analysis measures decision changes under these additions
and reviews their relevance, scope, and contribution to conflict.

The thinking-off ablation matches all 530 inputs, system prompt, sampling,
seed 42, batch size 16, context 8192 and output allowance 4096 of the historical
low-thinking run. Only enable_thinking changes (reasoning_effort applies only
when thinking is enabled). Both runs use seed 42.

## Aggregation and checking

Compare majority (decisive tie -> Conflicting), conflict preservation, and fixed
confidence-weighted margins 0.5 and 0.8. These reproduce the upstream algorithms,
with explicit INVALID propagation for missing or malformed predictions.
Oracle conflict preservation reproduces the rule-defined references exactly,
providing an implementation check. Weighted rules use each model's label
confidence with fixed margins of 0.5 and 0.8.

Compare joint RAG with NLI verdicts aggregated from exactly the same passages.
Also compare LLM-stance aggregation with NLI-stance aggregation. Gate only when
both are valid and equal; other cases are recorded as ABSTAIN.
Report all-label retention separately from decisive Supported/Refuted coverage,
errors caught, correct decisions rejected, remaining errors and confidence-only
retention at identical coverage. Thresholds are fixed before evaluation.

Preserve Aayushi's original NLI CSV and manifest for comparison. The complete
3,922-pair reproduction uses a separately pinned checkpoint, providing a uniform
NLI run across retrieval and noise conditions. Its revision is recorded in
`nli_model_manifest.json`.

## Evaluation and verification

Report four-class reference agreement, macro-F1, per-class precision/recall/F1,
confusion matrices, invalids, uncertainty, and the decisive-reference subset.
Full-profile scores measure end-to-end recovery of a claim's annotated evidence
profile. Visible-subset scores measure the interpretation of the annotated
passages actually supplied. The analysis tracks the number and stances of
annotated passages in each retrieved set.

Use paired topic-cluster bootstrap (1000 repeats, seed 2026) for HealthVer and
the historical citation clusters for the SciFact thinking comparison. Compare
noise conditions on identical claims. Split retrieval into zero annotated
passages, neutral-only, one-sided, and both-sided evidence groups. Review a fixed
sample of model decisions using passage IDs, claim scope, and evidence relations.
The Codex-assisted review covers 27 output cases across eight distinct claims.

Freeze input hashes, exact rendered prompts, source hashes, model revision,
environment, decoding, GPU information and completion status. Checkpoint every
batch and resume only identical configurations. Require every expected ID exactly
once, recorded truncation/format errors, successful jobs, independent metric
recomputation and artifact checksums. Preserve historical baseline outputs.

## Analysis amendment before noise inference

During RAG execution, source inspection identified that the upstream noise builder
reshuffles the base passage order between conditions. The frozen inputs are
preserved, and the full comparison measures the prepared context changes.
A secondary sensitivity analysis selects cases whose annotated base passages
retain the clean relative order, using passage IDs before noise predictions
exist. Both cohort sizes and paired results are reported.

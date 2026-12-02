#!/bin/bash
# Source from a Slurm allocation; use the already verified Python 3.13 archive.
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?Submit from repository root}"
CITEMD_EVIDENCE_ENV="/tmp/citemd-evidence-${SLURM_JOB_ID}"
mkdir -p "$CITEMD_EVIDENCE_ENV"
tar -xf baseline/local/python313-env.tar -C "$CITEMD_EVIDENCE_ENV"
export CITEMD_EVIDENCE_PYTHON="$CITEMD_EVIDENCE_ENV/env/bin/python"
export PATH="$CITEMD_EVIDENCE_ENV/env/bin:$PATH"
export LD_PRELOAD="/usr/lib64/libstdc++.so.6${LD_PRELOAD:+:$LD_PRELOAD}"
export VLLM_USE_FLASHINFER_SAMPLER=0
export HF_HOME=/scratch/atk331/huggingface-cache
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export TOKENIZERS_PARALLELISM=false
export OMP_NUM_THREADS=8
export VLLM_CACHE_ROOT="$CITEMD_EVIDENCE_ENV/vllm"
export TRITON_CACHE_DIR="$CITEMD_EVIDENCE_ENV/triton"
export TORCHINDUCTOR_CACHE_DIR="$CITEMD_EVIDENCE_ENV/torch"
export VLLM_NO_USAGE_STATS=1
export DO_NOT_TRACK=1

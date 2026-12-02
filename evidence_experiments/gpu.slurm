#!/bin/bash
#SBATCH --job-name=citemd_evidence
#SBATCH --account=torch_pr_1269_tandon_advanced
#SBATCH --gres=gpu:1
#SBATCH --constraint=h200
#SBATCH --comment=preemption=yes;requeue=true
#SBATCH --cpus-per-task=8
#SBATCH --mem=96G
#SBATCH --time=00:30:00
#SBATCH --output=evidence_experiments/logs/gpu-%j.log
source evidence_experiments/runtime.sh
test -f evidence_experiments/preflight.json
nvidia-smi
"$CITEMD_EVIDENCE_PYTHON" -m pip freeze > "evidence_experiments/logs/environment-${SLURM_JOB_ID}.txt"
if [[ "${1:?stage required}" == nli ]]; then
    "$CITEMD_EVIDENCE_PYTHON" evidence_experiments/run_nli.py
else
    "$CITEMD_EVIDENCE_PYTHON" evidence_experiments/run.py --stage "$1" --resume
fi

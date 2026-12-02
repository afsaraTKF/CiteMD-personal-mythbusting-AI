#!/bin/bash
#SBATCH --job-name=citemd_evidence_check
#SBATCH --account=torch_pr_1269_tandon_advanced
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=00:30:00
#SBATCH --output=evidence_experiments/logs/preflight-%j.log
source evidence_experiments/runtime.sh
"$CITEMD_EVIDENCE_PYTHON" evidence_experiments/preflight.py

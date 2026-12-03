#!/bin/bash
#SBATCH --job-name=citemd_analysis
#SBATCH --account=torch_pr_1269_tandon_advanced
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=00:30:00
#SBATCH --output=evidence_experiments/logs/analysis-%j.log
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?Submit from repository root}"
python3 -m unittest discover -s evidence_experiments -p 'test_*.py' -v
python3 evidence_experiments/analyze.py
python3 evidence_experiments/report.py
python3 evidence_experiments/capture_accounting.py
python3 evidence_experiments/verify.py

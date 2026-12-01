#!/bin/bash
#SBATCH --job-name=citemd-nli
#SBATCH --account=torch_pr_1374_tandon_advanced
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=01:00:00
#SBATCH --output=nli_%j.log
set -euo pipefail
module purge
module load anaconda3/2025.06
export PIP_CACHE_DIR=/scratch/$USER/pip_cache
export HF_HOME=/scratch/$USER/hf_cache
ENV=/scratch/$USER/nli_env
if [ ! -d "$ENV" ]; then python -m venv "$ENV"; fi
source "$ENV/bin/activate"
pip install -q torch transformers sentencepiece protobuf
nvidia-smi --query-gpu=name --format=csv
python nli_stance.py --out_dir outputs
python aggregate.py --out_dir outputs --stance nli=outputs/nli_stance.csv

"""Queue the remaining inference stages sequentially and record their job IDs."""
import argparse
import subprocess

from common import HERE, dump


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--after", required=True, help="Existing RAG job ID")
    a = p.parse_args()
    if (HERE / "jobs.json").exists():
        raise FileExistsError("Submission record already exists; avoid duplicate GPU jobs")
    jobs = {"preflight": "25373980", "rag": a.after}
    previous = a.after
    dump(HERE / "jobs.json", jobs)
    for stage in ("stance", "noise", "ablation", "nli"):
        command = ["sbatch", "--parsable", "--dependency=afterok:" + previous,
                   "--job-name=citemd_" + stage, "evidence_experiments/gpu.slurm", stage]
        previous = subprocess.check_output(command, text=True).strip().split(";")[0]
        if not previous.isdigit():
            raise ValueError("Unexpected scheduler job ID")
        jobs[stage] = previous
        dump(HERE / "jobs.json", jobs)
        print(stage, previous, flush=True)


if __name__ == "__main__":
    main()

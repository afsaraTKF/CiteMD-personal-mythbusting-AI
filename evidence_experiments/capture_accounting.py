"""Capture Slurm accounting for the recorded experiment jobs."""
import csv
import io
import json
import subprocess
import time

from common import HERE, dump


def main():
    jobs = json.loads((HERE / "jobs.json").read_text())
    if not all(str(x).isdigit() for x in jobs.values()):
        raise ValueError("Invalid job IDs")
    query_ids=list(jobs.values())
    workflow=HERE/"workflow.json"
    if workflow.exists():
        query_ids.append(json.loads(workflow.read_text())["postprocess_job_id"])
    command = ["sacct", "-X", "-j", ",".join(query_ids), "--format=JobID,JobName,State,ExitCode,ElapsedRaw,AllocTRES", "-P"]
    for attempt in range(7):
        text = subprocess.check_output(command, text=True)
        records = list(csv.DictReader(io.StringIO(text),delimiter="|"))
        complete={r["JobID"] for r in records if r["State"]=="COMPLETED" and r["ExitCode"]=="0:0"}
        if set(jobs.values())<=complete:
            break
        if attempt<6:
            time.sleep(5)
    dump(HERE / "results/slurm_accounting.json",dict(jobs=jobs,records=records,command=command))
    print(text)


if __name__ == "__main__":
    main()

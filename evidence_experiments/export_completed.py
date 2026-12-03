"""Export teammate-compatible CSVs from completed, hash-verified stages."""
import json

from analyze import load_run
from common import HERE, digest, dump, read_jsonl, unique, verify_inputs, write_csv


def main():
    verify_inputs()
    refs=unique(read_jsonl(HERE/"inputs/references.jsonl"))
    source_manifests={}
    for stage in ("rag","noise","stance"):
        rows,manifest=load_run(stage)
        source_manifests[stage]=dict(complete=True,n=manifest["n"],predictions_sha256=manifest["predictions_sha256"],slurm_job_id=manifest["slurm_job_id"])
        if stage=="stance":
            import csv
            with (HERE/"inputs/upstream/nli_stance.csv").open(newline="",encoding="utf-8") as stream:
                core={(r["cid"],r["pid"]) for r in csv.DictReader(stream)}
            exported=[dict(r,stance=r["prediction"]) for r in rows]
            write_csv(HERE/"exports/llm_stance_all3922.csv",exported,["cid","pid","stance","confidence"])
            selected=[r for r in exported if (r["cid"],r["pid"]) in core]
            assert len(selected)==3349
            write_csv(HERE/"exports/llm_stance.csv",selected,["cid","pid","stance","confidence"])
        else:
            requests=unique(read_jsonl(HERE/"inputs/requests"/(stage+".jsonl")))
            for condition in sorted({r["condition"] for r in rows}):
                selected=[dict(r,reference_label=refs[r["uid"]]["reference_label"],claim=requests[r["uid"]]["claim"]) for r in rows if r["condition"]==condition]
                write_csv(HERE/"exports"/("rag_"+condition+".csv"),selected,
                    ["cid","condition","prediction","confidence","reference_label","claim","reason","parse_error"])
    dump(HERE/"exports/completed_source_manifests.json",source_manifests)
    print("Completed stage CSVs exported. Full-study verification still requires ablation, pinned NLI and final analysis.")


if __name__=="__main__":
    main()

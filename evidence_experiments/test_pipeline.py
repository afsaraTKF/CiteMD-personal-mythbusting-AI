"""Isolated synthetic integration test; fixtures never touch actual experiment outputs."""
import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import analyze
import common
import report
import verify
from common import HERE, digest, dump, messages, read_jsonl, settings, write_jsonl


class PipelineIntegrationTest(unittest.TestCase):
    def test_complete_analysis_report_and_independent_audit_in_temporary_directory(self):
        with tempfile.TemporaryDirectory(prefix="citemd-synthetic-test-") as temporary:
            directory=Path(temporary)
            shutil.copytree(HERE/"inputs",directory/"inputs")
            for name in ("common.py","run.py","run_nli.py","README.md","PROTOCOL.md","preflight.json","nli_model_manifest.json"):
                shutil.copyfile(HERE/name,directory/name)
            refs={r["uid"]:r for r in read_jsonl(directory/"inputs/references.jsonl")}
            old=json.loads((directory/"inputs/legacy/thinking_low_manifest.json").read_text())
            nli_spec=json.loads((directory/"nli_model_manifest.json").read_text())
            jobs={"preflight":"100"}
            for number,stage in enumerate(("rag","stance","noise","ablation","nli"),101):
                jobs[stage]=str(number)
                path=directory/"runs"/stage
                path.mkdir(parents=True)
                source=directory/"inputs/requests"/("stance.jsonl" if stage=="nli" else stage+".jsonl")
                requests=read_jsonl(source)
                records=[]; prompts=[]
                for row in requests:
                    if stage=="nli":
                        records.append(dict(uid=row["uid"],cid=row["cid"],pid=row["pid"],prediction="Supports",confidence=1.,
                            p_support=1.,p_refute=0.,p_neutral=0.,original_tokens=30,truncated=False))
                        continue
                    stance=stage=="stance"
                    label="Supports" if stance else refs.get(row["uid"],{}).get("reference_label","Supported")
                    answer={"stance" if stance else "label":label,"confidence":.9,"reason":"Synthetic test fixture, not model evidence."}
                    if stage in ("rag","noise"):
                        answer.update(supporting_pids=[],refuting_pids=[])
                    records.append(dict(uid=row["uid"],cid=row["cid"],pid=row.get("pid"),condition=row["condition"],
                        prediction=label,confidence=.9,reason=answer["reason"],parse_error=None,finish_reason="stop",
                        supporting_pids=[],refuting_pids=[],unshown_citation_ids=[],input_tokens=30,output_tokens=25,
                        raw_output=json.dumps(answer)))
                    msg=messages(row,stage)
                    prompts.append(dict(uid=row["uid"],messages=msg,prompt="\n".join(x["content"] for x in msg)))
                write_jsonl(path/"predictions.jsonl",records)
                manifest=dict(complete=True,n=len(records),input_sha256=digest(source),predictions_sha256=digest(path/"predictions.jsonl"),
                    source_sha256={name:digest(directory/name) for name in (("run_nli.py","common.py") if stage=="nli" else ("run.py","common.py"))},
                    revision=nli_spec["revision"] if stage=="nli" else old["revision"],
                    model=nli_spec["model"] if stage=="nli" else old["model"],
                    model_manifest_sha256=digest(directory/"nli_model_manifest.json"),
                    dtype="bfloat16",batch_size=16,max_model_len=8192,
                    versions=old["versions"],sampling=settings("stance" if stage=="nli" else stage),
                    slurm_job_id=str(number),load_seconds=.1,generation_seconds=.2,invalid_outputs=0,truncated_pairs=0)
                if stage!="nli":
                    write_jsonl(path/"prompts.jsonl",prompts)
                    manifest.update(prompts_sha256=digest(path/"prompts.jsonl"),
                        prompt_bundle_sha256=__import__("hashlib").sha256(json.dumps([p["prompt"] for p in prompts],ensure_ascii=False).encode()).hexdigest())
                dump(path/"manifest.json",manifest)
            dump(directory/"jobs.json",jobs)
            dump(directory/"results/slurm_accounting.json",dict(jobs=jobs,records=[dict(JobID=j,State="COMPLETED",ExitCode="0:0") for j in jobs.values()]))
            with patch.object(common,"HERE",directory),patch.object(analyze,"HERE",directory),patch.object(report,"HERE",directory),patch.object(verify,"HERE",directory),patch("sys.argv",["verify.py"]),contextlib.redirect_stdout(io.StringIO()):
                analyze.main()
                report.main()
                for name in ("REPORT.md","REPORT_UPDATES.md","results/breakdowns.md"):
                    prose=(directory/name).read_text().lower()
                    for obsolete_topic in ("source authentication","physician authentication","fabricated websites","source credibility"):
                        self.assertNotIn(obsolete_topic,prose)
                verify.main()
                verify.main()
            result=json.loads((directory/"results/verification.json").read_text())
            self.assertTrue(result["verified"])
            self.assertGreater(result["independent_metric_tables_checked"],30)
            self.assertTrue((directory/"REPORT.md").is_file())


if __name__=="__main__":
    unittest.main()

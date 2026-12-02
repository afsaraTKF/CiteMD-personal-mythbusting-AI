"""CPU-only scientific-integrity tests; no model imports or remote requests."""
import copy
import importlib.util
import json
import math
import unittest

from common import HERE, RULES, aggregate, messages, parse, read_jsonl, settings, unique, verify_inputs


class IntegrityTests(unittest.TestCase):
    def test_frozen_inputs_and_counts(self):
        freeze = verify_inputs()
        self.assertEqual(freeze["counts"], dict(rag=920, stance=3922, noise=619, ablation=530))
        for stage in freeze["counts"]:
            unique(read_jsonl(HERE / "inputs/requests" / (stage + ".jsonl")))

    def test_no_label_or_metadata_leakage(self):
        row = dict(claim="synthetic claim", passages=[dict(pid="p1", text="synthetic passage")])
        for stage in ("rag", "noise", "stance", "ablation"):
            contaminated = copy.deepcopy(row)
            contaminated.update(reference_label="SECRET_REF", condition="SECRET_CONDITION", topic="SECRET_TOPIC", question="SECRET_QUESTION")
            contaminated["passages"][0].update(is_gold="SECRET_GOLD", pair_label="SECRET_PAIR")
            self.assertEqual(messages(row, stage), messages(contaminated, stage))
            self.assertNotIn("SECRET", json.dumps(messages(contaminated, stage)))

    def test_matched_control_identical_system(self):
        row = read_jsonl(HERE / "inputs/requests/rag.jsonl")[0]
        self.assertEqual(messages(row, "rag")[0], messages(dict(row, passages=[]), "rag")[0])

    def test_thinking_ablation_exact_sampling_and_messages(self):
        old = json.loads((HERE / "inputs/legacy/thinking_low_manifest.json").read_text())
        self.assertEqual(settings("ablation"), old["sampling"])
        row = read_jsonl(HERE / "inputs/requests/ablation.jsonl")[0]
        self.assertEqual(messages(row, "ablation"), [{"role": "system", "content": old["system_prompt"]},
                                                  {"role": "user", "content": "Assess this claim:\n" + row["claim"]}])

    def test_parser_rejects_nonfinite_and_boolean_confidence(self):
        for value in (True, float("nan"), float("inf"), -0.1, 1.1, "0.9"):
            answer, error = parse(json.dumps(dict(label="Supported", confidence=value, reason="x")), "stop", "ablation")
            self.assertIsNone(answer)
            self.assertEqual(error, "invalid_confidence")

    def test_truncated_prefix_is_invalid(self):
        answer, error = parse('{"label":"Supported","confidence":0.9,"reason":"x"}', "length", "ablation")
        self.assertIsNone(answer)
        self.assertEqual(error, "generation_length")

    def test_reasoning_cannot_override_final_answer(self):
        answer, error = parse('<think>Supported</think>{"label":"Refuted","confidence":0.8,"reason":"x"}', "stop", "ablation")
        self.assertIsNone(error)
        self.assertEqual(answer["label"], "Refuted")

    def test_unshown_citations_are_a_separate_grounding_error(self):
        answer, error = parse(json.dumps(dict(label="Supported", confidence=0.9, reason="x", supporting_pids=["fake"], refuting_pids=[])), "stop", "rag", ["real"])
        self.assertIsNone(error)
        self.assertEqual(answer["unshown_citation_ids"], ["fake"])

    def test_invalid_and_missing_pairs_never_become_neutral(self):
        for rule in RULES:
            self.assertEqual(aggregate([], rule), "INVALID")
            self.assertEqual(aggregate([("INVALID", 0.9)], rule), "INVALID")
            self.assertEqual(aggregate([("Supports", None)], rule), "INVALID")
            self.assertEqual(aggregate([("Neutral", 0.9)], rule), "Insufficient")

    def test_conflict_is_not_majority(self):
        pairs = [("Supports", 0.9), ("Supports", 0.9), ("Refutes", 0.8)]
        self.assertEqual(aggregate(pairs, "conflict"), "Conflicting")
        self.assertEqual(aggregate(pairs, "majority"), "Supported")

    def test_rules_match_upstream_on_valid_inputs(self):
        import itertools
        path = HERE / "inputs/team_scripts/aggregate.py"
        spec = importlib.util.spec_from_file_location("upstream_aggregate", path)
        upstream = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(upstream)
        for sequence in itertools.product(("Supports", "Refutes", "Neutral"), repeat=4):
            pairs = [(s, 0.9 - 0.1*i) for i, s in enumerate(sequence)]
            for ours, theirs in zip(RULES, upstream.RULES):
                self.assertEqual(aggregate(pairs, ours), theirs(pairs))

    def test_annotated_reference_aggregation(self):
        claims = read_jsonl(HERE / "inputs/upstream/test_claims.jsonl")
        for c in claims:
            pairs = [(labs[0], 1.0) for labs in c["gold"].values()]
            self.assertEqual(aggregate(pairs, "conflict"), c["claim_label"])

    def test_invalid_outputs_count_as_errors(self):
        from metrics import classification
        rows = [dict(cid="a", cluster="1", reference_label="Supported", prediction="Supported", confidence=.9),
                dict(cid="b", cluster="2", reference_label="Refuted", prediction="INVALID", confidence=None)]
        result = classification(rows)
        self.assertEqual(result["accuracy"], .5)
        self.assertEqual(result["invalid_outputs"], 1)

    def test_decisive_subset_does_not_call_valid_abstention_a_format_error(self):
        from metrics import classification
        row=dict(cid="a",cluster="one",reference_label="Supported",prediction="Insufficient",confidence=.9)
        result=classification([row],("Supported","Refuted"))
        self.assertEqual(result["accuracy"],0)
        self.assertEqual(result["invalid_outputs"],0)

    def test_gate_coverage_is_not_decisive_coverage(self):
        from metrics import gate
        rows = [dict(cid="a",cluster="1",reference_label="Conflicting",prediction="Conflicting",confidence=.9),
                dict(cid="b",cluster="2",reference_label="Supported",prediction="Supported",confidence=.8)]
        checker = [dict(rows[0]),dict(rows[1],prediction="Refuted")]
        selected, summary = gate(rows,checker)
        self.assertEqual(summary["retention_coverage"], .5)
        self.assertEqual(summary["decisive_coverage"], 0)
        self.assertEqual(selected[1]["prediction"],"ABSTAIN")
        self.assertEqual(summary["correct_rejected"],1)
        self.assertEqual(summary["confidence_control_retained"],1)

    def test_paired_cluster_bootstrap_and_reference_validation(self):
        from metrics import paired
        left = [dict(cid="a",cluster="one",reference_label="Supported",prediction="Refuted"),
                dict(cid="b",cluster="one",reference_label="Refuted",prediction="Refuted")]
        right = [dict(r,prediction=r["reference_label"]) for r in left]
        result = paired(left,right)
        self.assertEqual(result["delta_right_minus_left"], .5)
        self.assertEqual(result["delta_95pct_cluster_bootstrap"]["lower"],.5)
        self.assertEqual(result["corrections"],1)
        with self.assertRaises(AssertionError):
            paired(left,list(reversed(right)))


if __name__ == "__main__":
    unittest.main()

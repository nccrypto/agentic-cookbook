"""A scheduled job needs usable evidence even when two records agree."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import runpy
import unittest


ROOT = Path(__file__).resolve().parents[1]
RECIPE = ROOT / "cookbooks" / "evidence-first-action"
MODULE = runpy.run_path(str(RECIPE / "src" / "run.py"))


class EvidenceFirstActionTests(unittest.TestCase):
    def setUp(self):
        self.fixture = json.loads((RECIPE / "inputs/cases.json").read_text(encoding="utf-8"))
        self.cutoff = self.fixture["as_of"]
        self.clean = next(case for case in self.fixture["cases"] if case["case"] == "clean")

    def test_decision_and_reason_for_every_fixture(self):
        expected = {
            "clean": ("verified_scheduled", "exact_fresh_readback"),
            "accepted_only": ("hold", "missing_readback"),
            "wrong_job": ("hold", "request_mismatch:job_id"),
            "wrong_revision": ("hold", "request_mismatch:revision"),
            "wrong_schedule": ("hold", "request_mismatch:scheduled_for"),
            "retained_draft": ("hold", "state_not_scheduled"),
            "predates_request": ("hold", "readback_predates_request"),
            "stale": ("hold", "stale_readback"),
            "future": ("hold", "future_readback"),
            "exact_boundary": ("verified_scheduled", "exact_fresh_readback"),
            "malformed_time": ("hold", "invalid_timestamp"),
            "echoed_impossible_date": ("hold", "invalid_timestamp"),
            "blank_job": ("hold", "invalid_field:job_id"),
            "due_at_cutoff": ("hold", "schedule_due"),
            "missing_request": ("hold", "missing_request"),
        }
        cases = self.fixture["cases"]
        self.assertCountEqual(expected, [case["case"] for case in cases])
        for case in cases:
            with self.subTest(case=case["case"]):
                self.assertEqual(MODULE["decide"](case, self.cutoff), expected[case["case"]])

    def test_failed_acknowledgment_does_not_report_success(self):
        changed = {**self.clean, "acknowledgment": "failed"}
        self.assertEqual(MODULE["decide"](changed, self.cutoff),
                         ("hold", "acknowledgment_not_accepted"))

    def test_invalid_request_cannot_abort_the_next_decision(self):
        for bad in (None, 42, "accepted", []):
            with self.subTest(request=bad):
                fixture = {"as_of": self.cutoff, "cases": [
                    {**self.clean, "case": "bad", "request": bad}, self.clean,
                ]}
                first, second = MODULE["evaluate"](fixture)["cases"]
                self.assertEqual((first["decision"], first["reason"]), ("hold", "missing_request"))
                self.assertEqual(second["decision"], "verified_scheduled")

    def test_matching_bad_fields_do_not_prove_a_schedule(self):
        for field, value, reason in (
            ("revision", "\t", "invalid_field:revision"),
            ("job_id", 42, "invalid_field:job_id"),
            ("scheduled_for", "tomorrow", "invalid_timestamp"),
            ("scheduled_for", "2030-1-2T09:00:00Z", "invalid_timestamp"),
            ("scheduled_for", "2030-01-01T10:19:59Z", "schedule_due"),
        ):
            with self.subTest(field=field, value=value):
                case = copy.deepcopy(self.clean)
                for record in ("request", "readback"):
                    case[record][field] = value
                self.assertEqual(MODULE["decide"](case, self.cutoff), ("hold", reason))

    def test_exact_freshness_boundary_and_one_second_outside(self):
        for observed, decision in (("10:05:00", "verified_scheduled"), ("10:04:59", "hold")):
            with self.subTest(observed=observed):
                case = copy.deepcopy(self.clean)
                case["readback"]["observed_at"] = f"2030-01-01T{observed}Z"
                self.assertEqual(MODULE["decide"](case, self.cutoff)[0], decision)

    def test_noncanonical_readback_and_missing_cutoff_stay_on_hold(self):
        case = copy.deepcopy(self.clean)
        case["readback"]["observed_at"] = "2030-1-1T10:15:00Z"
        self.assertEqual(MODULE["decide"](case, self.cutoff), ("hold", "invalid_timestamp"))
        result = MODULE["evaluate"]({"cases": [self.clean]})
        self.assertEqual(result["cases"][0]["reason"], "invalid_timestamp")

import copy
import json
from pathlib import Path
import unittest

from age_runtime.core.strategic_configuration_review import audit
from age_runtime.core.runner import digest


class StrategicConfigurationReviewTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[1] / "scenarios"
        self.quarterly = json.loads((root / "quarterly-matrix-synthetic.json").read_text())
        self.relief = json.loads((root.parent / "strategic/scenarios/qualification/river-basin-relief.json").read_text())["scenario"]

    def test_distinct_native_configurations(self):
        for scenario, turns, actors in ((self.quarterly, 8, 7), (self.relief, 6, 3)):
            before = copy.deepcopy(scenario)
            result = audit(scenario)
            self.assertEqual(result["scenario_digest"], digest(scenario))
            self.assertEqual(result["turns"], turns)
            self.assertEqual(result["actors"], actors)
            self.assertEqual(result["status"], "structural_review_only")
            self.assertEqual(scenario, before)
            self.assertEqual(result, audit(scenario))

    def test_review_flags_and_native_authority(self):
        candidate = copy.deepcopy(self.relief)
        candidate["permission_terms"]["transport_access"]["max_due_minute"] = candidate["turn_minutes"]
        candidate["matrix_effects"]["repair"]["water_service"] = 10
        findings = audit(candidate)["findings"]
        codes = {r["code"] for r in findings}
        self.assertIn("permission_no_execution_window", codes)
        self.assertIn("full_span_contribution", codes)
        self.assertIn("opening_goal_satisfied", codes)
        candidate["matrix_effects"]["repair"]["repair_supply"] = 1
        with self.assertRaises(ValueError):
            audit(candidate)

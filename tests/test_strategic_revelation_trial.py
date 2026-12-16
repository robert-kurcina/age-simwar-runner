import json
from pathlib import Path
import unittest

from age_runtime.interfaces.strategic_revelation_trial import Initiative, draw_wings, visible_basis, opening_for_trial
from age_runtime.core.runner import initialize, establish_context, digest, verify_checkpoint
from age_runtime.core.observations import observe


class StrategicRevelationTrialTests(unittest.TestCase):
    def test_variable_order_count_and_carry(self):
        t = Initiative(balance=4)
        self.assertEqual(t.priority(), "meridian")
        self.assertEqual(t.spend("meridian", ["negotiating"])["after"], 2)
        self.assertEqual(t.priority(), "meridian")
        t.spend("meridian", ["operations"])
        self.assertEqual(t.priority(), "haven")
        t.spend("haven", ["negotiating"])
        self.assertEqual(t.priority(), "haven")
        t.pass_turn("haven")
        self.assertIsNone(t.priority())
        self.assertEqual(t.balance, 2)
        t.next_week({"meridian": ["negotiating"]})
        self.assertEqual(t.available("meridian"), {"operations"})
        self.assertEqual(t.balance, 2)

    def test_rejection_and_no_free_capacity(self):
        t = Initiative()
        with self.assertRaises(ValueError):
            t.spend("meridian", ["operations"])
        self.assertEqual(t.balance, -2)
        t.spend("haven", ["operations"])
        with self.assertRaises(ValueError):
            t.spend("meridian", ["operations", "operations"])
        self.assertEqual(t.balance, 0)
        t.spend("meridian", ["operations", "negotiating"])
        self.assertEqual(t.priority(), "haven")
        with self.assertRaises(ValueError):
            t.spend("haven", ["operations"])
        self.assertEqual(t.balance, -3)

    def test_config_and_scoped_opening(self):
        root = Path(__file__).resolve().parents[1] / "strategic/scenarios/qualification"
        cfg = json.loads((root / "harbor-compact-combined.json").read_text())
        spec = json.loads((root / cfg["scenario"]).read_text())
        opening = json.loads((root / cfg["opening"]).read_text())
        self.assertEqual(draw_wings(cfg["cue_seed"], cfg["cue_pool"], sum(cfg["attempt_budget"])), cfg["cue_wings"])
        revised = opening_for_trial(opening, cfg["opening_replacements"])
        self.assertIn("40 credits", next(d["description"] for d in opening["details"] if d["id"] == "inc:meridian"))
        state = initialize(spec)
        state = establish_context(spec, state, digest(state), revised)
        verify_checkpoint(spec, state)
        obs = observe(spec, state, "meridian")
        self.assertIn("32 credits", obs["established_context"]["inc:meridian"]["description"])
        self.assertNotIn("inc:haven", obs["established_context"])
        self.assertTrue(visible_basis(obs, ["inc:berths"]))
        with self.assertRaises(ValueError):
            visible_basis(obs, ["inc:haven"])
        with self.assertRaises(ValueError):
            visible_basis(obs, ["inc:unopened_cue"])
        self.assertNotIn("cue_wings", obs)

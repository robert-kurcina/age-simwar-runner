import json
from pathlib import Path
import unittest

from age_runtime.core import runner, referee_exchange, concern_exchange
from age_runtime.core.strategic_direction import state_only_staff_prompt, STAFF_DIRECTION, GM_DIRECTION
from age_runtime.interfaces.strategic_revelation_trial import opening_for_trial


class StrategicDirectionTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[1] / "scenarios/qualification"
        cfg = json.loads((root / "harbor-compact-combined.json").read_text())
        self.spec = json.loads((root / cfg["scenario"]).read_text())
        opening = opening_for_trial(json.loads((root / cfg["opening"]).read_text()),
                                    cfg["opening_replacements"])
        state = runner.initialize(self.spec)
        self.state = runner.establish_context(self.spec, state, runner.digest(state), opening)

    def test_prompt_is_scoped_and_read_only(self):
        before = runner.digest(self.state)
        prompt = state_only_staff_prompt(self.spec, self.state, "meridian", initiative="meridian")
        body = json.loads(prompt.split("\n", 1)[1])
        self.assertTrue(body["orders_allowed"])
        self.assertIn("inc:meridian", body["observation"]["established_context"])
        self.assertNotIn("inc:haven", body["observation"]["established_context"])
        self.assertNotIn("cue_wings", prompt)
        self.assertEqual(runner.digest(self.state), before)
        self.assertIn("known unavailable", prompt)
        self.assertIn("claim is not proof", prompt)
        self.assertIn("Never choose or execute", prompt)

    def test_refresh_after_material_change_and_capacity(self):
        state = runner.establish_context(self.spec, self.state, runner.digest(self.state),
            {"details": [{"id": "inc:extra_cargo", "kind": "administrative_detail",
              "label": "Cargo", "description": "Extra cargo already booked; unavailable.",
              "audience": ["meridian", "haven"], "basis": "Synthetic test"}]})
        text = state_only_staff_prompt(self.spec, state, "meridian", initiative="meridian",
                                       occupied=("negotiating",))
        body = json.loads(text.split("\n", 1)[1])
        self.assertIn("unavailable", body["observation"]["established_context"]["inc:extra_cargo"]["description"])
        self.assertEqual(body["available_management_leads"], ["operations"])
        blocked = state_only_staff_prompt(self.spec, state, "meridian", initiative=None)
        self.assertFalse(json.loads(blocked.split("\n", 1)[1])["orders_allowed"])
        full = state_only_staff_prompt(self.spec, state, "meridian", initiative="meridian",
                                       occupied=("negotiating", "operations"))
        self.assertFalse(json.loads(full.split("\n", 1)[1])["orders_allowed"])
        with self.assertRaises(ValueError):
            state_only_staff_prompt(self.spec, state, "meridian", initiative="haven")

    def test_terminal_and_existing_prompt_integration(self):
        state = self.state
        for _ in range(6):
            state = runner.advance(self.spec, state)
        text = state_only_staff_prompt(self.spec, state, "meridian", initiative="meridian")
        body = json.loads(text.split("\n", 1)[1])
        self.assertTrue(body["terminal"])
        self.assertFalse(body["orders_allowed"])
        self.assertIn(STAFF_DIRECTION, referee_exchange.prompt({"test": True}))
        self.assertIn(GM_DIRECTION, concern_exchange.prompt({"test": True}))

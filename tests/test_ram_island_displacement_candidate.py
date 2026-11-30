"""Review-only Ram Island displacement slice; not playable admission."""
import copy
import json
import unittest
from pathlib import Path
from unittest.mock import patch
from age_runtime.mythos import mythos

PATH = Path(__file__).resolve().parents[1] / "docs/candidates/ram-island-displacement.json"

class RamIslandDisplacementTests(unittest.TestCase):
    def setUp(self):
        draft = json.loads(PATH.read_text())
        self.story = draft["story"]["story_config"]
        self.rules = draft["rules"]
        self.sid = "ram-island-displacement-review-only"

    def load(self, sid):
        self.assertEqual(sid, self.sid)
        return copy.deepcopy(self.story), copy.deepcopy(self.rules)

    def test_independent_records_and_optional_inquiry(self):
        with patch.object(mythos, "load", self.load):
            start = mythos.initial(self.sid, 17)
            early = mythos.step(start, "depart")
            self.assertEqual(early["ending"]["reason"], "depart")
            self.assertFalse(early["ending"]["register_discrepancy"])
            self.assertFalse(early["ending"]["displacement_hypothesis"])
            self.assertFalse(mythos.view(early)["choices"])
            mythos.verify(early)
            state = mythos.step(start, "talk_matteo")
            state = mythos.step(state, "compare_light")
            state = mythos.step(state, "meet_keeper")
            state = mythos.step(state, "compare_letter")
            state = mythos.step(state, "request_register")
            self.assertIn("register_discrepancy", state["flags"])
            self.assertNotIn("displacement_hypothesis", state["flags"])
            state = mythos.step(state, "depart")
            self.assertTrue(state["ending"]["light_discrepancy"])
            self.assertTrue(state["ending"]["keeper_discrepancy"])
            self.assertTrue(state["ending"]["register_discrepancy"])
            self.assertFalse(mythos.view(state)["choices"])
            mythos.verify(state)

    def test_local_portrayal_private_and_no_legacy_progression(self):
        with patch.object(mythos, "load", self.load):
            state = mythos.initial(self.sid, 17)
            before = copy.deepcopy(state)
            packet = mythos.gm_context(state, compact=True)
            participants = {p["id"]:p for p in packet["referee"]["participants"]}
            self.assertIn("speech", participants["matteo"]["portrayal"])
            self.assertNotIn("keeper", participants)
            self.assertNotIn("portrayal", json.dumps(mythos.view(state)))
            self.assertNotIn("progression", self.rules)
            self.assertEqual(state, before)
            mythos.verify(state)

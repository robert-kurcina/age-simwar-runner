"""Unregistered authored candidate: structural review, not admission."""
import copy
import json
import unittest
from pathlib import Path
from unittest.mock import patch

from age_runtime.mythos import mythos, spatial

PATH = Path(__file__).resolve().parents[1] / "docs/candidates/last-dry-road-configuration.json"


class LastDryRoadCandidateTests(unittest.TestCase):
    def setUp(self):
        draft = json.loads(PATH.read_text())
        self.story = draft["story"]["story_config"]
        self.rules = draft["rules"]
        self.sid = "last-dry-road-review-only"

    def load(self, sid):
        self.assertEqual(sid, self.sid)
        return copy.deepcopy(self.story), copy.deepcopy(self.rules)

    def test_route_loss_and_dry_alternative(self):
        config = self.rules["spatial"]
        spatial.validate(config, self.rules["locations"])
        before = spatial.route(config, "Workers' Row", "Station Yard",
                               self.rules["start"], [])
        after = spatial.route(config, "Workers' Row", "Station Yard",
                              self.rules["start"], ["low_route_closed"])
        self.assertEqual(before["seconds"], 600)
        self.assertEqual(after["nodes"], ["Workers' Row", "High Road Refuge", "Station Yard"])
        self.assertEqual(after["seconds"], 3600)

    def test_native_profiles_and_independent_arrival(self):
        with patch.object(mythos, "load", self.load):
            state = mythos.initial(self.sid, 17)
            self.assertEqual(state["dxd"]["concerns"]["min_stress"], 2)
            for npc, floor in (("foreperson", 2), ("assistant", 1), ("resident", 2)):
                self.assertEqual(state["npcs"][npc]["concerns"]["min_stress"], floor)
            state = mythos.step(state, "ask_edith")
            # Edith's own stated objective, not automatic agreement or rescue.
            request = {"npc_travel": {"npc": "resident", "destination": "High Road Refuge",
                        "basis": "Edith independently decides to seek high ground."}}
            traveling = mythos.establish_step(state, request)
            self.assertEqual(traveling["npcs"]["resident"]["location"], "Workers' Row")
            self.assertEqual(traveling["npc_travel"][-1]["status"], "traveling")
            self.assertNotIn("edith_arrival_confirmed", traveling["flags"])
            after = mythos.step(traveling, "move:High Road Refuge")
            self.assertEqual(after["npc_travel"][-1]["status"], "completed")
            self.assertEqual(after["npcs"]["resident"]["location"], "High Road Refuge")
            self.assertNotIn("edith_arrival_confirmed", after["flags"])
            confirmed = mythos.step(after, "confirm_edith_arrival")
            self.assertIn("edith_arrival_confirmed", confirmed["flags"])
            self.assertNotIn("household_departure_agreed", confirmed["flags"])
            mythos.verify(confirmed)

import copy
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch
from age_runtime.core import dxd_conditions, dxd_magic_effects
from age_runtime.mythos import native_dispel


class DispelPilotTests(unittest.TestCase):
    def setUp(self):
        attrs = dict.fromkeys(("CCA","RCA","REF","INT","KNO","PRE","POW","STR","FOR","MOV","SIZ","ZED"), 7)
        self.rules = {"native_magic": True, "locations": ["chamber"], "end": "0286-01-01T12:10:00",
                      "native_dispel": {"invocation_seconds": 3, "targets": {"glow": {
                          "location": "chamber", "spell": "Light", "level": 1, "mana": 1,
                          "start": "0286-01-01T11:59:00", "expires": "0286-01-01T12:05:00",
                          "requires_flags": ["observed"], "excludes_flags": ["blocked"], "removed_flag": "glow_removed"}}}}
        self.state = {"ending": None, "time": "0286-01-01T12:00:00", "location": "chamber",
                      "flags": ["observed"], "dxd": {"activity": {"status": "awake"},
                      "traits": {"v-Zedsurge": 4}, "concerns": dxd_conditions.initial(attrs),
                      "magic": {"living": {"maximum": 14, "current": 14}, "rads": 0, "nonuse_seconds": 0}},
                      "character_profiles": {"pc": {"utilities": {"spells": [
                          {"name": "Dispel Magic", "level": 1, "ap": 3}]}}}}

    def advance(self, state, rules, seconds, mode, **kw):
        state["time"] = (datetime.fromisoformat(state["time"]) + timedelta(seconds=seconds)).isoformat()

    def test_removal_and_no_repeat(self):
        native_dispel.validate(self.rules)
        with patch.object(native_dispel.dxd_hitpoints, "incapacitated", return_value=False), patch.object(native_dispel.fear_behavior, "constrained", return_value=False):
            entry = native_dispel.execute(self.state, self.rules, {"kind":"dispel_magic","target":"glow"}, self.advance)
            self.assertTrue(entry["completed"])
            self.assertIn("glow_removed", self.state["flags"])
            self.assertEqual(self.state["dxd"]["magic"]["living"]["current"], 12)
            self.assertEqual(self.state["dxd"]["magic"]["rads"], 2)
            self.assertEqual(dxd_magic_effects.active_effects([entry["removed"]], self.state["time"]), [])
            self.assertEqual(entry["removed"]["expires"], "0286-01-01T12:05:00")
            before = copy.deepcopy(self.state)
            with self.assertRaises(ValueError):
                native_dispel.execute(self.state, self.rules, {"kind":"dispel_magic","target":"glow"}, self.advance)
            self.assertEqual(self.state, before)

    def test_interruption_and_unavailable(self):
        with patch.object(native_dispel.dxd_hitpoints, "incapacitated", return_value=False), patch.object(native_dispel.fear_behavior, "constrained", return_value=False):
            self.state["flags"].append("blocked")
            self.assertFalse(native_dispel.available(self.state, self.rules, "glow"))
            self.state["flags"].remove("blocked")
            entry = native_dispel.execute(self.state, self.rules, {"kind":"dispel_magic","target":"glow"}, lambda *a, **k: "event")
            self.assertFalse(entry["completed"])
            self.assertNotIn("glow_removed", self.state["flags"])
            self.assertEqual(self.state["dxd"]["magic"]["living"]["current"], 12)

    def test_sustain_and_cost(self):
        self.assertEqual(dxd_magic_effects.dispel_quote(target_level=2, target_mana=3)["total"], 5)
        with self.assertRaises(ValueError):
            dxd_magic_effects.dispel_quote(target_level=1, target_mana=1, sustained=True)

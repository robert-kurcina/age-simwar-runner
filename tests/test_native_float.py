import copy
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch
from age_runtime.core import dxd_conditions
from age_runtime.mythos import native_float


class FloatPilotTests(unittest.TestCase):
    def setUp(self):
        a = dict.fromkeys(("CCA","RCA","REF","INT","KNO","PRE","POW","STR","FOR","MOV","SIZ","ZED"), 7)
        a["SIZ"] = 12
        self.rules = {"native_magic": True, "spatial": {"nodes": {"floor": {}, "ledge": {}}},
                      "end": "0286-01-01T12:10:00",
                      "native_float": {"invocation_seconds": 2, "routes": {
                          "ledge": {"from": "floor", "to": "ledge", "feet": 20,
                                    "requires_flags": ["clear"], "excludes_flags": ["blocked"]}}}}
        self.state = {"turn": 1, "ending": None, "time": "0286-01-01T12:00:00",
                      "location": "floor", "flags": ["clear"], "transitions": [],
                      "dxd": {"attributes": a, "activity": {"status": "awake"},
                              "concerns": dxd_conditions.initial(a),
                              "magic": {"living": {"maximum": 14, "current": 14}, "rads": 0, "nonuse_seconds": 0}},
                      "character_profiles": {"pc": {"utilities": {"spells": [
                          {"name": "Float", "level": 1, "ap": 2}]}}}}

    def advance(self, state, rules, seconds, mode, **kw):
        state["time"] = (datetime.fromisoformat(state["time"]) + timedelta(seconds=seconds)).isoformat()

    def test_success_and_cost(self):
        native_float.validate(self.rules)
        with patch.object(native_float.dxd_hitpoints, "incapacitated", return_value=False), patch.object(native_float.fear_behavior, "constrained", return_value=False):
            entry = native_float.execute(self.state, self.rules, {"kind":"float_crossing","route":"ledge"}, self.advance)
            self.assertTrue(entry["completed"])
            self.assertEqual(self.state["location"], "ledge")
            self.assertEqual(self.state["time"], "0286-01-01T12:00:22")
            self.assertEqual(self.state["dxd"]["magic"]["living"]["current"], 13)
            self.assertEqual(self.state["transitions"][0]["seconds"], 20)

    def test_blocked_and_interrupted(self):
        with patch.object(native_float.dxd_hitpoints, "incapacitated", return_value=False), patch.object(native_float.fear_behavior, "constrained", return_value=False):
            self.state["flags"].append("blocked")
            before = copy.deepcopy(self.state)
            with self.assertRaises(ValueError):
                native_float.execute(self.state, self.rules, {"kind":"float_crossing","route":"ledge"}, self.advance)
            self.assertEqual(self.state, before)
            self.state["flags"].remove("blocked")
            def interrupted(state, rules, seconds, mode, **kw):
                self.advance(state, rules, seconds if mode == "active" else 1, mode)
                return "event" if mode == "travel" else None
            result = native_float.execute(self.state, self.rules, {"kind":"float_crossing","route":"ledge"}, interrupted)
            self.assertFalse(result["completed"])
            self.assertEqual(self.state["location"], "floor")
            self.assertEqual(self.state["transitions"], [])
            self.assertEqual(self.state["dxd"]["magic"]["living"]["current"], 13)

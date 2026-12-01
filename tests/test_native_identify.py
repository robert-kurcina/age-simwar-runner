import copy
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch
from age_runtime.core import dxd_conditions
from age_runtime.mythos import native_identify


class IdentifyPilotTests(unittest.TestCase):
    def setUp(self):
        self.rules = {"native_magic": True, "narrative_establishment": True,
                      "narrative_custody": True, "consequential_objects": True,
                      "end": "0286-01-01T12:10:00",
                      "native_identify": {"invocation_seconds": 2,
                                          "objects": {"obj:test": {"composition": "glass", "imbuements": "Radiance"}}}}
        a = dict.fromkeys(("CCA", "RCA", "REF", "INT", "KNO", "PRE", "POW", "STR", "FOR", "MOV", "SIZ", "ZED"), 7)
        self.state = {"ending": None, "time": "0286-01-01T12:00:00",
                      "dxd": {"activity": {"status": "awake"}, "concerns": dxd_conditions.initial(a),
                              "magic": {"living": {"maximum": 14, "current": 14}, "rads": 0, "nonuse_seconds": 0}},
                      "character_profiles": {"pc": {"utilities": {"spells": [{"name": "Identify", "level": 1, "ap": 2}]}}}}
        self.object = {"id": "obj:test", "kind": "object", "custodian": "pc", "lifecycle": "intact"}

    def advance(self, state, rules, seconds, mode, **kwargs):
        state["time"] = (datetime.fromisoformat(state["time"]) + timedelta(seconds=seconds)).isoformat()

    def test_identification_cost_time_and_visibility(self):
        native_identify.validate(self.rules)
        with patch.object(native_identify.establishment, "local_entities", return_value={"obj:test": self.object}), patch.object(native_identify.fear_behavior, "constrained", return_value=False), patch.object(native_identify.dxd_hitpoints, "incapacitated", return_value=False):
            self.assertEqual(native_identify.public_projection(self.state), [])
            entry = native_identify.execute(self.state, self.rules, {"kind": "identify_magic", "object": "obj:test"}, self.advance)
            self.assertTrue(entry["completed"])
            self.assertEqual(self.state["time"], "0286-01-01T12:00:12")
            self.assertEqual(self.state["dxd"]["magic"]["living"]["current"], 13)
            self.assertEqual(self.state["dxd"]["magic"]["rads"], 1)
            self.assertEqual(self.state["dxd"]["concerns"]["fatigue"], 1)
            self.assertEqual(native_identify.public_projection(self.state)[0]["facts"]["composition"], "glass")
            before = copy.deepcopy(self.state)
            with self.assertRaises(ValueError):
                native_identify.execute(self.state, self.rules, {"kind": "identify_magic", "object": "obj:test"}, self.advance)
            self.assertEqual(self.state, before)

    def test_interruption_and_custody(self):
        with patch.object(native_identify.establishment, "local_entities", return_value={"obj:test": self.object}), patch.object(native_identify.fear_behavior, "constrained", return_value=False), patch.object(native_identify.dxd_hitpoints, "incapacitated", return_value=False):
            self.object["custodian"] = "npc"
            with self.assertRaises(ValueError):
                native_identify.execute(self.state, self.rules, {"kind": "identify_magic", "object": "obj:test"}, self.advance)
            self.object["custodian"] = "pc"
            entry = native_identify.execute(self.state, self.rules, {"kind": "identify_magic", "object": "obj:test"}, lambda *a, **k: "event")
            self.assertFalse(entry["completed"])
            self.assertEqual(native_identify.public_projection(self.state), [])
            self.assertEqual(self.state["dxd"]["magic"]["living"]["current"], 13)

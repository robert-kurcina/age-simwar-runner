"""Prospective original Fear! trial: native readiness, fact scope, pressure, replay.

Not an adaptive playthrough. Fixed checks isolate the scenario's opening
bindings and actual native Stress/physical readiness.
"""
import unittest
from age_runtime.mythos import admission, mythos, events
from age_runtime.core import dxd_conditions

SID = "second-whistle-dxd-trial"


class SecondWhistleTests(unittest.TestCase):
    def test_opening_and_replay(self):
        story, rules = mythos.load(SID)
        admission.validate_native_baseline(rules)
        state = mythos.initial(SID, 42)
        self.assertEqual(state["location"], "Maintenance Gallery")
        self.assertEqual(state["relationships"], {"helen": 3, "merritt": 1, "voss": -2, "vale": 0})
        self.assertEqual(set(state["npcs"]), {"helen", "merritt", "voss", "vale"})
        self.assertEqual(state["npcs"]["helen"]["location"], "Lower Platform")
        self.assertGreater(state["dxd"]["hitpoints"]["capacity"], 0)
        self.assertGreater(state["dxd"]["injury"]["capacity"], 0)
        self.assertIn("Eddie is standing beside you.", rules["opening"])
        self.assertEqual(rules["pivoton_experience"], "unrestrained_v1")
        self.assertEqual(rules["dxd"]["body_profiles"]["pc"]["property_rules"], "human-2026-12-02")
        mythos.verify(state)

    def test_native_stress_is_not_fear(self):
        state = mythos.initial(SID, 42)
        state = mythos.establish_step(state, {"gm_fact": {
            "id": "fact:fixture_revelation", "location": state["location"],
            "known_by": ["pc"], "description": "Controlled, established unsettling discovery.",
            "basis": "Regression fixture, not an actual opening Revelation."}})
        result = mythos.narrative_step(state, {
            "kind": "native_adjudication", "fact": "fact:fixture_revelation",
            "basis": "Controlled native Stress exposure", "stakes": "Psychological duress",
            "seconds": 1, "resolution": "certain", "exposure": {"concerns": {"stress": 20}}})
        self.assertEqual(result["dxd"]["concerns"]["stress"], 20)
        self.assertEqual(result["dxd"]["morale"]["fear"], 0)
        self.assertGreaterEqual(dxd_conditions.degrees(result["dxd"]["concerns"])["stress"], 1)
        self.assertEqual(result["dxd"]["injury"]["injury"], 0)
        mythos.verify(result)

    def test_vibration_dependent_pressure(self):
        state = mythos.initial(SID, 42)
        result = mythos.step(state, "arrange_shutdown")
        self.assertIn("machinery_isolated", result["flags"])
        result = mythos.step(result, "wait:10")
        self.assertNotIn("lower_access_lost", result["flags"])
        mythos.verify(result)
        alternative = mythos.step(state, "wait:10")
        self.assertIn("lower_access_lost", alternative["flags"])
        self.assertEqual(alternative["dxd"]["injury"]["injury"], 0)
        mythos.verify(alternative)

import copy
import unittest

from age_runtime.core import dxd_fall, dxd_injury
from age_runtime.mythos import mythos

SID = "boothbay-integrated-s36-dxd-cumulative"


def fall(index=0, attentive=True):
    return {"height_index": index, "attentive": attentive, "unarmored_hard_ground": True}


class FallTests(unittest.TestCase):
    def test_damage_allocation_and_mitigation(self):
        pc = mythos.initial(SID, 42)["dxd"]
        original = copy.deepcopy(pc)
        a = dxd_fall.calculate(pc, fall(), "fall")
        b = dxd_fall.calculate(pc, fall(attentive=False), "fall")
        self.assertEqual(a["momentum"], 12)
        self.assertEqual(a["damage"], 12 + a["die"])
        self.assertEqual(a["effective_hitpoints"], 7)
        self.assertEqual(a["bodypoint_loss"], a["damage"] - 7 + 1)
        self.assertEqual(b["bodypoint_loss"], a["bodypoint_loss"] + 7)
        self.assertEqual(pc, original)
        pc["hitpoints"]["current"] = 10
        self.assertEqual(dxd_fall.calculate(pc, fall(), "fall")["effective_hitpoints"], 3)
        pc["attributes"]["FOR"] = 11
        self.assertEqual(dxd_fall.calculate(pc, fall(), "fall")["bodypoint_loss"], a["damage"] - 3 + 1 - 2)
        self.assertEqual(dxd_fall.calculate(pc, fall(-9), "fall")["damage"], 0)

    def test_native_commit_and_replay(self):
        state = mythos.initial(SID, 42)
        state = mythos.establish_step(state, {"gm_fact": {"id": "fact:fall", "description": "A fall onto hard ground.",
            "basis": "Reviewed fixture", "location": state["location"], "known_by": ["pc"]}})
        before = copy.deepcopy(state)
        req = {"kind": "native_adjudication", "fact": "fact:fall", "basis": "Reviewed net fall height",
               "stakes": "A physical impact", "seconds": 1, "resolution": "certain", "exposure": {"fall": fall()}}
        result = mythos.narrative_step(state, req)
        receipt = result["last_result"]["fall"]
        self.assertEqual(state, before)
        self.assertEqual(result["dxd"]["hitpoints"]["current"], 14 - receipt["hitpoint_loss"])
        self.assertEqual(result["dxd"]["injury"]["injury"], receipt["bodypoint_loss"])
        self.assertTrue(receipt["stun_alert_unresolved"])
        self.assertEqual(result["dxd"]["concerns"]["weariness"], 1)
        mythos.verify(result)
        for bad in ({"fall": fall(), "injury": 1}, {"fall": fall(14)}, {"fall": {**fall(), "unarmored_hard_ground": False}}):
            with self.assertRaises(ValueError):
                mythos.narrative_step(state, {**req, "exposure": bad})
        legacy = mythos.initial("boothbay-integrated-s36-extended", 42)
        with self.assertRaises(ValueError):
            dxd_fall.calculate(legacy["dxd"], fall(), "fall")

    def test_cumulative_damage_and_actual_zero_hp_stun(self):
        pc = mythos.initial(SID, 42)["dxd"]
        pc["hitpoints"]["current"] = 0
        receipt = dxd_fall.apply(pc, fall(-8), "fixture")
        self.assertTrue(receipt["stun_alert_due"])
        self.assertIn("stun_alert", receipt)
        self.assertEqual(dxd_injury.projection(pc["injury"])["bodypoints"], 12 - receipt["bodypoint_loss"])

    def test_avoidance_success_does_not_roll_damage(self):
        outcomes = set()
        for seed in range(1, 25):
            state = mythos.initial(SID, seed)
            state = mythos.establish_step(state, {"gm_fact": {"id": "fact:traverse", "description": "A risky crossing.",
                "basis": "Reviewed fixture", "location": state["location"], "known_by": ["pc"]}})
            req = {"kind": "native_adjudication", "fact": "fact:traverse", "basis": "Accepted crossing",
                   "stakes": "Fall on failure", "seconds": 1, "resolution": "test",
                   "test": {"attribute": "REF", "tn": 7, "significance": "important", "decision": True},
                   "dice": {"favor": 0, "drama": 0}, "on_failure": {"fall": fall(-4)}}
            result = mythos.narrative_step(state, req)
            passed = result["last_result"]["success"]
            outcomes.add(passed)
            self.assertEqual("fall" in result["last_result"], not passed)
            if passed:
                self.assertEqual(result["dxd"]["injury"], state["dxd"]["injury"])
            mythos.verify(result)
            if len(outcomes) == 2:
                break
        self.assertEqual(outcomes, {True, False})

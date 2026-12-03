"""Reviewed fall Alert, not a full tactical Delay simulator."""
import copy
import unittest
from age_runtime.core import dxd_fall, dxd_hitpoints as hp, dxd_conditions
from age_runtime.mythos import mythos

SID = "boothbay-integrated-s36-dxd-cumulative"


def fall(seed, **spec):
    state = mythos.initial(SID, seed)
    state = mythos.establish_step(state, {"gm_fact": {"id": "fact:fall",
        "description": "An actual fall onto hard ground.", "basis": "Controlled fixture",
        "location": state["location"], "known_by": ["pc"]}})
    request = {"kind": "native_adjudication", "fact": "fact:fall", "basis": "Reviewed impact",
        "stakes": "Physical consequences", "seconds": 1, "resolution": "certain",
        "exposure": {"fall": {"height_index": 0, "attentive": True,
            "unarmored_hard_ground": True, **spec}}}
    before = copy.deepcopy(state)
    result = mythos.narrative_step(state, request)
    assert state == before
    mythos.verify(result)
    return result


class FallStunAlertTests(unittest.TestCase):
    def test_actual_positive_hp_can_be_unconscious(self):
        state = fall(2, stun_alert_v1=True)
        pc = state["dxd"]
        receipt = state["last_result"]["fall"]
        self.assertEqual(pc["hitpoints"]["current"], 7)
        self.assertEqual(receipt["bodypoint_loss"], 10)
        self.assertFalse(receipt["stun_alert"]["passed"])
        self.assertEqual(len(receipt["stun_alert"]["active"]["dice"]), 3)
        self.assertTrue(hp.incapacitated(pc))
        self.assertEqual([a["id"] for a in mythos.view(state)["choices"]], ["await_assistance"])
        with self.assertRaises(ValueError):
            mythos.step(state, "observe")
        result = mythos.step(state, "await_assistance")
        mythos.verify(result)
        self.assertEqual(result["dxd"]["hitpoints"]["current"], 7)

    def test_pass_pending_and_recovery(self):
        state = fall(1, stun_alert_v1=True)
        pc = state["dxd"]
        self.assertTrue(state["last_result"]["fall"]["stun_alert"]["passed"])
        self.assertFalse(hp.incapacitated(pc))
        self.assertEqual(hp.projection(pc["hitpoints"])["stun_alert_pending"],
                         {"checks": 1, "next_check_seconds": 60})
        a = copy.deepcopy(pc)
        self.assertFalse(hp.advance_stun(a, 59))
        self.assertEqual(hp.stun_boundary(a), 1)
        failed = hp.advance_stun(a, 1)
        self.assertEqual(failed, not a["hitpoints"]["last_stun_check"]["passed"])
        self.assertEqual(a["hitpoints"]["current"], 7)
        self.assertEqual(hp.advance(pc, 9, restful=True), 0)
        self.assertTrue(pc["hitpoints"]["stun_pending"])
        self.assertEqual(hp.advance(pc, 1, restful=True), 6)
        self.assertNotIn("stun_pending", pc["hitpoints"])

    def test_legacy_and_no_damage_control(self):
        old = fall(2)
        self.assertTrue(old["last_result"]["fall"]["stun_alert_unresolved"])
        self.assertFalse(hp.incapacitated(old["dxd"]))
        zero = fall(2, height_index=-9, stun_alert_v1=True)
        self.assertEqual(zero["last_result"]["fall"]["damage"], 0)
        self.assertNotIn("stun_alert", zero["last_result"]["fall"])
        with self.assertRaises(ValueError):
            fall(2, stun_alert_v1=False)

    def test_stress_and_full_hp_recovery(self):
        # Projection-level fixture: distracted impact can leave all ordinary HP.
        pc = mythos.initial(SID, 42)["dxd"]
        dxd_conditions.add(pc["concerns"], stress=22, fatigue=10)
        for seed in range(1, 40):
            actor = copy.deepcopy(pc)
            receipt = dxd_fall.apply(actor, {"height_index": -8, "attentive": False,
                "unarmored_hard_ground": True, "stun_alert_v1": True}, str(seed))
            alert = receipt["stun_alert"]
            self.assertGreaterEqual(len(alert["active"]["dice"]), 5)
            self.assertEqual(actor["hitpoints"]["current"], 14)
            if alert["passed"]:
                self.assertEqual(hp.advance(actor, 10, restful=True), 0)
                self.assertNotIn("stun_pending", actor["hitpoints"])
                break
        else:
            self.fail("No deterministic passing Alert control found")

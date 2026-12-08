"""Source-pinned single-accident Medic application; synthetic diagnostic states."""
import copy
import unittest
from unittest.mock import patch

from age_runtime.core import dxd_injury
from age_runtime.mythos import medical, mythos

SID = "the-unflooded-dxd-selective-medic"
REQ = {"medical_treatment": {"npc": "iris", "fact": "fact:clinic_consent", "basis": "Actual accepted care."}}


class ReviewedMedicTests(unittest.TestCase):
    def patient(self, seed=43):
        # Deliberate synthetic injury/incident fixture; real retained gameplay
        # is independently replayed in the EA.1b continuation evidence.
        s = mythos.initial(SID, seed)
        s["location"] = s["npcs"]["iris"]["location"] = "County Clinic"
        dxd_injury.apply(s["dxd"]["injury"], 12)
        s["dxd"]["hitpoints"]["current"] = 8
        s["dxd"]["tests"].append({"action": "native:fact:ledge_contest", "result": {"passed": False}})
        s["history"].append({"narrative": {"kind": "native_adjudication", "fact": "fact:ledge_contest",
                                                  "on_failure": {"fall": {"height_index": 4}}}})
        return mythos.establish_step(s, {"gm_fact": {"id": "fact:clinic_consent", "location": "County Clinic",
            "description": "The physician offers treatment and Daniel accepts.", "basis": "Actual care and supply.",
            "known_by": ["iris", "pc"]}})

    def test_profile_preserves_old_source_and_initial_conditions(self):
        old = mythos.initial("the-unflooded-dxd-selective", 43)
        new = mythos.initial(SID, 43)
        self.assertNotEqual(old["source"], new["source"])
        self.assertNotIn("medical_supplies", old)
        self.assertEqual(new["medical_supplies"], {"iris": 1})
        self.assertEqual(new["dxd"], old["dxd"])
        self.assertEqual(new["npcs"], old["npcs"])
        self.assertNotIn("medical_treatment", mythos.load(old["scenario"])[1])
        mythos.verify(old)
        mythos.verify(new)
        for compact in (False, True):
            packet = mythos.gm_context(new, compact=compact)
            self.assertIn("medical_treatment", packet["referee"])
            self.assertIn("active combat", packet["referee"]["dramatic_guidance"]["pivoton"])
            self.assertNotIn("medical_treatment", packet["player_surface"])

    def test_treatment_success_requires_completed_work(self):
        s = self.patient()
        before = copy.deepcopy(s)
        scheduled = mythos.establish_step(s, REQ)
        self.assertEqual(s, before)
        self.assertEqual(scheduled["dxd"]["injury"]["injury"], 12)
        self.assertEqual(scheduled["medical_supplies"]["iris"], 0)
        with self.assertRaises(ValueError):
            mythos.establish_step(scheduled, REQ)
        result = mythos.step(scheduled, "wait:10")
        event = result["timed_detail_events"][-1]
        self.assertEqual(event["status"], "completed")
        self.assertEqual(event["work_seconds"], 600)
        self.assertTrue(event["test"]["result"]["passed"])
        self.assertEqual(event["test"]["inputs"], {"dm": 7, "bonus": 0, "penalty": 0, "tn": 13})
        self.assertEqual(event["bodypoints_restored"], 4)
        self.assertEqual(result["dxd"]["injury"]["injury"], 8)
        self.assertEqual(result["dxd"]["hitpoints"]["current"], 16)
        self.assertEqual(event["hitpoints_restored"], 0)  # ordinary rest already filled pool
        self.assertEqual(result["dxd"]["tests"], before["dxd"]["tests"])
        with self.assertRaises(ValueError):
            mythos.establish_step(result, REQ)

    def test_failure_preserves_injury_and_single_application(self):
        # Explicit forced failure is a test fixture, not a gameplay reroll.
        s = mythos.establish_step(self.patient(), REQ)
        with patch("age_runtime.core.dxd.test", return_value={"passed": False}):
            result = mythos.step(s, "wait:10")
        event = result["timed_detail_events"][-1]
        self.assertEqual(event["status"], "completed")
        self.assertFalse(event["test"]["result"]["passed"])
        self.assertEqual(event["bodypoints_restored"], 0)
        self.assertEqual(result["dxd"]["injury"]["injury"], 12)
        self.assertEqual(result["medical_supplies"]["iris"], 0)
        with self.assertRaises(ValueError):
            mythos.establish_step(result, REQ)

    def test_invalid_scope_and_interrupted_care(self):
        s = self.patient()
        for mutate in (lambda v: v["dxd"]["tests"].clear(),
                       lambda v: v["dxd"]["injury"].update(injury=11),
                       lambda v: v["npcs"]["iris"].update(location="High Mercy Square"),
                       lambda v: v["npcs"]["iris"]["activity"].update(status="asleep"),
                       lambda v: v["npcs"]["iris"]["morale"].update(fear=2),
                       lambda v: v["gm_facts"][-1].update(known_by=["pc"]),
                       lambda v: v["medical_supplies"].update(iris=0)):
            blocked = copy.deepcopy(s)
            mutate(blocked)
            before = copy.deepcopy(blocked)
            with self.assertRaises(ValueError):
                mythos.establish_step(blocked, REQ)
            self.assertEqual(blocked, before)
        with self.assertRaises(ValueError):
            mythos.establish_step(s, {"medical_bandage": {"npc": "iris", "basis": "Ordinary bandage."}})
        scheduled = mythos.establish_step(s, REQ)
        _, rules = mythos.load(SID)
        medical.interrupt_unavailable(scheduled, rules, mythos.npc_available, moving=True)
        self.assertEqual(scheduled["timed_detail_events"][-1]["status"], "interrupted")
        self.assertEqual(scheduled["dxd"]["injury"]["injury"], 12)
        self.assertEqual(scheduled["medical_supplies"]["iris"], 0)

    def test_superseded_consent_cannot_restore_bodypoints(self):
        scheduled = mythos.establish_step(self.patient(), REQ)
        stopped = mythos.establish_step(scheduled, {"gm_fact": {
            "id": "fact:clinic_refusal", "location": "County Clinic",
            "description": "Daniel withdraws consent.", "basis": "Actual refusal.",
            "known_by": ["pc", "iris"], "supersedes": "fact:clinic_consent"}})
        result = mythos.step(stopped, "wait:10")
        self.assertEqual(result["timed_detail_events"][-1]["status"], "prerequisite_unmet")
        self.assertEqual(result["dxd"]["injury"]["injury"], 12)

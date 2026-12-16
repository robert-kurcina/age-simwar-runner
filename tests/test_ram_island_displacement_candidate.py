"""Review-only Ram Island displacement slice; not playable admission."""
import copy
import json
import unittest
from pathlib import Path
from unittest.mock import patch
from age_runtime.mythos import mythos

PATH = Path(__file__).resolve().parents[1] / "narrative/candidates/ram-island-displacement.json"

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

    def test_maritime_prevention_and_grounding_assistance(self):
        with patch.object(mythos, "load", self.load):
            for seed in range(1, 41):
                start = mythos.initial(self.sid, seed)
                state = mythos.step(start, "meet_keeper")
                state = mythos.step(state, "move:Lighthouse")
                # 08:25; 09:05 after waiting.
                state = mythos.step(state, "wait:30")
                state = mythos.step(state, "wait:10")
                state = mythos.step(state, "observe_tender")
                common = state
                state = mythos.step(state, "ask_ward_warning")
                self.assertIn("warning_authorized", state["flags"])
                state = mythos.step(state, "display_tender_warning")
                if "tender_warning_displayed" in state["flags"]:
                    break
            else:
                self.fail("no timely successful warning in bounded seed search")
            self.assertNotIn("tender_diverted", state["flags"])
            self.assertNotIn("tender_grounded", state["flags"])
            state = mythos.step(state, "wait:60")
            self.assertIn("tender_diverted", state["flags"])
            self.assertNotIn("tender_grounded", state["flags"])
            state = mythos.step(state, "confirm_tender_diversion")
            self.assertIn("diversion_observed", state["flags"])
            self.assertNotIn("displacement_hypothesis", state["flags"])
            safe = mythos.step(state, "depart")
            self.assertTrue(safe["ending"]["diversion_observed"])
            mythos.verify(safe)

            # Same opening, no intervention. Grounding is independent of PC.
            late = mythos.step(common, "move:Harbor Office")
            late = mythos.step(late, "wait:60")
            self.assertIn("tender_grounded", late["flags"])
            self.assertNotIn("tender_diverted", late["flags"])
            self.assertNotIn("grounding_observed", late["flags"])
            self.assertFalse(any("tender stops at the shoal" in x for x in late["observations"]))
            late = mythos.step(late, "inspect_grounded_tender")
            late = mythos.step(late, "request_tender_assistance")
            self.assertNotIn("assistance_received", late["flags"])
            late = mythos.step(late, "wait:30")
            self.assertIn("assistance_received", late["flags"])
            late = mythos.step(late, "confirm_assistance_receipt")
            late = mythos.step(late, "depart")
            self.assertTrue(late["ending"]["grounding_observed"])
            self.assertTrue(late["ending"]["assistance_receipt_confirmed"])
            self.assertFalse(late["ending"]["diversion_observed"])
            self.assertFalse(mythos.view(late)["choices"])
            mythos.verify(late)

    def test_household_reply_is_not_automatic_family_knowledge(self):
        with patch.object(mythos, "load", self.load):
            for seed in range(1, 41):
                state = mythos.initial(self.sid, seed)
                state = mythos.step(state, "talk_matteo")
                state = mythos.step(state, "ask_matteo_household")
                state = mythos.step(state, "arrange_matteo_contact")
                if "contact_arranged" in state["flags"]:
                    break
            else:
                self.fail("no voluntary joint inquiry in bounded seed search")
            state = mythos.step(state, "submit_household_inquiry")
            self.assertNotIn("household_reply_received", state["flags"])
            state = mythos.step(state, "move:Landing")
            state = mythos.step(state, "wait:60")
            self.assertIn("household_reply_received", state["flags"])
            self.assertNotIn("household_reply_read", state["flags"])
            self.assertFalse(any("reply to the address inquiry reaches" in x for x in state["observations"]))
            before = copy.deepcopy(state)
            state = mythos.establish_step(state, {"npc_travel": {
                "npc": "matteo", "destination": "Harbor Office",
                "basis": "Matteo independently decides to inquire at the harbor office."}})
            self.assertEqual(state["npcs"]["matteo"]["location"], "Landing")
            self.assertEqual(state["npc_travel"][-1]["status"], "traveling")
            state = mythos.step(state, "read_household_reply")
            self.assertEqual(state["npcs"]["matteo"]["location"], "Harbor Office")
            self.assertEqual(state["npc_travel"][-1]["status"], "completed")
            self.assertNotIn("matteo_reply_shared", state["flags"])
            self.assertIn("household_reply_read", state["flags"])
            state = mythos.step(state, "share_household_reply_office")
            self.assertIn("matteo_reply_shared", state["flags"])
            state = mythos.step(state, "record_displaced_account")
            state = mythos.step(state, "depart")
            self.assertTrue(state["ending"]["matteo_reply_shared"])
            self.assertTrue(state["ending"]["account_recorded"])
            self.assertFalse(state["ending"]["displacement_hypothesis"])
            mythos.verify(state)
            # Same received reply, no travel, no reading or sharing.
            alternate = mythos.step(before, "depart")
            self.assertEqual(alternate["npcs"]["matteo"]["location"], "Landing")
            self.assertFalse(alternate["ending"]["household_reply_read"])
            self.assertFalse(alternate["ending"]["matteo_reply_shared"])
            mythos.verify(alternate)

    def test_ward_personal_history_is_optional_and_not_origin_proof(self):
        with patch.object(mythos, "load", self.load):
            state = mythos.initial(self.sid, 17)
            state = mythos.step(state, "meet_keeper")
            state = mythos.step(state, "compare_letter")
            self.assertNotIn("ward_personal_account", state["flags"])
            before = copy.deepcopy(state)
            state = mythos.step(state, "ask_ward_personal_history")
            self.assertIn("ward_personal_account", state["flags"])
            self.assertNotIn("displacement_hypothesis", state["flags"])
            self.assertEqual(state["relationships"], before["relationships"])
            self.assertNotIn("shelter_agreed", state["flags"])
            ending = mythos.step(state, "depart")
            self.assertTrue(ending["ending"]["ward_personal_account"])
            self.assertFalse(ending["ending"]["displacement_hypothesis"])
            mythos.verify(ending)
            alternative = mythos.step(before, "depart")
            self.assertFalse(alternative["ending"]["ward_personal_account"])
            mythos.verify(alternative)

    def test_native_skill_bindings_for_review_candidate(self):
        self.assertEqual(self.rules["dxd"]["skills"], {
            "Investigate": 2, "Seafaring": 2, "Persuade": 1, "Reasoning": 1,
        })
        tests = {a["id"]: a["test"]["skill"] for a in self.rules["actions"]
                 if "test" in a}
        self.assertEqual(tests, {
            "compare_records": "Reasoning",
            "arrange_matteo_contact": "Persuade",
            "request_local_shelter": "Persuade",
            "display_tender_warning": "Seafaring",
        })
        self.assertTrue(set(tests.values()) <= set(self.rules["dxd"]["skills"]))

"""Castine review candidate: evidence, consent and independent institutional timing."""
import copy
import json
import unittest
from pathlib import Path
from unittest.mock import patch
from age_runtime.mythos import mythos

PATH = Path(__file__).resolve().parents[2] / "narrative/candidates/castine-institutional-displacement.json"

class CastineDisplacementTests(unittest.TestCase):
    def setUp(self):
        draft = json.loads(PATH.read_text())
        self.story = draft["story"]["story_config"]
        self.rules = draft["rules"]
        self.sid = "castine-institutional-displacement-review-only"

    def load(self, sid):
        self.assertEqual(sid, self.sid)
        return copy.deepcopy(self.story), copy.deepcopy(self.rules)

    def test_copy_survives_independent_access_restriction(self):
        with patch.object(mythos, "load", self.load):
            start = mythos.initial(self.sid, 17)
            early = mythos.step(start, "inspect_intake")
            early = mythos.step(early, "copy_intake")
            early = mythos.step(early, "move:Higgins General Store")
            for _ in range(2):
                early = mythos.step(early, "wait:120")
            self.assertIn("inspection_closed", early["flags"])
            self.assertIn("intake_copy", early["flags"])
            self.assertNotIn("review_received", early["flags"])
            early = mythos.step(early, "submit_record_discrepancy")
            early = mythos.step(early, "wait:60")
            self.assertIn("review_received", early["flags"])
            early = mythos.step(early, "confirm_review")
            ending = mythos.step(early, "depart")
            self.assertTrue(ending["ending"]["intake_copy"])
            self.assertTrue(ending["ending"]["review_confirmed"])
            self.assertFalse(ending["ending"]["limited_consent"])
            self.assertFalse(mythos.view(ending)["choices"])
            mythos.verify(ending)

            late = start
            for _ in range(2):
                late = mythos.step(late, "wait:120")
            self.assertIn("inspection_closed", late["flags"])
            options = {a["id"] for a in mythos.options(late, self.rules)}
            self.assertNotIn("inspect_intake", options)
            self.assertNotIn("copy_intake", options)
            self.assertNotIn("submit_record_discrepancy", options)
            late = mythos.step(late, "meet_imogen")
            self.assertIn("imogen_account", late["flags"])
            self.assertNotIn("limited_consent", late["flags"])
            self.assertNotIn("submit_consented_account",
                             {a["id"] for a in mythos.options(late, self.rules)})
            ending = mythos.step(late, "depart")
            self.assertTrue(ending["ending"]["imogen_account"])
            self.assertFalse(ending["ending"]["intake_copy"])
            self.assertFalse(ending["ending"]["review_confirmed"])
            mythos.verify(ending)

    def test_consented_account_can_be_submitted_without_copy(self):
        with patch.object(mythos, "load", self.load):
            for seed in range(1, 41):
                state = mythos.initial(self.sid, seed)
                state = mythos.step(state, "wait:120")
                state = mythos.step(state, "wait:120")
                state = mythos.step(state, "meet_imogen")
                state = mythos.step(state, "request_disclosure_consent")
                if "limited_consent" in state["flags"]:
                    break
            else:
                self.fail("no consent in bounded seed search")
            self.assertIn("inspection_closed", state["flags"])
            self.assertNotIn("intake_copy", state["flags"])
            self.assertNotIn("review_requested", state["flags"])
            state = mythos.step(state, "submit_consented_account")
            state = mythos.step(state, "wait:60")
            state = mythos.step(state, "confirm_review")
            ending = mythos.step(state, "depart")
            self.assertTrue(ending["ending"]["limited_consent"])
            self.assertTrue(ending["ending"]["account_review_requested"])
            self.assertTrue(ending["ending"]["review_confirmed"])
            self.assertFalse(ending["ending"]["record_review_requested"])
            self.assertFalse(ending["ending"]["intake_copy"])
            mythos.verify(ending)

    def test_practical_relief_distinguishes_collection_delivery_and_room_loss(self):
        with patch.object(mythos, "load", self.load):
            start = mythos.initial(self.sid, 17)
            state = mythos.step(start, "ask_shelter_needs")
            state = mythos.step(state, "collect_dry_blanket")
            self.assertIn("blanket_collected", state["flags"])
            self.assertNotIn("blanket_delivered", state["flags"])
            common = copy.deepcopy(state)
            helped = mythos.step(state, "deliver_dry_blanket")
            self.assertIn("blanket_delivered", helped["flags"])
            self.assertNotIn("limited_consent", helped["flags"])
            self.assertNotIn("review_requested", helped["flags"])
            helped = mythos.step(helped, "move:Higgins General Store")
            for _ in range(3):
                helped = mythos.step(helped, "wait:120")
            self.assertIn("dry_room_unavailable", helped["flags"])
            self.assertNotIn("room_loss_observed", helped["flags"])
            helped = mythos.step(helped, "ask_room_status")
            helped = mythos.step(helped, "depart")
            self.assertTrue(helped["ending"]["blanket_delivered"])
            self.assertTrue(helped["ending"]["room_loss_observed"])
            self.assertFalse(helped["ending"]["review_confirmed"])
            mythos.verify(helped)

            # Collection alone is not delivery. Late relief remains possible.
            late = common
            for _ in range(3):
                late = mythos.step(late, "wait:120")
            self.assertIn("dry_room_unavailable", late["flags"])
            self.assertNotIn("blanket_delivered", late["flags"])
            withdrew = mythos.step(late, "depart")
            self.assertTrue(withdrew["ending"]["blanket_collected"])
            self.assertFalse(withdrew["ending"]["blanket_delivered"])
            mythos.verify(withdrew)
            late = mythos.step(late, "deliver_dry_blanket")
            late = mythos.step(late, "depart")
            self.assertTrue(late["ending"]["blanket_delivered"])
            self.assertFalse(late["ending"]["review_confirmed"])
            mythos.verify(late)

    def test_independent_timetables_support_hypothesis_without_identity_proof(self):
        with patch.object(mythos, "load", self.load):
            for seed in range(1, 41):
                state = mythos.initial(self.sid, seed)
                state = mythos.step(state, "inspect_lent_timetable")
                self.assertNotIn("local_timetable_seen", state["flags"])
                self.assertNotIn("compare_timetables",
                                 {a["id"] for a in mythos.options(state, self.rules)})
                state = mythos.step(state, "inspect_local_timetable")
                before = copy.deepcopy(state)
                state = mythos.step(state, "compare_timetables")
                if "route_discrepancy" in state["flags"]:
                    break
            else:
                self.fail("no timetable comparison success in bounded seed search")
            self.assertNotIn("imogen_account", state["flags"])
            self.assertNotIn("limited_consent", state["flags"])
            ending = mythos.step(state, "depart")
            self.assertTrue(ending["ending"]["route_discrepancy"])
            self.assertFalse(ending["ending"]["review_confirmed"])
            mythos.verify(ending)
            alternative = mythos.step(before, "depart")
            self.assertTrue(alternative["ending"]["lent_timetable_seen"])
            self.assertTrue(alternative["ending"]["local_timetable_seen"])
            self.assertFalse(alternative["ending"]["route_discrepancy"])
            mythos.verify(alternative)

    def test_relief_disclosure_changes_only_after_actual_agreement(self):
        with patch.object(mythos, "load", self.load):
            for seed in range(1, 41):
                start = mythos.initial(self.sid, seed)
                known = mythos.step(start, "ask_relief_list")
                agreed = mythos.step(known, "request_anonymous_summary")
                if "anonymous_summary_agreed" in agreed["flags"]:
                    break
            else:
                self.fail("no voluntary anonymous summary agreement in bounded seed search")
            self.assertNotIn("anonymous_summary_sent", agreed["flags"])
            for initial, expected, excluded, confirm in (
                (known, "named_list_sent", "anonymous_summary_sent", "confirm_named_dispatch"),
                (agreed, "anonymous_summary_sent", "named_list_sent", "confirm_anonymous_dispatch"),
            ):
                state = mythos.step(initial, "move:Higgins General Store")
                for _ in range(4):
                    state = mythos.step(state, "wait:120")
                self.assertIn(expected, state["flags"])
                self.assertNotIn(excluded, state["flags"])
                self.assertNotIn("named_dispatch_known", state["flags"])
                self.assertNotIn("anonymous_dispatch_known", state["flags"])
                self.assertNotIn("request_anonymous_summary",
                                 {a["id"] for a in mythos.options(state, self.rules)})
                state = mythos.step(state, confirm)
                ending = mythos.step(state, "depart")
                self.assertEqual(ending["ending"]["anonymous_dispatch_known"],
                                 expected == "anonymous_summary_sent")
                self.assertEqual(ending["ending"]["named_dispatch_known"],
                                 expected == "named_list_sent")
                self.assertFalse(ending["ending"]["limited_consent"])
                self.assertFalse(ending["ending"]["blanket_delivered"])
                mythos.verify(ending)

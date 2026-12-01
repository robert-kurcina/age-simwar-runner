import copy
import json
import unittest
from pathlib import Path
from unittest.mock import patch
from age_runtime.mythos import mythos


class SealCandidateTests(unittest.TestCase):
    def test_contrasting_survey_and_withdrawal(self):
        root = Path(__file__).resolve().parents[1] / "docs/candidates"
        story = json.loads((root / "seal-story-candidate.json").read_text())["story_config"]
        rules = json.loads((root / "seal-rules-candidate.json").read_text())
        with patch.object(mythos, "load", side_effect=lambda sid: (copy.deepcopy(story), copy.deepcopy(rules))):
            initial = mythos.initial("seal-candidate", 42)
            mythos.verify(initial)
            self.assertEqual(initial["dxd"]["magic"]["living"]["maximum"], 14)
            state = initial
            for action in ("accept_survey", "inspect_seal", "inspect_gallery", "complete_survey"):
                state = mythos.step(state, action)
                mythos.verify(state)
            self.assertEqual(state["ending"]["reason"], "complete_survey")
            self.assertTrue(state["ending"]["compensation_earned"])
            self.assertEqual(state["resources"]["silver_pieces"], 10)
            self.assertEqual(state["ending"]["scores"], {})
            left = mythos.step(initial, "withdraw")
            mythos.verify(left)
            self.assertFalse(left["ending"]["compensation_earned"])
            self.assertEqual(left["resources"]["silver_pieces"], 0)
            self.assertNotIn("survey_completed", left["flags"])


    def test_claims_and_purchase_window_are_independent_of_survey(self):
        root = Path(__file__).resolve().parents[1] / "docs/candidates"
        story = json.loads((root / "seal-story-candidate.json").read_text())["story_config"]
        rules = json.loads((root / "seal-rules-candidate.json").read_text())
        with patch.object(mythos, "load", side_effect=lambda sid: (copy.deepcopy(story), copy.deepcopy(rules))):
            initial = mythos.initial("seal-candidate", 42)
            self.assertNotIn("hear_purchase_offer", {a["id"] for a in mythos.options(initial, rules)})
            state = mythos.step(initial, "hear_custodian")
            self.assertIn("custodian_account", state["flags"])
            self.assertNotIn("recess_examination_permitted", state["flags"])
            self.assertNotIn("purchase_interest", state["flags"])
            self.assertEqual(state["resources"]["silver_pieces"], 0)
            mythos.verify(state)
            # Exercise a dated event offscreen without manufacturing a claim.
            early = copy.deepcopy(initial)
            from datetime import datetime
            mythos.advance_events(early, rules, datetime.fromisoformat("0286-06-01T09:15:00"), in_transit=True)
            self.assertIn("buyer_offer_open", early["flags"])
            self.assertNotIn("purchase_interest", early["flags"])
            mythos.advance_events(early, rules, datetime.fromisoformat("0286-06-01T12:00:00"), in_transit=True)
            self.assertIn("buyer_offer_closed", early["flags"])
            self.assertNotIn("hear_purchase_offer", {a["id"] for a in mythos.options(early, rules)})


    def test_float_and_optional_opposition_configuration(self):
        from age_runtime.mythos import native_float, native_combat_magic, beats
        root = Path(__file__).resolve().parents[1] / "docs/candidates"
        story = json.loads((root / "seal-story-candidate.json").read_text())["story_config"]
        rules = json.loads((root / "seal-rules-candidate.json").read_text())
        native_float.validate(rules)
        native_combat_magic.validate(rules)
        with patch.object(mythos, "load", side_effect=lambda sid: (copy.deepcopy(story), copy.deepcopy(rules))):
            state = mythos.initial("seal-candidate", 42)
            state = mythos.step(state, "survey_gallery_crossing")
            self.assertTrue(native_float.available(state, rules, "gallery_crossing"))
            before = state["dxd"]["magic"]["living"]["current"]
            crossed = mythos.narrative_step(state, {"kind":"float_crossing","route":"gallery_crossing"})
            self.assertEqual(crossed["location"], "Gallery")
            self.assertEqual(crossed["dxd"]["magic"]["living"]["current"], before - 1)
            mythos.verify(crossed)
            self.assertEqual(beats.available(state, rules), [])
            self.assertTrue(any(a["id"] == "withdraw" for a in mythos.options(crossed, rules)))


    def test_context_reassessment_after_movement_and_dated_change(self):
        from age_runtime.mythos import contextual_flags
        root = Path(__file__).resolve().parents[1] / "docs/candidates"
        rules = json.loads((root / "seal-rules-candidate.json").read_text())
        contextual_flags.validate(rules)
        state = {"location": "Chamber", "flags": ["seal_recorded", "salvage_contact",
                 "pillar_cover_established", "salvage_target_acquired"]}
        contextual_flags.relocate(state, rules, "Chamber")
        self.assertIn("pillar_cover_established", state["flags"])
        contextual_flags.relocate(state, rules, "Gallery")
        contextual_flags.relocate(state, rules, "Chamber")
        self.assertEqual(state["flags"], ["seal_recorded"])
        state["flags"].append("salvage_contact")
        contextual_flags.invalidate(state, rules, "Chamber")
        self.assertEqual(state["flags"], ["seal_recorded"])

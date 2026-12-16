import copy
import json
import unittest
from pathlib import Path
from unittest.mock import patch
from age_runtime.mythos import mythos


class SealCandidateTests(unittest.TestCase):
    def test_contrasting_survey_and_withdrawal(self):
        root = Path(__file__).resolve().parents[1] / "narrative/candidates"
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
        root = Path(__file__).resolve().parents[1] / "narrative/candidates"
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
        root = Path(__file__).resolve().parents[1] / "narrative/candidates"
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
        root = Path(__file__).resolve().parents[1] / "narrative/candidates"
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


    def test_integrated_item_chain_and_replay(self):
        from age_runtime.mythos import establishment
        root = Path(__file__).resolve().parents[1] / "narrative/candidates"
        story = json.loads((root / "seal-story-candidate.json").read_text())["story_config"]
        rules = json.loads((root / "seal-rules-candidate.json").read_text())
        oid = "inc:radiance_lamp"
        with patch.object(mythos, "load", side_effect=lambda sid: (copy.deepcopy(story), copy.deepcopy(rules))):
            # Search a bounded set of deterministic seeds for the success branch.
            # No forced dice, altered source, or direct checkpoint edits.
            for seed in range(64):
                state = mythos.initial("seal-candidate", seed)
                state = mythos.step(state, "hear_custodian")
                state = mythos.step(state, "seek_custodian_access")
                if "recess_examination_permitted" not in state["flags"]:
                    continue
                state = mythos.step(state, "examine_recess")
                self.assertNotIn("imbuements", establishment.local_entities(state)[oid])
                with self.assertRaises(ValueError):
                    mythos.narrative_step(state, {"kind":"identify_magic","object":oid})
                state = mythos.establish_step(state, {"transfers":[{"id":oid,"from":"custodian","to":"pc",
                    "pc_authorization":"Accept examination loan","npc_consent":"Permission to handle",
                    "basis":"Sherash permits examination of the discovered lamp"}]})
                self.assertEqual(state["dxd"]["magic"]["items"][oid]["owner"], "custodian")
                before = state["dxd"]["magic"]["living"]["current"]
                state = mythos.narrative_step(state, {"kind":"identify_magic","object":oid})
                self.assertEqual(state["dxd"]["magic"]["living"]["current"], before-1)
                self.assertEqual(state["dxd"]["magic"]["identifications"][0]["facts"]["charges"], 1)
                with self.assertRaises(ValueError):
                    mythos.narrative_step(state, {"kind":"activate_radiance","object":oid})
                state = mythos.step(state, "receive_lamp")
                if "lamp_given" not in state["flags"]:
                    continue
                before = state["dxd"]["magic"]["living"]["current"]
                state = mythos.narrative_step(state, {"kind":"activate_radiance","object":oid})
                self.assertEqual(state["dxd"]["magic"]["living"]["current"], before-1)
                self.assertEqual(state["dxd"]["magic"]["items"][oid]["charges"], 0)
                self.assertEqual(state["dxd"]["magic"]["items"][oid]["owner"], "pc")
                self.assertTrue(mythos.view(state)["capability_book"]["active_effects"])
                with self.assertRaises(ValueError):
                    mythos.narrative_step(state, {"kind":"activate_radiance","object":oid})
                mythos.verify(state)
                state = mythos.step(state, "withdraw")
                mythos.verify(state)
                self.assertEqual(state["ending"]["reason"], "withdraw")
                self.assertEqual(state["dxd"]["magic"]["items"][oid]["charges"], 0)
                self.assertFalse(mythos.view(state)["capability_book"]["active_effects"])
                break
            else:
                self.fail("No successful item acquisition in bounded deterministic seeds")

    def test_integrated_opposition_and_avoidance_replay(self):
        from age_runtime.mythos import beats
        root = Path(__file__).resolve().parents[1] / "narrative/candidates"
        story = json.loads((root / "seal-story-candidate.json").read_text())["story_config"]
        rules = json.loads((root / "seal-rules-candidate.json").read_text())
        with patch.object(mythos, "load", side_effect=lambda sid: (copy.deepcopy(story), copy.deepcopy(rules))):
            initial = mythos.initial("seal-candidate", 42)
            state = mythos.step(initial, "move:Chamber")
            # Advance only via legal observe actions.
            for _ in range(30):
                if "salvagers_present" in state["flags"]:
                    break
                state = mythos.step(state, "observe")
            self.assertIn("salvagers_present", state["flags"])
            state = mythos.step(state, "observe_salvagers")
            self.assertIn("exposed_missiles", {a["approach"] for a in beats.available(state,rules)})
            covered = mythos.step(state, "take_pillar_cover")
            self.assertEqual({a["approach"] for a in beats.available(covered,rules)}, {"covered_missiles"})
            for start, approach in ((state,"exposed_missiles"),(covered,"covered_missiles")):
                before = start["dxd"]["magic"]["living"]["current"]
                resolved = mythos.step(start, "beat:salvage_standoff", {"action":"beat:salvage_standoff",
                    "approach":approach,"intent":"Create room to disengage"})
                self.assertEqual(resolved["dxd"]["magic"]["living"]["current"], before-1)
                mythos.verify(resolved)
                left = mythos.step(resolved, "withdraw")
                mythos.verify(left)
                self.assertEqual(left["ending"]["reason"],"withdraw")
            avoided = mythos.step(covered,"move:Gallery")
            self.assertNotIn("pillar_cover_established",avoided["flags"])
            self.assertEqual(beats.available(avoided,rules),[])
            self.assertEqual(avoided["dxd"]["magic"]["rads"],0)
            mythos.verify(avoided)
            left = mythos.step(avoided,"withdraw")
            mythos.verify(left)
            self.assertEqual(left["ending"]["reason"],"withdraw")

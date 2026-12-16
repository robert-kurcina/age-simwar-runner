"""Prospective bounded Corom diagnostic, not a completed gameplay experiment."""
import copy
import unittest

from age_runtime.mythos import mythos

SID = "seal-beneath-city-dxd-qualification"


class SealDXDQualificationTests(unittest.TestCase):
    def test_profile_is_bounded_and_legacy_unchanged(self):
        old_story, old = mythos.load("seal-beneath-city")
        story, rules = mythos.load(SID)
        self.assertEqual(old["dxd"]["favor"]["initial"], 4)
        self.assertEqual(old["dxd"]["favor"]["maximum"], 2)
        self.assertFalse(old["dxd"]["favor"]["emicted"])
        self.assertTrue(rules["dxd"]["favor"]["emicted"])
        for key in ("start", "end", "max_turns", "actions", "events", "resources", "locations"):
            self.assertEqual(old[key], rules[key])
        self.assertEqual(old["dxd"]["attributes"], rules["dxd"]["attributes"])
        self.assertEqual(old["dxd"]["character_profiles"], rules["dxd"]["character_profiles"])
        self.assertEqual(rules["pacing"], {"private": True})
        self.assertEqual(rules["injury_accounting"], "cumulative_v1")
        self.assertTrue(rules["drama_dice"])
        self.assertTrue(rules["player_dice_allocation"])
        self.assertTrue(rules["voluntary_emphasis"])
        self.assertFalse(rules["automatic_emphasis"])
        mythos.verify(mythos.initial(SID, 42))
        mythos.verify(mythos.initial("seal-beneath-city", 42))

    def test_explicit_favor_exhaustion_and_emiction(self):
        state = mythos.initial(SID, 42)
        self.assertEqual(state["dxd"]["favor"], 4)
        for i, spent in enumerate((2, 2, 0)):
            ident = f"fact:fixture-{i}"
            state = mythos.establish_step(state, {"gm_fact": {
                "id": ident, "location": state["location"],
                "description": f"Distinct reviewed survey difficulty {i}.",
                "basis": "Controlled resource qualification fixture.",
                "known_by": ["pc"]}})
            request = {"kind": "native_adjudication", "fact": ident,
                       "basis": "Reviewed fixture", "stakes": "Determine survey detail",
                       "seconds": 10, "resolution": "test",
                       "test": {"attribute": "INT", "skill": "Investigate",
                                "tn": 13, "significance": "minor", "decision": False},
                       "dice": {"favor": spent}}
            if i == 0:
                illegal = copy.deepcopy(request)
                illegal["dice"]["favor"] = 3
                before = copy.deepcopy(state)
                with self.assertRaises(ValueError):
                    mythos.narrative_step(state, illegal)
                self.assertEqual(state, before)
            state = mythos.narrative_step(state, request)
            self.assertEqual(state["dxd"]["favor"], (2, 0, 0)[i])
            receipt = state["dxd"]["tests"][-1]
            self.assertEqual(receipt["dice_allocation"]["favor"], spent)
            self.assertEqual(receipt["components"]["emicted"], (0, 0, 2)[i])
        mythos.verify(state)

    def test_voluntary_professional_emphasis_and_drama(self):
        from age_runtime.mythos import drama_awards
        state = mythos.initial(SID, 42)
        state = mythos.step(state, "move:Approach")
        state = mythos.step(state, "move:Chamber")
        for _ in range(35):
            if "salvagers_present" in state["flags"]:
                break
            state = mythos.step(state, "observe")
        self.assertIn("salvagers_present", state["flags"])
        state = mythos.step(state, "observe_salvagers")
        state = mythos.narrative_step(state, {"kind": "open", "id": "claim",
                                             "label": "Resolve competing claim"})
        base = copy.deepcopy(state)
        ordinary = mythos.step(base, "negotiate_salvage", {
            "action": "negotiate_salvage", "dice": {"favor": 0}})
        chosen = mythos.step(base, "negotiate_salvage", {
            "action": "negotiate_salvage", "dice": {"favor": 0},
            "hook": "professional_accountability"})
        self.assertFalse(ordinary["dxd"].get("emphasis_awards"))
        self.assertEqual(chosen["dxd"]["emphasis_awards"][-1]["xp"], 5)
        self.assertEqual(chosen["dxd"]["emphasis_awards"][-1]["adjtn"], 1)
        self.assertTrue(chosen["dxd"]["tests"][-1]["character_hook"]["voluntary"])
        candidates = drama_awards.candidates(chosen)
        self.assertTrue(any("character_hook" in c["affordances"] for c in candidates))
        request = {"kind": "drama_award", "test": len(chosen["dxd"]["tests"]) - 1,
                   "affordance": "character_hook"}
        awarded = mythos.narrative_step(chosen, request)
        self.assertEqual(awarded["dxd"]["drama"]["available"], 1)
        with self.assertRaises(ValueError):
            mythos.narrative_step(awarded, request)
        mythos.verify(ordinary)
        mythos.verify(awarded)

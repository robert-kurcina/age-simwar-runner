"""Ordinary PC next-game-session qualification; not independent GM play."""
import copy
import unittest

from age_runtime.mythos import mythos, session_resources
from tests.test_seal_dxd_qualification import SID as OLD

SID = "seal-beneath-city-dxd-session-qualification"
NEXT = {"kind": "next_session", "confirmation": "begin next game session"}


def survey(state, label, favor):
    fact = "fact:" + label
    state = mythos.establish_step(state, {"gm_fact": {
        "id": fact, "location": state["location"],
        "description": "Distinct reviewed survey difficulty " + label + ".",
        "basis": "Controlled session resource fixture.",
        "known_by": ["pc"]}})
    return mythos.narrative_step(state, {
        "kind": "native_adjudication", "fact": fact,
        "basis": "Reviewed fixture", "stakes": "Determine survey detail",
        "seconds": 10, "resolution": "test",
        "test": {"attribute": "INT", "skill": "Investigate", "tn": 13,
                 "significance": "minor", "decision": False},
        "dice": {"favor": favor}})


class SessionResourceTests(unittest.TestCase):
    def test_exhaustion_then_next_session(self):
        story, rules = mythos.load(SID)
        old_story, old_rules = mythos.load(OLD)
        self.assertEqual(story, old_story)
        self.assertEqual({k: v for k, v in rules.items()
                          if k != "session_resource_policy"}, old_rules)
        state = mythos.initial(SID, 42)
        with self.assertRaises(ValueError):
            mythos.narrative_step(state, NEXT)
        old = mythos.initial(OLD, 42)
        with self.assertRaises(ValueError):
            mythos.narrative_step(old, NEXT)
        for i, spent in enumerate((2, 2, 0)):
            state = survey(state, "session-fixture-" + str(i), spent)
            self.assertEqual(state["dxd"]["favor"], (2, 0, 0)[i])
            self.assertEqual(state["dxd"]["tests"][-1]["components"]["emicted"],
                             (0, 0, 2)[i])
        before = copy.deepcopy(state)
        with self.assertRaises(ValueError):
            mythos.narrative_step(state, {"kind": "close_session",
                                          "confirmation": "end game session"})
        with self.assertRaises(ValueError):
            mythos.narrative_step(state, {"kind": "next_session",
                                          "confirmation": "continue"})
        self.assertEqual(state, before)
        state = mythos.narrative_step(state, NEXT)
        self.assertEqual(state["dxd"]["favor"], 4)
        self.assertEqual(state["dxd"]["drama"]["session"], 1)
        self.assertEqual(state["dxd"]["drama"]["available"], 0)
        self.assertEqual(state["pacing"]["session_boundaries"][-1]["previous_favor"], 0)
        for key in ("time", "turn", "resources", "relationships", "npcs"):
            self.assertEqual(state[key], before[key])
        for key in ("tests", "concerns", "hitpoints", "injury"):
            self.assertEqual(state["dxd"][key], before["dxd"][key])
        with self.assertRaises(ValueError):
            mythos.narrative_step(state, NEXT)
        state = survey(state, "session-after-refill", 0)
        self.assertEqual(state["dxd"]["favor"], 4)
        self.assertEqual(state["dxd"]["tests"][-1]["components"]["emicted"], 0)
        mythos.verify(state)
        mythos.verify(old)

    def test_earned_drama_and_unspent_favor_do_not_carry(self):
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
        state = mythos.step(state, "negotiate_salvage", {
            "action": "negotiate_salvage", "dice": {"favor": 2},
            "hook": "professional_accountability"})
        self.assertTrue(any("character_hook" in c["affordances"]
                            for c in drama_awards.candidates(state)))
        state = mythos.narrative_step(state, {
            "kind": "drama_award", "test": len(state["dxd"]["tests"]) - 1,
            "affordance": "character_hook"})
        self.assertEqual(state["dxd"]["drama"]["available"], 1)
        self.assertEqual(state["dxd"]["favor"], 2)
        with self.assertRaises(ValueError):
            mythos.narrative_step(state, NEXT)
        state = mythos.narrative_step(state, {"kind": "complete", "id": "claim"})
        old_xp = state["dxd"]["xp"]
        state = mythos.narrative_step(state, NEXT)
        self.assertEqual(state["dxd"]["favor"], 4)
        self.assertEqual(state["dxd"]["drama"]["available"], 0)
        self.assertEqual(state["dxd"]["xp"], old_xp)
        self.assertEqual(state["pacing"]["session_boundaries"][-1]["lost_drama"], 1)
        self.assertEqual(len(state["dxd"]["drama"]["awards"]), 1)
        mythos.verify(state)

    def test_policy_rejects_wrong_source(self):
        _, rules = mythos.load(SID)
        for patch in ({"setting": "Fear!"}, {"session_resource_policy": True},
                      {"player_dice_allocation": False}, {"drama_dice": False}):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                session_resources.validate(dict(rules, **patch))
        changed = copy.deepcopy(rules)
        changed["dxd"]["favor"]["maximum"] = 3
        with self.assertRaises(ValueError):
            session_resources.validate(changed)
        changed = copy.deepcopy(rules)
        changed["dxd"]["traits"]["Deity"] = 1
        with self.assertRaises(ValueError):
            session_resources.validate(changed)

"""Reviewed Hook fixture: novel local Tests and actual Scene occurrences."""
import copy
import unittest

from age_runtime.mythos import mythos, hooks, pacing, drama_awards

SID = "seal-beneath-city-dxd-hook-qualification"
OLD = "seal-beneath-city-dxd-session-qualification"
KEY = "professional_accountability"


def fact(state, label):
    return mythos.establish_step(state, {"gm_fact": {
        "id": "fact:" + label, "location": state["location"],
        "description": "A competing survey claimant asks Graen to recognize title without a witnessed record.",
        "basis": "Controlled novel negotiation; claim remains unresolved until actual Test.",
        "known_by": ["pc"]}})


def request(label, mode=None):
    r = {"kind": "native_adjudication", "fact": "fact:" + label,
         "basis": "Accepted negotiation over an actual competing claim",
         "stakes": "Agreement on a witnessed record, not transfer of title",
         "seconds": 10, "resolution": "test",
         "test": {"attribute": "PRE", "skill": "Persuade", "tn": 13,
                  "significance": "minor", "decision": True},
         "dice": {"favor": 0}}
    if mode:
        r["ad_hoc_hook"] = {"id": KEY, "mode": mode, "accepted": True,
                           "basis": "Player expressly invokes academy training and accountability in the competing claim."}
    return r


def opening(sid=SID):
    state = mythos.initial(sid, 42)
    return mythos.narrative_step(state, {"kind": "open", "id": "first",
                                         "label": "Competing claim"})


class AdHocHookTests(unittest.TestCase):
    def test_choice_forks_and_drama(self):
        state = fact(opening(), "claim-one")
        before = copy.deepcopy(state)
        ordinary = mythos.narrative_step(state, request("claim-one"))
        cue = mythos.narrative_step(state, request("claim-one", "cue"))
        emphasis = mythos.narrative_step(state, request("claim-one", "emphasis"))
        self.assertEqual(state, before)
        normal = ordinary["dxd"]["tests"][-1]
        helped = cue["dxd"]["tests"][-1]
        adverse = emphasis["dxd"]["tests"][-1]
        self.assertEqual(helped["inputs"]["dm"], normal["inputs"]["dm"] + 1)
        self.assertEqual(helped["inputs"]["tn"], normal["inputs"]["tn"])
        self.assertEqual(adverse["inputs"]["tn"], normal["inputs"]["tn"] + 1)
        self.assertEqual(adverse["inputs"]["dm"], normal["inputs"]["dm"])
        self.assertFalse(cue["dxd"].get("emphasis_awards"))
        self.assertFalse(ordinary["dxd"].get("emphasis_awards"))
        award = emphasis["dxd"]["emphasis_awards"][-1]
        self.assertEqual((award["id"], award["xp"], award["scene_instance"]),
                         (KEY, 5, pacing.scene_instance(emphasis)))
        for s in (cue, emphasis):
            self.assertTrue(any("character_hook" in c["affordances"]
                                for c in drama_awards.candidates(s)))
            s = mythos.narrative_step(s, {"kind": "drama_award",
                "test": len(s["dxd"]["tests"]) - 1, "affordance": "character_hook"})
            self.assertEqual(s["dxd"]["drama"]["available"], 1)
            mythos.verify(s)
        mythos.verify(ordinary)

    def test_new_occurrence_not_new_spotlight(self):
        state = fact(opening(), "claim-one")
        state = mythos.narrative_step(state, request("claim-one", "emphasis"))
        first = state["dxd"]["emphasis_awards"][-1]
        state = mythos.narrative_step(state, {"kind": "complete", "id": "first"})
        state = mythos.narrative_step(state, {"kind": "open", "id": "second",
                                             "label": "Same negotiation"})
        state = fact(state, "claim-two")
        with self.assertRaises(ValueError):
            mythos.narrative_step(state, request("claim-two", "emphasis"))
        state = mythos.narrative_step(state, request("claim-two", "cue"))
        state = mythos.narrative_step(state, {"kind": "complete", "id": "second"})
        state = mythos.narrative_step(state, {"kind": "new_scene",
            "id": state["pacing"]["scene"], "basis": "Later separate witnessed claim dispute."})
        state = mythos.narrative_step(state, {"kind": "open", "id": "third",
                                             "label": "Later independent claim"})
        state = fact(state, "claim-three")
        state = mythos.narrative_step(state, request("claim-three", "emphasis"))
        later = state["dxd"]["emphasis_awards"][-1]
        self.assertEqual(first["scene"], later["scene"])
        self.assertNotEqual(first["scene_instance"], later["scene_instance"])
        self.assertEqual(sum(e["xp"] for e in state["dxd"]["emphasis_awards"]), 10)
        mythos.verify(state)

    def test_reject_invalid_and_legacy(self):
        state = fact(opening(), "claim-one")
        baseline = copy.deepcopy(state)
        for patch in ({"accepted": False}, {"id": "invented"}, {"mode": "both"},
                      {"dm": -3}, {"basis": ""}):
            r = request("claim-one", "emphasis")
            r["ad_hoc_hook"].update(patch)
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                mythos.narrative_step(state, r)
            self.assertEqual(state, baseline)
        r = request("claim-one", "cue")
        r["test"].update(attribute="INT", skill="Investigate")
        with self.assertRaises(ValueError):
            mythos.narrative_step(state, r)
        old = fact(opening(OLD), "claim-one")
        with self.assertRaises(ValueError):
            mythos.narrative_step(old, request("claim-one", "emphasis"))
        _, rules = mythos.load(OLD)
        self.assertFalse(hooks.occurrence_enabled(rules))
        mythos.verify(old)
        unopened = fact(mythos.initial(SID, 42), "claim-one")
        with self.assertRaises(ValueError):
            mythos.narrative_step(unopened, request("claim-one", "cue"))

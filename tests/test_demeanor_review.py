import copy
import unittest
from age_runtime.mythos import crucible, mythos

SID = "boothbay-integrated-s36-dxd-pivoton-unrestrained"


def fact(state, ident, known, text="The Pivoton completes an act of material assistance.", **extra):
    return mythos.establish_step(state, {"gm_fact": {"id": ident, "location": state["location"],
        "description": text, "basis": "Reviewed actual circumstance.", "known_by": known, **extra}})


def review(state, npc, kind, ident, **extra):
    return mythos.establish_step(state, {"demeanor_review": {"kind": kind, "npc": npc, "fact": ident,
        "basis": "Reviewed significance of actual contact or contribution.", **extra}})


def opening():
    state = mythos.step(mythos.initial(SID, 55), "move:Harbor Diner")
    return fact(state, "fact:contact", ["pc", "eleanor"], "Eleanor meets the unfamiliar Pivoton.")


class DemeanorReviewTests(unittest.TestCase):
    def test_first_impression_once_and_native_test(self):
        before = opening()
        state = review(before, "eleanor", "first_impression", "fact:contact")
        receipt = state["first_impressions"]["eleanor"]
        self.assertEqual(receipt["dice"], [1, 1, 5, 1])
        self.assertEqual((receipt["effect"], receipt["pre_dm"], receipt["index"]), (-3, 1, -2))
        self.assertEqual(state["relationships"]["eleanor"], -2)
        self.assertEqual(state["relationship_changes"], [])
        self.assertEqual(before["relationships"]["eleanor"], 0)
        with self.assertRaises(ValueError):
            review(state, "eleanor", "first_impression", "fact:contact")
        result = mythos.step(state, "talk_eleanor")
        self.assertEqual(result["dxd"]["tests"][-1]["components"]["relationship"], -2)
        mythos.verify(result)

    def test_earned_deed_changes_later_native_dm_and_private_feedback(self):
        state = review(opening(), "eleanor", "first_impression", "fact:contact")
        # GM establishes the actual completed assistance, not a promise or intention.
        state = fact(state, "fact:assistance", ["pc", "eleanor"])
        before = copy.deepcopy(state)
        state = review(state, "eleanor", "benefit", "fact:assistance", increase=2)
        self.assertEqual(state["relationships"]["eleanor"], 0)
        self.assertEqual(state["relationship_changes"][-1]["requested_delta"], 2)
        self.assertEqual(state["relationship_changes"][-1]["delta"], 2)
        self.assertEqual(state["time"], before["time"])
        self.assertEqual(state["dxd"], before["dxd"])
        packets = crucible.packets(state, ["eleanor", "vane"])
        self.assertEqual(packets["eleanor"]["relationship"]["demeanor_label"], "Neutral")
        self.assertEqual(packets["eleanor"]["relationship"]["demeanor"], 0)
        self.assertEqual(packets["vane"]["relationship"]["demeanor"], before["relationships"]["vane"])
        due = {x["actor"]: x["reasons"] for x in crucible.reassessment(state, before)["actors"]}
        self.assertIn("relationship", due["eleanor"])
        self.assertNotIn("vane", due)
        for compact in (False, True):
            ref = mythos.gm_context(state, compact=compact)["referee"]
            self.assertIn("demeanor_review_authority", ref)
            self.assertEqual(ref["earned_demeanor"][-1]["fact"], "fact:assistance")
        self.assertNotIn("earned_demeanor", mythos.view(state))
        result = mythos.step(state, "talk_eleanor")
        self.assertEqual(result["dxd"]["tests"][-1]["components"]["relationship"], 0)
        mythos.verify(result)

    def test_guards_and_ordinary_monthly_limit(self):
        state = review(opening(), "eleanor", "first_impression", "fact:contact")
        with self.assertRaises(ValueError):
            review(state, "eleanor", "benefit", "fact:contact", increase=1)
        state = fact(state, "fact:private", ["pc"])
        with self.assertRaises(ValueError):
            review(state, "eleanor", "benefit", "fact:private", increase=2)
        state = fact(state, "fact:assistance", ["pc", "eleanor"])
        for increase in (True, -1, 4):
            with self.assertRaises(ValueError):
                review(state, "eleanor", "benefit", "fact:assistance", increase=increase)
        state = review(state, "eleanor", "benefit", "fact:assistance", increase=3)
        with self.assertRaises(ValueError):
            review(state, "eleanor", "benefit", "fact:assistance", increase=1)
        state = mythos.step(mythos.step(state, "move:Harbor Docks"), "move:Harbor Diner")
        state = fact(state, "fact:updated", ["pc", "eleanor"], supersedes="fact:assistance")
        with self.assertRaises(ValueError):
            review(state, "eleanor", "benefit", "fact:updated", increase=1)
        state = fact(state, "fact:separate", ["pc", "eleanor"])
        state = review(state, "eleanor", "benefit", "fact:separate", increase=2)
        self.assertEqual(state["relationships"]["eleanor"], 1)
        self.assertEqual(state["relationship_changes"][-1]["delta"], 0)
        self.assertEqual(state["relationship_changes"][-1]["requested_delta"], 2)
        mythos.verify(state)

    def test_disclosure_and_no_double_credit_after_interaction(self):
        state = opening()
        state = fact(state, "fact:past", ["pc"])
        state = mythos.step(mythos.step(state, "move:Harbor Docks"), "move:Harbor Diner")
        state = mythos.establish_step(state, {"gm_fact_disclosure": {"id": "fact:past", "known_by": ["eleanor"],
            "basis": "Reliable disclosure of the previously completed deed."}})
        state = review(state, "eleanor", "benefit", "fact:past", increase=1)
        self.assertEqual(state["relationships"]["eleanor"], 1)
        state = mythos.step(state, "talk_eleanor")
        state = fact(state, "fact:interaction", ["pc", "eleanor"])
        self.assertTrue(any(e["npc"] == "eleanor" and e["at"] == state["time"] for e in state["relationship_changes"]))
        with self.assertRaises(ValueError):
            review(state, "eleanor", "benefit", "fact:interaction", increase=1)
        with self.assertRaises(ValueError):
            review(state, "eleanor", "first_impression", "fact:interaction")
        mythos.verify(state)

    def test_existing_dialogue_prevents_late_first_impression(self):
        state = opening()
        state = mythos.dialogue_step(state, {"npc": "eleanor", "speaker": "pc", "claim": "Good morning.",
            "stance": "unstated", "intent": "unstated"})
        with self.assertRaises(ValueError):
            review(state, "eleanor", "first_impression", "fact:contact")
        mythos.verify(state)

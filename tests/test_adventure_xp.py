import copy
import json
import unittest
from age_runtime.mythos import crucible, mythos, adventure_xp

SID = "boothbay-integrated-s36-dxd-pivoton-unrestrained"


def fact(state, ident, known):
    return mythos.establish_step(state, {"gm_fact": {"id": ident, "location": state["location"],
        "description": "A completed contribution was observed.", "basis": "Controlled GM-reviewed award fixture.", "known_by": known}})


def award(state, actor, category, **evidence):
    return mythos.establish_step(state, {"adventure_xp": {"actor": actor, "category": category,
        "accomplishment": "Reviewed completed contribution.", **evidence}})


class AdventureXPTests(unittest.TestCase):
    def test_pc_awards_and_privacy(self):
        state = fact(mythos.initial(SID, 42), "fact:goal", ["pc"])
        before = copy.deepcopy(state)
        result = award(state, "pc", "Goal", fact="fact:goal")
        self.assertEqual(state, before)
        self.assertEqual(result["time"], state["time"])
        self.assertEqual(result["dxd"]["xp"], 10)
        self.assertEqual(mythos.view(result)["experience"]["total"], 10)
        self.assertNotIn("fact", mythos.view(result)["experience"]["awards"][0])
        self.assertEqual(mythos.view(result)["character_emphasis_xp"], 0)
        with self.assertRaises(ValueError):
            award(result, "pc", "Heroism", fact="fact:goal")
        result = fact(result, "fact:discovery", ["pc"])
        result = award(result, "pc", "Discovery", fact="fact:discovery", element="Phenomenon")
        result = fact(result, "fact:second", ["pc"])
        with self.assertRaises(ValueError):
            award(result, "pc", "Discovery", fact="fact:second", element="Phenomenon")
        result = award(result, "pc", "Discovery", fact="fact:second", element="Tragedy")
        self.assertEqual(result["dxd"]["xp"], 30)
        self.assertEqual(mythos.gm_context(result)["referee"]["adventure_xp_awards"], result["dxd"]["adventure_awards"])
        mythos.verify(result)

    def test_npc_feedback_and_guards(self):
        state = fact(mythos.initial(SID, 42), "fact:contribution", ["vane"])
        for actor in ("pc", "hale", "unknown"):
            with self.assertRaises(ValueError):
                award(state, actor, "Leadership", fact="fact:contribution")
        result = award(state, "vane", "Leadership", fact="fact:contribution")
        packets = crucible.packets(result, ["vane", "hale"])
        self.assertEqual(packets["vane"]["roleplayer_incentive"]["xp"], 10)
        self.assertEqual(packets["hale"]["roleplayer_incentive"]["xp"], 0)
        self.assertNotIn("fact:contribution", json.dumps(packets["hale"]))
        self.assertEqual(mythos.view(result)["experience"]["total"], 0)
        with self.assertRaises(ValueError):
            award(result, "vane", "Leadership", fact="fact:contribution")
        mythos.verify(result)

    def test_challenge_requires_actual_degree(self):
        # Focused synthetic ledger fixture tests validation, not a replay claim.
        state = mythos.initial(SID, 42)
        _, rules = mythos.load(SID)
        state["dxd"]["tests"] = [{"result": {"passed": True, "dof": 0}},
                                  {"result": {"passed": False, "dof": 0}},
                                  {"result": {"passed": False, "dof": 1}}]
        for idx in (True, 0, 1, 2, 4):
            with self.assertRaises(ValueError):
                adventure_xp.record(state, rules, {"actor":"pc", "category":"Challenge", "test":idx, "accomplishment":"Challenging attempt."})
        request = {"actor":"pc", "category":"Challenge", "test":3, "accomplishment":"Challenging attempt."}
        adventure_xp.record(state, rules, request)
        self.assertEqual(state["dxd"]["xp"], 10)
        with self.assertRaises(ValueError):
            adventure_xp.record(state, rules, request)

    def test_positive_shared_authority(self):
        for sid in ("boothbay-integrated", "ram-island-revised", SID):
            state = mythos.initial(sid, 42)
            for compact in (False, True):
                packet = mythos.gm_context(state, compact=compact)
                review = packet["referee"]["dramatic_direction_review"]
                self.assertIn("Hybrid Combat", " ".join(review["consequential_risk"]["guidance"]))
                self.assertNotIn("Do not force betrayal", json.dumps(packet["referee"].get("dramatic_anchors", {})))
                self.assertNotIn("Do not force escalating", packet["rendering_contract"]["instruction"])
            mythos.verify(state)

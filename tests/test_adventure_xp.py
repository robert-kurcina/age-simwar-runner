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


    def test_distinct_d09_contributions_and_real_challenge(self):
        # GM-reviewed accomplished facts, plus actual seeded native Test.
        # This is not a simulated flood/rescue or an independent GM trial.
        sid = "boothbay-integrated-s36-extended"
        state = mythos.initial(sid, 42)
        state = mythos.narrative_step(state, {"kind": "open", "id": "rescue",
                                             "label": "Rescue and supplies"})
        for ident, desc in (
            ("fact:gate-closed", "PC completed the declared dangerous gate closure objective."),
            ("fact:child-rescued", "In a separate act the PC accepted personal danger to rescue a trapped child."),
            ("fact:supplies-at-risk", "Supplies remain stranded across an unstable passage.")):
            state = mythos.establish_step(state, {"gm_fact": {"id": ident,
                "location": state["location"], "description": desc,
                "basis": "Controlled GM-reviewed fixture; distinct completed facts where stated.",
                "known_by": ["pc"]}})
        state = fact(state, "fact:private-evidence", [])
        state = mythos.narrative_step(state, {"kind": "native_adjudication",
            "fact": "fact:supplies-at-risk", "basis": "PC attempts the difficult supply recovery.",
            "stakes": "Recover the supplies or leave them stranded.", "seconds": 10,
            "resolution": "test", "test": {"attribute": "REF", "tn": 20,
                "significance": "important", "decision": True},
            "dice": {"favor": 0, "drama": 0}})
        test = state["dxd"]["tests"][-1]
        index = len(state["dxd"]["tests"])
        self.assertFalse(test["result"]["passed"])
        self.assertGreaterEqual(test["result"]["dof"], 1)
        before = copy.deepcopy(state)
        for compact in (False, True):
            packet = mythos.gm_context(state, compact=compact)
            review = packet["referee"]["adventure_xp_review"]
            self.assertIn(index, [e["test"] for e in review["unaccounted_dof_tests"]])
            self.assertEqual(review["spotlight"], "rescue")
            self.assertNotIn("fact:private-evidence", json.dumps(review))
            self.assertNotIn("adventure_xp_review", packet["player_surface"])
        self.assertEqual(state, before)
        self.assertEqual(state["dxd"].get("xp", 0), 0)
        state = award(state, "pc", "Goal", fact="fact:gate-closed")
        state = award(state, "pc", "Heroism", fact="fact:child-rescued")
        state = award(state, "pc", "Challenge", test=index)
        self.assertEqual(state["dxd"]["xp"], 30)
        review = mythos.gm_context(state)["referee"]["adventure_xp_review"]
        self.assertNotIn(index, [e["test"] for e in review["unaccounted_dof_tests"]])
        self.assertNotIn("fact:gate-closed", [e["id"] for e in review["recent_pc_known_uncredited_facts"]])
        self.assertNotIn("fact:child-rescued", [e["id"] for e in review["recent_pc_known_uncredited_facts"]])
        state = mythos.narrative_step(state, {"kind": "complete", "id": "rescue"})
        for category, evidence in (("Goal", {"fact": "fact:gate-closed"}),
                                   ("Duty", {"fact": "fact:child-rescued"}),
                                   ("Challenge", {"test": index})):
            before = copy.deepcopy(state)
            with self.assertRaises(ValueError):
                award(state, "pc", category, **evidence)
            self.assertEqual(state, before)
        self.assertEqual(state["dxd"]["xp"], 30)
        mythos.verify(state)

    def test_review_is_bounded_and_not_an_award(self):
        state = mythos.initial(SID, 42)
        _, rules = mythos.load(SID)
        # Synthetic ledger only, tests read-only review selection; not replay.
        state["dxd"]["tests"] = [
            {"action": "fixture", "turn": i, "result": {"passed": False, "dof": 1, "margin": -5}}
            for i in range(12)]
        state["dxd"]["tests"][1]["result"] = {"passed": True, "dof": 0, "margin": 0}
        state["dxd"]["tests"][2]["result"] = {"passed": False, "dof": 0, "margin": -1}
        state["dxd"]["adventure_awards"] = [{"test": 4, "category": "Challenge", "xp": 10}]
        state["dxd"]["epistemic_shock"] = [{"test": 5}]
        before = copy.deepcopy(state)
        review = adventure_xp.review(state, rules)
        self.assertEqual(review["unaccounted_dof_count"], 8)
        self.assertEqual([e["test"] for e in review["unaccounted_dof_tests"]],
                         [12, 11, 10, 1, 6, 7])
        self.assertEqual(state, before)
        state["pending_morale"] = {"fixture": True}
        self.assertIsNone(adventure_xp.review(state, rules))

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

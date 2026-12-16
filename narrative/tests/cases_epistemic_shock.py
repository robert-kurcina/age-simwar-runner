"""Core #242 prospective Narrative implementation, not a gameplay transcript."""
import copy
import unittest
from age_runtime.mythos import mythos, epistemic_shock, adventure_xp

SID = "second-whistle-dxd-epistemic"
LEGACY = "second-whistle-dxd-trial"


def fact(state, name, known=("pc",)):
    return mythos.establish_step(state, {"gm_fact": {
        "id": "fact:" + name, "location": state["location"],
        "known_by": list(known), "description": "Controlled Revelation evidence.",
        "basis": "Isolated mechanic regression, not an actual Adventure occurrence."}})


def request(name, amount, root=None, acute=True):
    return {"kind": "native_adjudication", "fact": "fact:" + name,
            "basis": "Reviewed controlled comprehension.", "stakes": "Psychological duress",
            "seconds": 1, "resolution": "certain", "exposure": {"concerns": {"stress": amount}},
            "epistemic_shock": {"revelation": "fact:" + (root or name), "acute": acute}}


class EpistemicShockTests(unittest.TestCase):
    def test_activation_and_thresholds(self):
        for amount, xp, status in ((9, 0, None), (10, 10, "Fazed"),
                                   (19, 10, "Fazed"), (20, 20, "Distracted"),
                                   (29, 20, "Distracted"), (30, 50, "Stunned"), (40, 50, "Stunned")):
            with self.subTest(amount=amount):
                state = fact(mythos.initial(SID, 42), "first")
                before = copy.deepcopy(state)
                result = mythos.narrative_step(state, request("first", amount))
                self.assertEqual(state, before)
                self.assertEqual(result["dxd"]["concerns"]["stress"], amount)
                self.assertEqual(result["dxd"]["morale"]["fear"], 0)
                self.assertEqual(result["dxd"].get("xp", 0), xp)
                self.assertEqual(epistemic_shock.status(result).get("status"), status)
                self.assertEqual(result["dxd"]["hitpoints"], before["dxd"]["hitpoints"])
                self.assertEqual(result["dxd"]["injury"]["injury"], 0)
                mythos.verify(result)
        old = fact(mythos.initial(LEGACY, 42), "first")
        with self.assertRaises(ValueError):
            mythos.narrative_step(old, request("first", 10))

    def test_cumulative_upgrade_and_distinct_revelations(self):
        state = fact(mythos.initial(SID, 42), "other")
        ordinary = request("other", 15)
        ordinary.pop("epistemic_shock")
        state = mythos.narrative_step(state, ordinary)
        for name, amount, total_xp in (("first", 10, 10), ("second", 10, 20), ("third", 10, 50), ("fourth", 10, 50)):
            state = fact(state, name)
            state = mythos.narrative_step(state, request(name, amount, root="first", acute=name == "first"))
            self.assertEqual(state["dxd"]["xp"], total_xp)
        self.assertEqual([e["xp"] for e in state["dxd"]["epistemic_shock"]], [10, 10, 30, 0])
        with self.assertRaises(ValueError):
            mythos.narrative_step(state, request("fourth", 10, root="first", acute=False))
        state = fact(state, "different")
        state = mythos.narrative_step(state, request("different", 20))
        self.assertEqual(state["dxd"]["xp"], 70)
        mythos.verify(state)

    def test_delay_and_replay(self):
        state = fact(mythos.initial(SID, 42), "first")
        state = mythos.narrative_step(state, request("first", 30))
        self.assertEqual(epistemic_shock.status(state)["effective_hitpoints"], 0)
        self.assertEqual([a["id"] for a in mythos.view(state)["choices"]], ["regain_composure"])
        with self.assertRaises(ValueError):
            mythos.step(state, "arrange_shutdown")
        with self.assertRaises(ValueError):
            mythos.narrative_step(state, {"kind": "abstract_elapsed", "minutes": 1,
                                         "basis": "Trying to bypass Delay", "accepted": True})
        recovered = mythos.step(state, "regain_composure")
        self.assertFalse(epistemic_shock.status(recovered))
        self.assertEqual(recovered["dxd"]["concerns"]["stress"], 30)
        self.assertEqual(recovered["dxd"]["injury"]["injury"], 0)
        self.assertEqual(recovered["dxd"]["morale"]["fear"], 0)
        mythos.verify(recovered)

    def test_guard_and_shock_challenge(self):
        state = fact(mythos.initial(SID, 42), "first")
        hidden = fact(state, "hidden", known=())
        for req in (request("hidden", 20), request("first", 20, root="hidden"),
                    request("first", 20, root="unresolved")):
            with self.assertRaises(ValueError):
                mythos.narrative_step(hidden, req)
        req = request("first", 10)
        req.pop("exposure")
        req.update(resolution="morale", morale={"kind":"fear", "trigger":"brutality"},
                   dice={"favor":0, "drama":0})
        with self.assertRaises(ValueError):
            mythos.narrative_step(state, req)
        req["morale"] = {"kind":"shock", "trigger":"amazement"}
        result = mythos.narrative_step(state, req)
        rolled = result["dxd"]["tests"][-1]["result"]
        self.assertEqual(result["dxd"]["epistemic_shock"][0]["stress"], max(0, -rolled["margin"]))
        self.assertEqual(result["dxd"]["morale"]["fear"], 0)
        with self.assertRaises(ValueError):
            adventure_xp.record(result, mythos.load(SID)[1], {
                "actor":"pc", "category":"Challenge", "test":1, "accomplishment":"Duplicate."})
        mythos.verify(result)

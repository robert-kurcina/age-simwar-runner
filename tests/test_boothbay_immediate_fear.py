"""D3b: qualify existing immediate Fear mechanics on a reviewed new profile."""
import copy
import unittest
from age_runtime.core import dxd_conditions, dxd_morale
from age_runtime.mythos import mythos, fear_behavior

SID = "boothbay-integrated-s36-dxd-fear"
BASE = "boothbay-integrated-s36-dxd-responsive"


def fact(state, name):
    return mythos.establish_step(state, {"gm_fact": {"id": "fact:" + name,
        "location": state["location"], "description": "A dangerous crossing requires a decision.",
        "basis": "Controlled fixture", "known_by": ["pc"]}})


def adjudicate(state, name, **fields):
    return mythos.narrative_step(state, {"kind": "native_adjudication", "fact": "fact:" + name,
        "basis": "Accepted local assessment", "stakes": "A meaningful outcome", "seconds": 10,
        "dice": {"favor": 0, "drama": 0}, **fields})


class BoothbayImmediateFearTests(unittest.TestCase):
    def test_source_and_grit(self):
        story, rules = mythos.load(SID)
        old_story, old_rules = mythos.load(BASE)
        self.assertEqual(story, old_story)
        self.assertEqual(rules.pop("compulsory_fear"), {"safety": {"Harbor Diner": {},
            "Sailor's Rest Boarding House": {}}, "nervous_all_tests": True})
        self.assertEqual(rules, old_rules)
        state = mythos.initial(SID, 42)
        self.assertEqual(state["dxd"]["skills"]["Grit"], 2)
        self.assertEqual(state["dxd"]["concerns"]["capacity"]["resilience"], 11)
        self.assertEqual(dxd_conditions.capacities(state["dxd"]["attributes"])["resilience"] + 2, 11)
        mythos.verify(state)
        for invalid in (False, 1, "true"):
            with self.assertRaises(ValueError):
                fear_behavior.validate({**rules, "compulsory_fear": {"safety": {"Harbor Diner": {}},
                    "nervous_all_tests": invalid}})

    def test_actual_bravery_and_ordinary_test(self):
        for seed, expected in ((1, True), (2, False)):
            for sid in (SID, BASE):
                state = fact(mythos.initial(sid, seed), "peril")
                before = copy.deepcopy(state)
                result = adjudicate(state, "peril", resolution="morale", morale={"kind": "bravery", "trigger": "harm"})
                self.assertEqual(state, before)
                self.assertEqual(result["last_result"]["success"], expected)
                self.assertEqual(result["dxd"]["tests"][-1]["components"]["skill"], 2)
                self.assertEqual(result["dxd"]["morale"]["fear"], int(not expected))
                state = fact(result, "next")
                state = adjudicate(state, "next", resolution="test", test={"attribute": "INT", "tn": 7,
                    "significance": "important", "decision": False})
                self.assertEqual(state["dxd"]["tests"][-1]["components"].get("fear_penalty_dice", 0),
                                 int(not expected and sid == SID))
                mythos.verify(state)
                if sid == SID:
                    stress = state["dxd"]["concerns"]["stress"]
                    state = mythos.step(state, "move:Harbor Diner")
                    self.assertEqual(state["dxd"]["morale"]["fear"], 0)
                    self.assertEqual(state["dxd"]["concerns"]["stress"], stress)
                    mythos.verify(state)

    def test_disordered_withdrawal_fixture(self):
        # Synthetic severe Fear control; not a claimed outcome of the Grit-2 PC's actual Test.
        state = mythos.initial(SID, 42)
        _, rules = mythos.load(SID)
        state["dxd"]["morale"]["fear"] = 2
        dxd_conditions.add(state["dxd"]["concerns"], stress=24)
        offers = {a["id"] for a in mythos.options(state, rules)}
        self.assertEqual(offers, {"move:Harbor Diner", "move:Sailor's Rest Boarding House"})
        before = copy.deepcopy(state)
        with self.assertRaises(ValueError):
            mythos.step(state, "observe")
        self.assertEqual(state, before)
        result = mythos.step(state, "move:Harbor Diner")
        self.assertEqual(result["dxd"]["morale"]["fear"], 0)
        self.assertEqual(result["dxd"]["concerns"]["stress"], 24)
        self.assertGreater(result["time"], state["time"])

    def test_shock_stress_and_grit_control(self):
        state = mythos.initial(SID, 42)
        morale, concerns = state["dxd"]["morale"], state["dxd"]["concerns"]
        # Native arithmetic fixtures: a failed Shock does not simply grant Fear;
        # Grit offsets newly acquired Fear tokens, not Stress or Weariness.
        rec = dxd_morale.apply(morale, concerns, kind="shock", trigger="amazement",
            result={"passed": False, "margin": -6, "dof": 1}, event="shock", turn=1, grit=2)
        self.assertEqual(rec["hesitation_combat_turns"], 2)
        self.assertEqual(concerns["stress"], 6)
        self.assertEqual(morale["fear"], 0)
        dxd_morale.apply(morale, concerns, kind="fear", trigger="injury",
            result={"passed": False, "margin": -6, "dof": 1}, event="injury", turn=2, grit=2)
        self.assertEqual(concerns["stress"], 12)
        self.assertEqual(concerns["weariness"], 1)
        self.assertEqual(morale["fear"], 0)

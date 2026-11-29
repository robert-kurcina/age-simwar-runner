"""Native support: authored eligibility, actual availability, separate dice/DM."""
import copy
import unittest
from age_runtime.mythos import mythos, morale_support


class MoraleSupportTests(unittest.TestCase):
    def test_same_character_two_categories_and_rally(self):
        story, rules = mythos.load("boothbay")
        state = mythos._initial("boothbay", 42, story, rules)
        nid = next(iter(state["npcs"]))
        npc = state["npcs"][nid]
        npc["location"] = state["location"]
        npc["skills"]["Leadership"] = 2
        hazard = {"support": {"friend": nid, "leader": nid, "rally": nid}}
        records = morale_support.gather(state, rules, hazard, lambda *a: True)
        self.assertEqual(sum(x["bonus"] for x in records), 2)
        self.assertEqual(sum(x["dm"] for x in records), 2)
        self.assertEqual(morale_support.gather(state, rules, hazard, lambda *a: False), [])
        npc["location"] = "elsewhere"
        self.assertEqual(morale_support.gather(state, rules, hazard, lambda *a: True), [])
        self.assertEqual(morale_support.gather(state, rules, {}, lambda *a: True), [])

    def test_support_flattens_and_fixed_dm_reaches_resolver(self):
        story, rules = mythos.load("boothbay")
        state = mythos._initial("boothbay", 42, story, rules)
        spec = {"attribute": "POW", "tn": 7, "fixed_dm": -3,
                "decision": True, "significance": "important", "morale_event": "fixture"}
        support = [{"role": "friend", "npc": "fixture", "bonus": 1, "dm": 0},
                   {"role": "rally", "npc": "fixture", "bonus": 0, "dm": 2}]
        from age_runtime.core import dxd_conditions
        dxd_conditions.add(state["dxd"]["concerns"], stress=state["dxd"]["concerns"]["capacity"]["resilience"])
        baseline = copy.deepcopy(state)
        mythos.resolve_dxd(baseline, rules, {"id": "fixture", "test": spec})
        mythos.resolve_dxd(state, rules, {"id": "fixture", "test": spec, "morale_support": support})
        a, b = baseline["dxd"]["tests"][-1], state["dxd"]["tests"][-1]
        self.assertEqual(b["inputs"]["dm"], a["inputs"]["dm"] + 2)
        self.assertEqual(b["net_penalty"], a["net_penalty"] - 1)
        self.assertEqual(b["morale_support"], support)
        self.assertEqual(state["dxd"]["concerns"], baseline["dxd"]["concerns"])

    def test_invalid_support_configuration(self):
        _, rules = mythos.load("boothbay")
        hazard = next(a["morale_success"] for a in rules["actions"] if "morale_success" in a)
        hazard["support"] = {"friend": "unknown"}
        with self.assertRaises(ValueError):
            morale_support.validate(rules)
        hazard["support"] = {"friend": next(iter(rules["npcs"])), "extra": next(iter(rules["npcs"]))}
        with self.assertRaises(ValueError):
            morale_support.validate(rules)

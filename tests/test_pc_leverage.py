"""Evidence-backed PC leverage pilot; no implicit bonus or invented source."""
import copy
import unittest
from datetime import datetime, timedelta

from age_runtime.mythos import mythos, pc_leverage, resolution


class PCLeverageTests(unittest.TestCase):
    def test_earned_target_scope_native_bonus_and_expiry(self):
        state = mythos.initial("boothbay-expanded", 17)
        _, rules = mythos.load("boothbay-expanded")
        pid, prop = next((k, v) for k, v in rules["propositions"].items()
                         if v["kind"] == "fact")
        target, other = list(state["npcs"])[:2]
        action = {"id": "pilot_social", "npc": target,
                  "test": {"attribute": "PRE", "interaction": "ordinary",
                           "tn": 12, "significance": "ordinary"}}
        rules["actions"].append(action)
        rules["pc_leverage"] = {"secret": {"proposition": pid, "target": target,
            "actions": ["pilot_social"], "bonus": 2, "spread_seconds": 3600}}
        pc_leverage.validate_rules(rules)
        self.assertFalse(pc_leverage.acquired(state, rules, "secret"))
        with self.assertRaises(ValueError):
            pc_leverage.apply(state, rules, action, "secret")
        state["flags"].append(prop["flag"])
        before = copy.deepcopy(state)
        self.assertEqual(pc_leverage.apply(state, rules, action, None), action)
        compiled = pc_leverage.apply(state, rules, action, "secret")
        self.assertEqual(compiled["pc_leverage"]["bonus"], 2)
        self.assertEqual(state, before)
        with self.assertRaises(ValueError):
            pc_leverage.apply(state, rules, dict(action, npc=other), "secret")
        state["dialogue"].append({"id": 1, "speaker": "pc", "listener": other,
                                 "proposition": pid, "asserts": True, "turn": state["turn"]})
        pc_leverage.expose(state, rules, {"kind": "leverage_exposure", "id": "secret", "claim": 1})
        self.assertTrue(pc_leverage.available(state, rules, "secret"))
        state["time"] = (datetime.fromisoformat(state["time"]) + timedelta(hours=1)).isoformat()
        self.assertFalse(pc_leverage.available(state, rules, "secret"))
        with self.assertRaises(ValueError):
            pc_leverage.apply(state, rules, action, "secret")
        with self.assertRaises(ValueError):
            pc_leverage.expose(state, rules, {"kind": "leverage_exposure", "id": "secret", "claim": 1})

"""Compiled resource previews: no mutations, no hidden spending and valid DXD caps."""
import copy
import unittest
from unittest.mock import patch

from age_runtime.mythos import mythos, dice_allocation, proposals


class CompiledResourcePreviewTests(unittest.TestCase):
    def setUp(self):
        self.story, self.rules = mythos.load("boothbay-expanded")
        self.rules = copy.deepcopy(self.rules)
        self.rules["player_dice_allocation"] = True
        self.rules["drama_dice"] = True

    def context(self, seed=17):
        with patch.object(mythos, "load", return_value=(self.story, self.rules)):
            return mythos.initial("boothbay-expanded", seed)

    def test_read_only_projection_and_compiled_local_methods(self):
        state = self.context()
        before = copy.deepcopy(state)
        with patch.object(mythos, "load", return_value=(self.story, self.rules)):
            first = mythos.view(state)
            second = mythos.view(state)
        self.assertEqual(first, second)
        self.assertEqual(state, before)
        self.assertIn("dice_options", first)
        caps = proposals.local_capabilities(state, self.rules, mythos.npc_available)
        tested = [c for c in caps if
                  proposals.compile_local(state, self.rules, {
                      "action": c["action"], "approach": c["approach"],
                      "intent": "Preview available method"}, mythos.npc_available).get("test")]
        for cap in tested:
            compiled = proposals.compile_local(state, self.rules, {
                "action": cap["action"], "approach": cap["approach"],
                "intent": "Preview available method"}, mythos.npc_available)
            expected = dice_allocation.limits(state, self.rules, compiled["test"])
            if any(expected.values()):
                self.assertTrue(any(
                    entry["action"] == cap["action"]
                    and entry.get("approach") == cap["approach"]
                    and entry["maximum"] == expected
                    for entry in first["dice_options"]))
        self.assertEqual(state, before)

    def test_psychology_limits_and_pending_boundary(self):
        state = self.context()
        state["dxd"]["drama"]["available"] = 2
        spec = {"attribute": "PRE", "significance": "critical"}
        allowed = dice_allocation.limits(state, self.rules, spec)
        self.assertEqual(allowed["drama"], min(
            2, __import__("age_runtime.core.dxd_drama", fromlist=["capacity"]).capacity(
                state["dxd"]["attributes"])))
        self.assertEqual(dice_allocation.limits(
            state, self.rules, {"attribute": "REF", "significance": "critical"})["drama"], 0)
        legal = [{"id": "synthetic_preview", "test": spec}]
        original = copy.deepcopy(state)
        result = dice_allocation.projection(state, self.rules, legal, mythos.npc_available)
        self.assertTrue(any(x["action"] == "synthetic_preview"
                            and x["reminder"] for x in result))
        self.assertEqual(state, original)
        state["pending_morale"] = {"sentinel": True}
        self.assertEqual(dice_allocation.projection(
            state, self.rules, legal, mythos.npc_available), [])

    def test_actual_allocation_requires_real_test_and_spends_only_on_execution(self):
        state = self.context()
        before = copy.deepcopy(state)
        with self.assertRaises(ValueError):
            dice_allocation.validate(state, self.rules,
                {"attribute": "REF", "significance": "critical"}, {"drama": 1})
        self.assertEqual(state, before)
        with patch.object(mythos, "load", return_value=(self.story, self.rules)):
            executed = mythos.step(state, "inspect_returning_catch", {
                "action": "inspect_returning_catch", "dice": {"favor": 0}})
            mythos.verify(executed)
        self.assertEqual(state, before)
        test = next(t for t in reversed(executed["dxd"]["tests"])
                    if t["action"] == "inspect_returning_catch")
        self.assertEqual(test["dice_allocation"], {"favor": 0, "drama": 0})
        self.assertEqual(test["drama_context"]["spent"], 0)
        self.assertEqual(executed["dxd"]["favor"], before["dxd"]["favor"])
        self.assertEqual(executed["dxd"]["drama"]["available"], before["dxd"]["drama"]["available"])


if __name__ == "__main__":
    unittest.main()

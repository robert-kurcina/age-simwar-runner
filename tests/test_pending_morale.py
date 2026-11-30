import copy
import unittest
from unittest.mock import patch
from age_runtime.mythos import mythos


class PendingMoraleTests(unittest.TestCase):
    def test_pending_resource_decision_and_replay(self):
        story, rules = mythos.load("boothbay-expanded")
        rules.update(drama_dice=True, player_dice_allocation=True, pending_morale_choice=True)
        action = next(a for a in rules["actions"] if a["id"] == "inspect_docks")
        hazard = next(a["morale_success"] for a in rules["actions"] if "morale_success" in a)
        action["morale_success"] = copy.deepcopy(hazard)
        with patch.object(mythos, "load", side_effect=lambda sid: (copy.deepcopy(story),copy.deepcopy(rules))):
            for seed in range(30):
                start = mythos.initial("boothbay-expanded", seed)
                state = mythos.step(start,"inspect_docks",{"action":"inspect_docks","dice":{"favor":0}})
                if state.get("pending_morale"):
                    break
            else:
                self.fail("No successful primary Test")
            mythos.verify(state)
            public = mythos.view(state)
            self.assertEqual(public["pending_test"]["kind"],"morale")
            self.assertNotIn("pending_morale",public)
            self.assertFalse(public["choices"])
            with self.assertRaises(ValueError):
                mythos.step(state,"observe")
            with self.assertRaises(ValueError):
                mythos.narrative_step(state,{"kind":"resolve_morale","dice":{"favor":99}})
            before = copy.deepcopy(state)
            finished = mythos.narrative_step(state,{"kind":"resolve_morale","dice":{"favor":1,"drama":0}})
            self.assertEqual(state,before)
            self.assertNotIn("pending_morale",finished)
            self.assertEqual(finished["time"],state["time"])
            self.assertEqual(finished["turn"],state["turn"])
            self.assertEqual(finished["dxd"]["favor"],state["dxd"]["favor"]-1)
            self.assertEqual(len(finished["dxd"]["tests"]),len(state["dxd"]["tests"])+1)
            with self.assertRaises(ValueError):
                mythos.narrative_step(finished,{"kind":"resolve_morale","dice":{"favor":1}})
            mythos.verify(finished)

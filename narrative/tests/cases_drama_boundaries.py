"""Opt-in Drama pacing boundaries; no automatic award or expenditure."""
import copy
import unittest
from unittest.mock import patch

from age_runtime.mythos import mythos, pacing, drama_awards


class DramaBoundaryTests(unittest.TestCase):
    def test_opt_in_scene_and_session_replay(self):
        story, rules = mythos.load("boothbay-expanded")
        rules["drama_dice"] = True
        with patch.object(mythos, "load", side_effect=lambda sid: (copy.deepcopy(story), copy.deepcopy(rules))):
            state = mythos.initial("boothbay-expanded", 17)
            self.assertEqual(state["dxd"]["drama"]["available"], 0)
            self.assertEqual(pacing.scene_instance(state), 0)
            frame = state["pacing"]["scene"]
            with self.assertRaises(ValueError):
                mythos.narrative_step(state, {"kind":"new_scene","id":frame,"basis":"No play yet"})
            state = mythos.narrative_step(state, {"kind":"open","id":"first","label":"Examine surroundings"})
            self.assertEqual(pacing.current(state)["opened_scene_instance"], 0)
            with self.assertRaises(ValueError):
                mythos.narrative_step(state, {"kind":"close_session","confirmation":"end game session"})
            state = mythos.narrative_step(state, {"kind":"complete","id":"first"})
            state = mythos.narrative_step(state, {"kind":"open","id":"second","label":"Another objective"})
            self.assertEqual(pacing.scene_instance(state), 0)
            state = mythos.narrative_step(state, {"kind":"abandon","id":"second"})
            state = mythos.step(state, "observe")
            frame = state["pacing"]["scene"]
            before = pacing.scene_instance(state)
            state = mythos.narrative_step(state, {"kind":"new_scene","id":frame,"basis":"A distinct later encounter"})
            self.assertEqual(pacing.scene_instance(state), before + 1)
            with self.assertRaises(ValueError):
                mythos.narrative_step(state, {"kind":"new_scene","id":frame,"basis":"Repeat"})
            snapshot = copy.deepcopy(state)
            request = {"kind":"close_session","confirmation":"end game session"}
            state = mythos.narrative_step(state, request)
            self.assertEqual(state["dxd"]["drama"]["session"], 1)
            self.assertEqual(state["time"], snapshot["time"])
            self.assertEqual(state["turn"], snapshot["turn"])
            with self.assertRaises(ValueError):
                mythos.narrative_step(state, request)
            mythos.verify(state)

    def test_resolved_voluntary_hook_award_and_session_expiry(self):
        story, rules = mythos.load("boothbay-expanded")
        rules["drama_dice"] = True
        rules["player_dice_allocation"] = True
        rules["voluntary_emphasis"] = True
        rules["automatic_emphasis"] = False
        action = next(a for a in rules["actions"]
                      if a.get("test") and a["location"] == rules["start_location"]
                      and not a.get("requires_flags") and not a.get("requires_any_flags")
                      and not a.get("requires_used") and not a.get("requires")
                      and a["test"].get("interaction") != "pivotal")
        aid = action["id"]
        rules["character_hooks"] = {"chosen_hook": {
            "fact":"Professional responsibility creates personal pressure.",
            "actions":[aid], "dm":-2, "emphasis":True}}
        rules["persistent_circumstances"] = {}
        with patch.object(mythos, "load", side_effect=lambda sid: (copy.deepcopy(story), copy.deepcopy(rules))):
            state = mythos.initial("boothbay-expanded", 17)
            state = mythos.narrative_step(state, {"kind":"open","id":"focus","label":"Investigate"})
            req = {"kind":"drama_award","test":0,"affordance":"character_hook"}
            with self.assertRaises(ValueError):
                mythos.narrative_step(state, req)
            normal = mythos.step(state, aid)
            self.assertFalse(any("character_hook" in c["affordances"] for c in drama_awards.candidates(normal)))
            state = mythos.step(state, aid, {"action":aid,"hook":"chosen_hook"})
            self.assertTrue(any(c["test"] == 0 and "character_hook" in c["affordances"]
                                for c in drama_awards.candidates(state)))
            with self.assertRaises(ValueError):
                mythos.narrative_step(state, dict(req, affordance="leverage"))
            before = copy.deepcopy(state)
            state = mythos.narrative_step(state, req)
            self.assertEqual(state["dxd"]["drama"]["available"], 1)
            self.assertEqual(state["time"], before["time"])
            self.assertEqual(state["turn"], before["turn"])
            self.assertFalse(drama_awards.candidates(state))
            with self.assertRaises(ValueError):
                mythos.narrative_step(state, req)
            # Branch from the earned pool: native explicit expenditure, not a
            # synthetic resource grant. The original branch tests expiry.
            if aid != "inspect_returning_catch":
                snapshot = copy.deepcopy(state)
                with self.assertRaises(ValueError):
                    mythos.step(state, "clear_dock_obstruction",
                                {"action":"clear_dock_obstruction","dice":{"drama":1}})
                with self.assertRaises(ValueError):
                    mythos.step(state, "inspect_returning_catch",
                                {"action":"inspect_returning_catch","dice":{"favor":2}})
                self.assertEqual(state, snapshot)
                spent = mythos.step(state, "inspect_returning_catch",
                                    {"action":"inspect_returning_catch","dice":{"favor":0,"drama":1}})
                self.assertEqual(spent["dxd"]["drama"]["available"],0)
                self.assertEqual(spent["dxd"]["favor"],state["dxd"]["favor"])
                test = next(t for t in reversed(spent["dxd"]["tests"]) if t["action"] == "inspect_returning_catch")
                self.assertEqual(test["inputs"]["base"],3)
                self.assertEqual(test["drama_context"]["spent"],1)
                mythos.verify(spent)
            state = mythos.narrative_step(state, {"kind":"complete","id":"focus"})
            state = mythos.narrative_step(state, {"kind":"close_session","confirmation":"end game session"})
            self.assertEqual(state["dxd"]["drama"]["available"], 0)
            mythos.verify(state)


if __name__ == "__main__":
    unittest.main()

"""Opt-in Drama pacing boundaries; no automatic award or expenditure."""
import copy
import unittest
from unittest.mock import patch

from age_runtime.mythos import mythos, pacing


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


if __name__ == "__main__":
    unittest.main()

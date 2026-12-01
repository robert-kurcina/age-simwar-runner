import copy
import json
import unittest
from pathlib import Path
from unittest.mock import patch
from age_runtime.mythos import mythos


class SealCandidateTests(unittest.TestCase):
    def test_contrasting_survey_and_withdrawal(self):
        root = Path(__file__).resolve().parents[1] / "docs/candidates"
        story = json.loads((root / "seal-story-candidate.json").read_text())["story_config"]
        rules = json.loads((root / "seal-rules-candidate.json").read_text())
        with patch.object(mythos, "load", side_effect=lambda sid: (copy.deepcopy(story), copy.deepcopy(rules))):
            initial = mythos.initial("seal-candidate", 42)
            mythos.verify(initial)
            self.assertEqual(initial["dxd"]["magic"]["living"]["maximum"], 14)
            state = initial
            for action in ("accept_survey", "inspect_seal", "inspect_gallery", "complete_survey"):
                state = mythos.step(state, action)
                mythos.verify(state)
            self.assertEqual(state["ending"]["reason"], "complete_survey")
            self.assertTrue(state["ending"]["compensation_earned"])
            self.assertEqual(state["resources"]["silver_pieces"], 10)
            self.assertEqual(state["ending"]["scores"], {})
            left = mythos.step(initial, "withdraw")
            mythos.verify(left)
            self.assertFalse(left["ending"]["compensation_earned"])
            self.assertEqual(left["resources"]["silver_pieces"], 0)
            self.assertNotIn("survey_completed", left["flags"])

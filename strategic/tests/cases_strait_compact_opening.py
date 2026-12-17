import json
from pathlib import Path
import unittest

from strategic.runtime import runner, institutional_memory
from strategic.runtime.observations import observe
from strategic.runtime.strategic_direction import state_only_staff_prompt


class StraitCompactOpeningTests(unittest.TestCase):
    def test_frozen_opening_scope_and_anchoring(self):
        root = Path(__file__).resolve().parents[2] / "strategic/scenarios/qualification"
        spec = json.loads((root / "strait-compact-s5a.json").read_text())
        opening = json.loads((root / "strait-compact-s5a-opening.json").read_text())
        state = runner.initialize(spec)
        state = runner.establish_context(spec, state, runner.digest(state), opening)
        self.assertEqual(spec["end_minute"], 48 * spec["turn_minutes"] + 1)
        self.assertEqual(len(spec["actors"]), 6)
        for actor in spec["actors"]:
            view = observe(spec, state, actor)
            self.assertIn("inc:convention", view["established_context"])
            self.assertIn("inc:" + actor, view["established_context"])
            for other in spec["actors"]:
                if other != actor:
                    self.assertNotIn("inc:" + other, view["established_context"])
        state = runner.communicate(spec, state, "league", runner.digest(state),
            {"id": "test-private-inquiry", "recipients": ["ridge"],
             "claim": "Would you consider a separate feasibility survey?"})
        state = runner.communicate(spec, state, "guild", runner.digest(state),
            {"id": "test-conditional-offer", "recipients": ["maris"],
             "claim": "Inspection requires compensation; no staffing commitment."})
        state = runner.advance(spec, state)
        runner.verify_checkpoint(spec, state)
        before = runner.digest(state)
        prompt = state_only_staff_prompt(spec, state, "maris", initiative="maris")
        self.assertIn("test-conditional-offer", prompt)
        self.assertNotIn("test-private-inquiry", prompt)
        recall = institutional_memory.recall(observe(spec, state, "maris"), "guild")
        self.assertEqual([c["id"] for c in recall["communications"]],
                         ["test-conditional-offer"])
        self.assertEqual(runner.digest(state), before)
        # Scope and replay only: a conditional communication is not actual consent.

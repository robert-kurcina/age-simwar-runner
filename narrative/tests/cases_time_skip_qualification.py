"""Phase II.T2: deterministic bounded-time qualification (not player-led UAT)."""

import copy
import unittest
from datetime import datetime

from age_runtime.mythos import mythos


class TimeSkipBoundaryQualification(unittest.TestCase):
    def test_long_wait_is_only_a_sequence_of_legal_native_actions(self):
        initial = mythos.initial("boothbay-integrated", 42)
        untouched = copy.deepcopy(initial)
        request = {"mode": "waiting", "minutes": 720, "accepted_wait": True}
        result, report = mythos.time_skip_step(initial, request)
        self.assertEqual(initial, untouched)
        self.assertEqual(report["mode"], "waiting")
        self.assertEqual(report["requested_seconds"], 720 * 60)
        self.assertEqual(report["started"], initial["time"])
        self.assertEqual(report["ended"], result["time"])
        elapsed = int((datetime.fromisoformat(result["time"]) -
                       datetime.fromisoformat(initial["time"])).total_seconds())
        self.assertEqual(report["elapsed_seconds"], elapsed)
        self.assertGreater(elapsed, 0)
        self.assertLessEqual(elapsed, report["requested_seconds"])
        self.assertGreater(report["operations"], 0)
        self.assertLessEqual(report["operations"], 48)
        actions = result["history"][len(initial["history"]):]
        self.assertEqual(len(actions), report["operations"])
        self.assertTrue(all(isinstance(a, str) and a.startswith("wait:")
                            for a in actions))
        manual = copy.deepcopy(initial)
        for action in actions:
            manual = mythos.step(manual, action)
        self.assertEqual(result, manual)
        self.assertIn(report["stop"], {
            "duration_reached", "operation_limit", "no_fitting_activity",
            "activity_changed", "terminal", "pending_decision",
            "interruption", "observation", "choices_changed", "horizon",
        })
        self.assertNotIn("event_ids", report)
        self.assertNotIn("private_events", report)
        mythos.verify(result)


if __name__ == "__main__":
    unittest.main()

import copy
import unittest

from age_runtime.mythos import events


class DramaticTimingTests(unittest.TestCase):
    def fixture(self):
        rules = {"gm_proposals": True, "event_clocks": {
            "pressure": {"interval_seconds": 100, "segments": 2,
                         "grant": ["consequence"], "source": "pressure",
                         "name": "Pressure", "requires_flags": ["cause"]}}}
        state = {"ending": None, "flags": ["cause"], "location": "here",
                 "time": "1926-08-28T08:00:00", "observations": [],
                 "narrative_events": {"clocks": {"pressure": {
                     "marks": 0, "seconds": 0, "resolved": False}}, "ledger": []}}
        return state, rules

    def adjust(self, state, rules, seconds):
        events.timing_adjustment(state, rules, {
            "clock": "pressure", "seconds": seconds, "basis": "Causal variation"})

    def test_delay_and_acceleration(self):
        for delta in (-50, 50):
            with self.subTest(delta=delta):
                state, rules = self.fixture()
                events.advance_time(state, rules, 20)
                self.adjust(state, rules, delta)
                self.assertEqual(events.next_boundary(state, rules), 80 + delta)
                self.assertNotIn("consequence", state["flags"])
                events.advance_time(state, rules, 79 + delta)
                self.assertEqual(events.next_boundary(state, rules), 1)
                events.advance_time(state, rules, 1)
                self.assertEqual(events.next_boundary(state, rules), 100)
                events.advance_time(state, rules, 100)
                self.assertIn("consequence", state["flags"])
                self.assertIsNone(events.next_boundary(state, rules))
                with self.assertRaises(ValueError):
                    self.adjust(state, rules, 1)

    def test_rejections_are_atomic(self):
        for alteration, delta in (("visible", 10), ("triggers", 10),
                                  ("personal_actor", 10), ("inactive", 10),
                                  ("none", 51), ("none", 0)):
            state, rules = self.fixture()
            if alteration == "inactive":
                state["flags"] = []
            elif alteration != "none":
                rules["event_clocks"]["pressure"][alteration] = True
            before = copy.deepcopy(state)
            with self.assertRaises(ValueError):
                self.adjust(state, rules, delta)
            self.assertEqual(state, before)

    def test_once_and_paused_eligibility(self):
        state, rules = self.fixture()
        self.adjust(state, rules, 50)
        before = copy.deepcopy(state)
        with self.assertRaises(ValueError):
            self.adjust(state, rules, -50)
        self.assertEqual(state, before)
        state["flags"] = []
        events.advance_time(state, rules, 1000)
        self.assertIsNone(events.next_boundary(state, rules))
        state["flags"] = ["cause"]
        self.assertEqual(events.next_boundary(state, rules), 150)

    def test_unadjusted_baseline(self):
        state, rules = self.fixture()
        events.advance_time(state, rules, 125)
        self.assertEqual(events.next_boundary(state, rules), 75)
        events.advance_time(state, rules, 75)
        self.assertIn("consequence", state["flags"])

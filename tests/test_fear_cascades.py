import unittest
from age_runtime.mythos import events, fear_cascades


class FearCascadeTests(unittest.TestCase):
    def fixture(self):
        rules = {"locations": ["shore", "town"], "actions": [],
                 "event_clocks": {
                     "receipt": {"name": "Inquiry", "source": "official", "segments": 1,
                                 "interval_seconds": 60, "requires_flags": ["report_received"],
                                 "grant": ["inquiry"], "excludes_flags": ["withdrawn"]},
                     "referral": {"name": "Review", "source": "official", "segments": 1,
                                  "interval_seconds": 120, "requires_flags": ["inquiry"],
                                  "grant": ["review_due"]}},
                 "fear_cascades": {"version": 1, "nodes": {key: {
                     "domain": "institution", "actor": "official", "basis": "fixture",
                     "gm_review": "review evidence"} for key in ("receipt", "referral")}}}
        state = {"flags": [], "time": "1927-10-13T08:00:00",
                 "location": "town", "observations": [], "ending": None,
                 "narrative_events": events.initial(rules)}
        return rules, state

    def test_cascade_and_nonretroactive_delay(self):
        rules, state = self.fixture()
        events.advance_time(state, rules, 60)
        self.assertEqual(state["flags"], [])
        state["flags"].append("report_received")
        events.advance_time(state, rules, 60)
        self.assertIn("inquiry", state["flags"])
        self.assertNotIn("review_due", state["flags"])
        nodes = fear_cascades.projection(state, rules)["nodes"]
        self.assertEqual(nodes[1]["depends_on"], ["receipt"])
        self.assertEqual(nodes[1]["next_mark_seconds"], 120)
        events.advance_time(state, rules, 120)
        self.assertIn("review_due", state["flags"])
        self.assertEqual(state["observations"], [])
        self.assertEqual(events.projection(state, rules)["clocks"], [])

    def test_blocked_and_terminal(self):
        rules, state = self.fixture()
        state["flags"].extend(["report_received", "withdrawn"])
        events.advance_time(state, rules, 60)
        self.assertEqual(fear_cascades.projection(state, rules)["nodes"][0]["status"], "blocked")
        self.assertNotIn("inquiry", state["flags"])
        state["ending"] = "terminal"
        self.assertIsNone(fear_cascades.projection(state, rules))

    def test_reject_cycle_and_pc_location_dependency(self):
        rules, _ = self.fixture()
        rules["event_clocks"]["receipt"]["requires_flags"].append("review_due")
        with self.assertRaises(ValueError):
            fear_cascades.validate(rules)
        rules["event_clocks"]["receipt"]["requires_flags"].remove("review_due")
        rules["event_clocks"]["receipt"]["locations"] = ["town"]
        with self.assertRaises(ValueError):
            fear_cascades.validate(rules)

"""Personal clocks stop for incapacitated actors; independent effects continue."""
import unittest
from age_runtime.core import dxd_injury
from age_runtime.mythos import events


class PersonalClockTests(unittest.TestCase):
    def test_personal_and_independent_clocks(self):
        common = {"name": "Qualification", "source": "Authored cause",
                  "segments": 1, "interval_seconds": 60}
        rules = {"locations": ["Dock"], "actions": [], "native_npc_injury": ["vane"],
                 "event_clocks": {
                     "personal": dict(common, personal_actor="vane", grant=["personal_done"]),
                     "independent": dict(common, grant=["message_arrived"])}}
        for injured in (False, True):
            injury = dxd_injury.initial(12, 12, 2)
            if injured:
                dxd_injury.apply(injury, 36)
            state = {"flags": [], "location": "Dock", "time": "1927-10-13T08:00:00",
                     "npcs": {"vane": {"injury": injury}}, "observations": [],
                     "narrative_events": events.initial(rules)}
            events.advance_time(state, rules, 60)
            self.assertIn("message_arrived", state["flags"])
            self.assertEqual("personal_done" in state["flags"], not injured)
            self.assertIsNone(events.next_boundary(state, rules))
        rules["event_clocks"]["personal"]["personal_actor"] = "unknown"
        with self.assertRaises(ValueError):
            events.initial(rules)

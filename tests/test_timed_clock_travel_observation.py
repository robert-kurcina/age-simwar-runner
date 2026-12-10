"""Local timed clock observations do not follow a traveler from the origin."""
import copy
import os
import tempfile
import unittest
from unittest.mock import patch

from age_runtime.mythos import admission, events, mythos

BASE = "boothbay-integrated-s36-dxd-crucible-xp"
POLICY = {"timed_clock_observation_policy": "anchored_v1"}


class TimedClockTravelObservationTests(unittest.TestCase):
    def test_actual_route_and_local_response(self):
        story, rules = mythos.load(BASE)
        self.assertNotIn("timed_clock_observation_policy", rules)
        candidate = {"version": 2, "base": BASE, "opening": rules["opening"]}
        with tempfile.TemporaryDirectory() as folder, patch.dict(
                os.environ, {"AGE_ADMITTED_SCENARIOS": folder}):
            sid = admission.admit(dict(candidate, **POLICY))
            self.assertEqual(admission.admit(dict(candidate, **POLICY)), sid)
            self.assertEqual(admission.load(sid), (story, dict(rules, **POLICY)))
            legacy_sid = admission.admit(candidate)
            self.assertEqual(admission.load(legacy_sid), (story, rules))
            for bad in (dict(candidate, timed_clock_observation_policy=True),
                        dict(candidate, timed_clock_observation_policy="other"),
                        dict(candidate, version=1, **POLICY)):
                with self.assertRaises(ValueError):
                    admission.admit(bad)

            def departure(profile):
                state = mythos.initial(profile, 20261209)
                state = mythos.step(state, "inspect_returning_catch", {
                    "action": "inspect_returning_catch", "dice": {"favor": 0, "drama": 0}})
                for action in ("wait:60", "wait:10"):
                    state = mythos.step(state, action)
                self.assertEqual(state["time"], "1927-10-13T09:30:00")
                return state

            legacy, fixed = departure(BASE), departure(sid)
            before = copy.deepcopy(fixed)
            direct = mythos.step(fixed, "move:Lighthouse (Western Point)")
            old = mythos.step(legacy, "move:Lighthouse (Western Point)")
            self.assertEqual(fixed, before)
            segmented = fixed
            for action in ("move:Harbor Diner", "move:Sailor's Rest Boarding House",
                           "move:Lighthouse (Western Point)"):
                segmented = mythos.step(segmented, action)
            self.assertEqual(direct["time"], "1927-10-13T10:15:00")
            self.assertEqual(direct["location"], segmented["location"])
            for result in (old, segmented):
                for key in ("time", "flags", "narrative_events"):
                    self.assertEqual(direct[key], result[key])
                self.assertEqual(direct["dxd"]["tests"], result["dxd"]["tests"])
            self.assertEqual(len(old["observations"][len(legacy["observations"]):]), 6)
            self.assertEqual(direct["observations"], fixed["observations"])
            self.assertEqual(direct["observations"], segmented["observations"])
            local = mythos.step(fixed, "wait:30")
            self.assertEqual(local["time"], "1927-10-13T09:40:00")
            self.assertIn(rules["event_clocks"]["lower_landing_failure"]["observation"],
                          local["observations"][len(fixed["observations"]):])
            self.assertEqual(local["last_result"]["interrupted"], "event")
            for state in (old, direct, segmented, local):
                mythos.verify(state)

    def test_observation_scope_only(self):
        clock = {"name": "fixture", "source": "fixture", "segments": 1,
                 "interval_seconds": 60, "grant": ["world_changed"],
                 "observation": "local observation", "visibility": {"locations": ["dock"]}}
        rules = {"locations": ["dock", "other"], "actions": [], "activity": {"fixture": True},
                 "spatial": {"fixture": True}, "event_clocks": {"local": clock,
                 "unscoped": dict(clock, grant=["unscoped_changed"], visibility={},
                                  observation="unscoped observation")},
                 "clock_response_windows": ["local"], **POLICY}
        initial = {"location": "dock", "time": "1927-10-13T09:40:00", "flags": [],
                   "observations": [], "narrative_events": events.initial(rules)}
        travel, local = copy.deepcopy(initial), copy.deepcopy(initial)
        self.assertFalse(events.advance_time(travel, rules, 60, in_transit=True))
        self.assertTrue(events.advance_time(local, rules, 60))
        self.assertEqual(travel["flags"], local["flags"])
        self.assertEqual(travel["narrative_events"], local["narrative_events"])
        self.assertEqual(travel["observations"], ["unscoped observation"])
        self.assertEqual(local["observations"], ["local observation", "unscoped observation"])
        for bad in (dict(rules, timed_clock_observation_policy=False),
                    dict(rules, activity={}), dict(rules, spatial={})):
            with self.assertRaises(ValueError):
                events.initial(bad)

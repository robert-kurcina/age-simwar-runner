"""G4: reviewed local response windows on existing physical profiles."""
import copy
import unittest

from age_runtime.mythos import admission, events, mythos


PROFILES = (
    ("last-dry-road-s24-dxd", ("mat_release", "landing_loss")),
    ("last-dry-road-relief-s24-dxd", ("mat_release", "landing_loss")),
    ("ram-island-revised-s24-dxd", ("tender_grounding", "tender_response")),
    ("castine-revised-s24-dxd", ("named_dispatch", "anonymous_dispatch")),
)


class PortableResponseWindowsTests(unittest.TestCase):
    def test_exact_source_delta_and_native_readiness(self):
        for prefix, windows in PROFILES:
            with self.subTest(prefix=prefix):
                old, new = prefix + "-cumulative", prefix + "-responsive"
                story, rules = mythos.load(old)
                new_story, new_rules = mythos.load(new)
                self.assertEqual(new_story, story)
                self.assertEqual(new_rules["clock_response_windows"], list(windows))
                admission.validate_native_baseline(new_rules)
                self.assertEqual({k: v for k, v in new_rules.items()
                                  if k != "clock_response_windows"}, rules)
                legacy, current = mythos.initial(old, 42), mythos.initial(new, 42)
                self.assertNotEqual(legacy["source"], current["source"])
                self.assertEqual(legacy["dxd"], current["dxd"])
                mythos.verify(legacy)
                mythos.verify(current)

    def test_local_and_offscreen_actual_clock_bindings(self):
        # Clock-level fixture, not a replayable playthrough. Use the actual
        # authored clock, with its own prerequisites and observation scopes.
        for prefix, windows in PROFILES:
            _, rules = mythos.load(prefix + "-responsive")
            for key in windows:
                cfg = rules["event_clocks"][key]
                location = cfg["visibility"]["locations"][0]
                other = next(l for l in rules["locations"]
                             if l not in cfg["visibility"]["locations"])
                for loc in (location, other):
                    with self.subTest(prefix=prefix, clock=key, location=loc):
                        state = {"location": loc, "flags": list(cfg.get("requires_flags", [])),
                                 "time": rules["start"], "observations": [],
                                 "narrative_events": events.initial(rules)}
                        # Isolate the selected clock from independent clocks
                        # without changing its own timing or effect.
                        for k, clock in state["narrative_events"]["clocks"].items():
                            if k != key:
                                clock["resolved"] = True
                        self.assertEqual(events.advance_time(state, rules, cfg["interval_seconds"]),
                                         loc == location)
                        self.assertTrue(set(cfg["grant"]) <= set(state["flags"]))
                        self.assertEqual(cfg["observation"] in state["observations"], loc == location)
                        self.assertTrue(state["narrative_events"]["clocks"][key]["resolved"])
                if cfg.get("excludes_flags"):
                    state = {"location": location, "flags": list(cfg.get("requires_flags", []))
                             + [cfg["excludes_flags"][0]], "time": rules["start"],
                             "observations": [], "narrative_events": events.initial(rules)}
                    for k, clock in state["narrative_events"]["clocks"].items():
                        if k != key:
                            clock["resolved"] = True
                    self.assertFalse(events.advance_time(state, rules, cfg["interval_seconds"]))
                    self.assertFalse(state["narrative_events"]["clocks"][key]["resolved"])
                    self.assertNotIn(cfg["observation"], state["observations"])

    def test_relief_live_clock_return_and_independent_followthrough(self):
        def prefix(sid):
            state = mythos.initial(sid, 17)
            for action in ("wait:120", "wait:30", "inspect_landing_mat"):
                state = mythos.step(state, action)
            return state

        current = prefix("last-dry-road-relief-s24-dxd-responsive")
        before = copy.deepcopy(current)
        current = mythos.step(current, "wait:120")
        self.assertEqual(current["time"], "1927-10-24T11:30:00")
        self.assertIn("mat_released", current["flags"])
        self.assertNotIn("landing_obstructed", current["flags"])
        self.assertEqual(current["last_result"]["interrupted"], "event")
        self.assertNotIn("mat_released", before["flags"])
        mythos.verify(current)
        current = mythos.step(current, "prepare_alternate_delivery")
        self.assertIn("alternate_delivery_prepared", current["flags"])
        self.assertNotIn("landing_obstructed", current["flags"])
        current = mythos.step(current, "wait:60")
        self.assertIn("landing_obstructed", current["flags"])
        self.assertEqual(current["time"], "1927-10-24T12:00:00")
        mythos.verify(current)

        old = mythos.step(prefix("last-dry-road-relief-s24-dxd-cumulative"), "wait:120")
        self.assertIn("mat_released", old["flags"])
        self.assertIn("landing_obstructed", old["flags"])
        self.assertGreater(old["time"], "1927-10-24T12:00:00")
        mythos.verify(old)


if __name__ == "__main__":
    unittest.main()

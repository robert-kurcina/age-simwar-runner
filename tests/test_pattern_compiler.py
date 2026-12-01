"""Compare generated clock behavior to the authored harbor baseline."""
import copy
import unittest

from age_runtime.mythos import events, mythos, pattern_compiler


def boothbay_binding(rules):
    p = rules["event_clocks"]["crew_route"]
    f = rules["event_clocks"]["lower_landing_failure"]
    return {
        "id": "landing", "hazard": "fouled_landing",
        "agreement": "landing_crew_warned", "effective": "crew_clear_landing",
        "disaster": "lower_landing_failed", "additional_losses": ["landing_worker_dead"],
        "precaution": {"name": p["name"], "source": p["source"], "seconds": 1800},
        "failure": {"name": f["name"], "source": f["source"], "seconds": 7200,
                    "observation": f["observation"], "location": "Harbor Docks"},
    }


class CatastropheCompilerTests(unittest.TestCase):
    def setUp(self):
        _, self.rules = mythos.load("boothbay-integrated")
        self.binding = boothbay_binding(self.rules)

    def compile(self, binding=None, **kwargs):
        return pattern_compiler.compile_catastrophe(
            self.binding if binding is None else binding,
            locations=self.rules["locations"], **kwargs)

    def test_exact_clock_equivalence_and_boundary_behavior(self):
        generated = self.compile()
        originals = self.rules["event_clocks"]
        self.assertEqual(generated["landing_precaution"], originals["crew_route"])
        self.assertEqual(generated["landing_failure"], originals["lower_landing_failure"])
        # Map the generated names for exact isolated ledger comparison.
        clocks = {"crew_route": generated["landing_precaution"],
                  "lower_landing_failure": generated["landing_failure"]}
        baseline = {"event_clocks": {k: originals[k] for k in clocks}}
        compiled = {"event_clocks": clocks}
        for warn_at in (None, 0, 5399, 5400, 5401):
            for location in ("Harbor Docks", "Harbor Diner"):
                state = mythos.initial("boothbay-integrated", 42)
                state["location"] = location
                state["flags"].append("fouled_landing")
                a, b = copy.deepcopy(state), copy.deepcopy(state)
                for elapsed in (0, 5399, 5400, 5401, 7199, 7200):
                    if elapsed == warn_at:
                        for current in (a, b):
                            current["flags"].append("landing_crew_warned")
                    stop = {0: 5399, 5399: 5400, 5400: 5401, 5401: 7199,
                            7199: 7200, 7200: 7201}[elapsed]
                    # Split at each native boundary; do not bulk-advance past a mark.
                    for current, cfg in ((a, baseline), (b, compiled)):
                        remaining = stop - elapsed
                        while remaining:
                            span = min(remaining, events.next_boundary(current, cfg) or remaining)
                            events.advance_time(current, cfg, span)
                            remaining -= span
                    self.assertEqual(a, b)
                failed = warn_at is None or warn_at >= 5400
                self.assertEqual("lower_landing_failed" in b["flags"], failed)
                self.assertEqual("landing_worker_dead" in b["flags"], failed)
                self.assertEqual(bool(b["observations"]), failed and location == "Harbor Docks")

    def test_invalid_bindings(self):
        for key, value in (("id", "../escape"), ("agreement", "fouled_landing"),
                           ("additional_losses", ["lower_landing_failed"]),
                           ("additional_losses", "loss"), ("rules", {})):
            candidate = copy.deepcopy(self.binding)
            candidate[key] = value
            with self.assertRaises(ValueError):
                self.compile(candidate)
        for key, value in (("seconds", True), ("seconds", 0), ("location", "unknown")):
            candidate = copy.deepcopy(self.binding)
            candidate["failure"][key] = value
            with self.assertRaises(ValueError):
                self.compile(candidate)
        with self.assertRaises(ValueError):
            self.compile(existing_clock_ids=["landing_failure"])

    def test_non_boothbay_binding(self):
        binding = {
            "id": "pump", "hazard": "pump_overheat", "agreement": "shutdown_order",
            "effective": "pump_stopped", "disaster": "pump_failed", "additional_losses": [],
            "precaution": {"name": "Shutdown", "source": "Operator", "seconds": 60},
            "failure": {"name": "Pump fails", "source": "Continued operation",
                        "seconds": 300, "observation": "The pump stops abruptly.",
                        "location": "Plant"},
        }
        clocks = pattern_compiler.compile_catastrophe(binding, locations=["Plant"])
        self.assertEqual(clocks["pump_failure"]["excludes_flags"], ["pump_stopped"])
        self.assertEqual(clocks["pump_precaution"]["grant"], ["pump_stopped"])

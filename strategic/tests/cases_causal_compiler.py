import copy
import json
import unittest
from pathlib import Path

from strategic.runtime import runner
from strategic.runtime.causal_compiler import compile_causal_pattern


class CausalCompilerTests(unittest.TestCase):
    def setUp(self):
        self.s = json.loads((Path(__file__).resolve().parents[2] /
                             "strategic/scenarios/quarterly-matrix-synthetic.json").read_text())
        t = self.s["turn_minutes"]
        self.stages = [
            {"id": "disruption", "minute": t, "participant": "patron_a",
             "requires": [{"key": "transit_access", "at_most": 5}],
             "updates": {"network_cohesion": -2}, "after": []},
            {"id": "fragmentation", "minute": 2*t, "participant": "patron_a",
             "requires": [{"key": "network_cohesion", "at_most": 3}],
             "updates": {"local_autonomy": 2}, "after": ["disruption"]},
            {"id": "cooperation", "minute": 2*t, "participant": "patron_a",
             "requires": [{"key": "transit_access", "at_least": 7}],
             "updates": {"regional_security": 2}, "after": []},
        ]

    def run_two(self, s, intervene=False):
        state = runner.initialize(s)
        if intervene:
            state = runner.submit_request(s, state, "patron_a",
                                          {"action": "patron_a_routes"})
        for _ in range(2):
            for actor in s["model_factions"]:
                packet = runner.faction_packet(s, state, actor)
                state = runner.accept_faction_choice(s, state, actor, packet,
                    {"packet_id": packet["packet_id"], "action": None})
            state = runner.advance(s, state)
            runner.verify_checkpoint(s, state)
        return state

    def test_prevention_and_convergence(self):
        original = copy.deepcopy(self.s)
        patterns = copy.deepcopy(self.stages)
        candidate = compile_causal_pattern(self.s, self.stages)
        self.assertEqual(self.s, original)
        self.assertEqual(self.stages, patterns)
        self.assertEqual({k:v for k,v in candidate.items() if k != "dependent_events"},
                         original)
        self.assertTrue(all("after" not in e for e in candidate["dependent_events"]))
        adverse = self.run_two(candidate)
        prevented = self.run_two(candidate, True)
        baseline = self.run_two(self.s)
        baseline_intervention = self.run_two(self.s, True)
        self.assertEqual(adverse["values"]["network_cohesion"], 3)
        self.assertEqual(adverse["values"]["local_autonomy"], 7)
        self.assertEqual(prevented["values"]["network_cohesion"], 5)
        self.assertEqual(prevented["values"]["local_autonomy"], 5)
        self.assertEqual(prevented["values"]["regional_security"], 6)
        self.assertEqual(baseline["values"]["network_cohesion"], 5)
        self.assertEqual(baseline_intervention["values"]["regional_security"], 4)
        for actual, control in ((adverse, baseline), (prevented, baseline_intervention)):
            for k in self.s["initial"].keys() - self.s["matrix_properties"].keys():
                self.assertEqual(actual["values"][k], control["values"][k])
        outcomes = {e["id"]: e["outcome"] for e in prevented["background_events"]}
        self.assertEqual(outcomes["disruption"], "prerequisite_unmet")
        self.assertEqual(outcomes["fragmentation"], "prerequisite_unmet")
        self.assertEqual(outcomes["cooperation"], "completed")

    def test_invalid_bindings_are_atomic(self):
        first = self.stages[0]
        for change in (
            {"participant": "unknown"},
            {"minute": self.s["end_minute"] + 1},
            {"minute": 1},
            {"requires": [{"key": "transit_access", "at_most": 11}]},
            {"requires": [{"key": "patron_b_free", "at_most": 5}]},
            {"updates": {"patron_a_free": -1}},
            {"updates": {"network_cohesion": -11}},
            {"after": ["missing"]},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                compile_causal_pattern(self.s, [{**first, **change}])
        for second in (
            {**first},
            {**self.stages[1], "minute": first["minute"]},
            {**self.stages[1], "after": ["cooperation"]},
            {**self.stages[2], "minute": first["minute"],
             "updates": {"network_cohesion": 1}},
        ):
            with self.assertRaises(ValueError):
                compile_causal_pattern(self.s, [first, second])
        self.assertNotIn("dependent_events", self.s)

    def test_different_bindings_and_interval(self):
        # A renamed, rescaled synthetic candidate; not an independent campaign.
        replacements = {"patron_a": "council", "transit_access": "water_access",
                        "network_cohesion": "public_trust",
                        "regional_security": "service_reliability",
                        "local_autonomy": "district_discretion"}
        def rename(value):
            if isinstance(value, str):
                for old, new in replacements.items():
                    value = value.replace(old, new)
                return value
            if isinstance(value, list):
                return [rename(v) for v in value]
            if isinstance(value, dict):
                return {rename(k): rename(v) for k, v in value.items()}
            return value
        s = rename(self.s)
        s["turn_minutes"] //= 2
        s["end_minute"] //= 2
        for flow in s["stock_flows"]:
            flow["minute"] //= 2
        stages = rename(self.stages)
        for stage in stages:
            stage["minute"] //= 2
        candidate = compile_causal_pattern(s, stages)
        state = runner.initialize(candidate)
        for _ in range(2):
            for actor in candidate["model_factions"]:
                packet = runner.faction_packet(candidate, state, actor)
                state = runner.accept_faction_choice(candidate, state, actor, packet,
                    {"packet_id": packet["packet_id"], "action": None})
            state = runner.advance(candidate, state)
            runner.verify_checkpoint(candidate, state)
        self.assertEqual(state["values"]["public_trust"], 3)
        self.assertEqual(state["values"]["district_discretion"], 7)

import copy
import json
import unittest
from pathlib import Path

from strategic.runtime import runner
from strategic.runtime.observations import observe
from strategic.runtime.institutional_memory import recall


class DynamicDevelopmentTests(unittest.TestCase):
    def setUp(self):
        self.s = json.loads((Path(__file__).resolve().parents[2] /
                             "strategic/scenarios/quarterly-matrix-synthetic.json").read_text())
        self.s["dynamic_developments"] = True
        self.t = self.s["turn_minutes"]
        self.command = {"stage": {"id": "dsc:disruption", "minute": 2*self.t,
            "participant": "patron_a", "requires": [{"key": "transit_access", "at_most": 5}],
            "updates": {"network_cohesion": -2}, "after": []},
            "description": "Transport disruption strains local coordination.",
            "basis": "Synthetic independent process with conditional exposure.",
            "concern": "Environmental"}

    def advance(self, state):
        for actor in self.s["model_factions"]:
            p = runner.faction_packet(self.s, state, actor)
            state = runner.accept_faction_choice(self.s, state, actor, p,
                {"packet_id": p["packet_id"], "action": None})
        state = runner.advance(self.s, state)
        runner.verify_checkpoint(self.s, state)
        return state

    def schedule(self, state, command=None):
        return runner.schedule_development(self.s, state, runner.digest(state),
            self.command if command is None else command)

    def test_prospective_admission_and_prevention(self):
        initial = copy.deepcopy(self.s)
        state = self.advance(runner.initialize(self.s))
        before = copy.deepcopy(state)
        packet = runner.faction_packet(self.s, state, "patron_b")
        scheduled = self.schedule(state)
        self.assertEqual(self.s, initial)
        self.assertEqual(state, before)
        self.assertEqual(scheduled["scenario"], state["scenario"])
        self.assertEqual(scheduled["values"], state["values"])
        self.assertEqual(scheduled["ledger"], state["ledger"])
        self.assertEqual(observe(self.s, scheduled, "patron_a"),
                         observe(self.s, state, "patron_a"))
        self.assertEqual(runner.faction_packet(self.s, scheduled, "patron_b"), packet)
        resumed = json.loads(json.dumps(scheduled))
        runner.verify_checkpoint(self.s, resumed)
        adverse = self.advance(resumed)
        prevented = self.advance(runner.submit_request(self.s, resumed, "patron_a",
                                                        {"action": "patron_a_routes"}))
        self.assertEqual(adverse["values"]["network_cohesion"], 3)
        self.assertEqual(prevented["values"]["network_cohesion"], 5)
        self.assertEqual(prevented["values"]["transit_access"], 7)
        own = recall(observe(self.s, adverse, "patron_a"))["matrix_development_history"]
        self.assertEqual(own[0]["description"], self.command["description"])
        self.assertNotIn("basis", own[0])
        self.assertEqual(recall(observe(self.s, adverse, "patron_b"))["matrix_development_history"], [])
        self.assertNotIn("description", recall(observe(self.s, prevented, "patron_a"))
                         ["matrix_development_history"][0])
        self.assertEqual(self.advance(adverse)["values"]["network_cohesion"], 3)

    def test_rejection_and_later_convergence(self):
        state = self.advance(runner.initialize(self.s))
        before = copy.deepcopy(state)
        for change in ({"minute": self.t}, {"minute": 2*self.t+1},
                       {"id": "not-reserved"}, {"updates": {"patron_a_free": -2}},
                       {"requires": [{"key": "transit_access", "at_most": 99}]},
                       {"after": ["missing"]}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.schedule(state, {**self.command, "stage": {**self.command["stage"], **change}})
        self.assertEqual(state, before)
        scheduled = self.schedule(state)
        with self.assertRaises(ValueError):
            self.schedule(scheduled)
        later = {**self.command, "stage": {"id": "dsc:response", "minute": 3*self.t,
            "participant": "patron_a", "requires": [{"key": "network_cohesion", "at_most": 3}],
            "updates": {"local_autonomy": 2}, "after": ["dsc:disruption"]}}
        combined = self.schedule(scheduled, later)
        final = self.advance(self.advance(combined))
        self.assertEqual(final["values"]["local_autonomy"], 7)
        with self.assertRaises(ValueError):
            runner.schedule_development(self.s, scheduled, runner.digest(state), later)
        bad = copy.deepcopy(scheduled)
        bad["requests"][-1]["development"]["stage"]["minute"] = self.t
        with self.assertRaises(ValueError):
            runner.verify_checkpoint(self.s, bad)

    def test_opt_in_required(self):
        del self.s["dynamic_developments"]
        state = runner.initialize(self.s)
        with self.assertRaises(ValueError):
            self.schedule(state)

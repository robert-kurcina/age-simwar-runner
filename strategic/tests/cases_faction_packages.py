"""Independent matrix packages preserve ordinary simultaneous accounting."""
import copy
import json
from pathlib import Path
import unittest

from strategic.runtime import runner
from strategic.runtime.observations import observe


class FactionPackageTests(unittest.TestCase):
    def setUp(self):
        self.s = json.loads((Path(__file__).resolve().parents[2] /
                             "strategic/scenarios/quarterly-matrix-synthetic.json").read_text())
        self.state = runner.initialize(self.s)
        self.novel = {"intervention": {
            "id": "limited-counter", "intent": "Apply limited counterpressure",
            "rationale": "Use existing counterpressure capability.",
            "funding": {"kind": "reserve", "account": "patron_b", "amount": 3},
            "effects": {"transit_access": -1}, "requirements": {}}}

    def submit(self, orders, state=None):
        state = self.state if state is None else state
        packet = runner.faction_packet(self.s, state, "patron_b")
        return runner.accept_faction_choice(self.s, state, "patron_b", packet,
            {"packet_id": packet["packet_id"], "action": {"package": {
                "intent": "Coordinate interventions", "orders": orders}}})

    def finish(self, pending):
        for actor in self.s["model_factions"]:
            if actor == "patron_b":
                continue
            packet = runner.faction_packet(self.s, pending, actor)
            pending = runner.accept_faction_choice(self.s, pending, actor, packet,
                {"packet_id": packet["packet_id"], "action": None})
        final = runner.advance(self.s, pending)
        runner.verify_checkpoint(self.s, final)
        return final

    def test_mixed_package_scope_and_replay(self):
        opening = observe(self.s, self.state, "patron_a")
        other = runner.faction_packet(self.s, self.state, "patron_c")
        pending = self.submit(["patron_b_routes", self.novel])
        self.assertEqual(pending["values"], self.state["values"])
        self.assertEqual(observe(self.s, pending, "patron_a"), opening)
        self.assertEqual(runner.faction_packet(self.s, pending, "patron_c"), other)
        self.assertEqual(observe(self.s, pending, "patron_b")["reserve_accounts"]
                         ["patron_b"]["pending_gross_allocations"], 6)
        self.assertEqual([r["package_index"] for r in pending["requests"]], [0, 1])
        with self.assertRaises(ValueError):
            runner.faction_packet(self.s, pending, "patron_b")
        final = self.finish(pending)
        self.assertEqual(final["values"]["patron_b_free"], 2)
        self.assertEqual([r["fulfillment"] for r in final["requests"][:2]],
                         ["spent", "spent"])

    def test_package_oversubscription(self):
        second = copy.deepcopy(self.novel)
        second["intervention"]["id"] = "another-counter"
        final = self.finish(self.submit(["patron_b_routes", self.novel, second]))
        self.assertEqual(final["values"]["patron_b_free"], 8)
        self.assertEqual([r["fulfillment"] for r in final["requests"][:3]],
                         ["allocation_conflict"] * 3)

    def test_atomic_admission_and_replay(self):
        before = runner.digest(self.state)
        for orders in (["patron_b_routes"], ["patron_b_routes", "patron_a_routes"],
                       ["patron_b_routes", "patron_b_routes"],
                       [self.novel, self.novel], ["patron_b_routes", None]):
            with self.subTest(orders=orders), self.assertRaises(ValueError):
                self.submit(orders)
            self.assertEqual(runner.digest(self.state), before)
        pending = self.submit([self.novel, "patron_b_routes"])
        pending["requests"][1]["package_intent"] = "altered"
        with self.assertRaises(ValueError):
            runner.verify_checkpoint(self.s, pending)
        pending = self.submit([self.novel, "patron_b_routes"])
        pending["requests"].pop()
        with self.assertRaises(ValueError):
            runner.verify_checkpoint(self.s, pending)

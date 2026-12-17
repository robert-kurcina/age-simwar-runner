"""Compound strategic orders use the ordinary accounting and replay paths."""
import json
from pathlib import Path
import unittest

from strategic.runtime import runner
from strategic.runtime.observations import observe


class CompoundOrdersTest(unittest.TestCase):
    def setUp(self):
        self.s = json.loads((Path(__file__).resolve().parents[2] /
                             "strategic/scenarios/quarterly-matrix-synthetic.json").read_text())
        self.state = runner.initialize(self.s)
        self.actions = ["patron_a_routes", "patron_a_cohesion"]

    def submit(self, state=None, actions=None, revision=None, actor="patron_a", order_id="combined"):
        state = self.state if state is None else state
        return runner.submit_compound(self.s, state, actor,
            runner.digest(state) if revision is None else revision,
            order_id, "Improve access and cohesion", self.actions if actions is None else actions)

    def finish(self, state):
        for actor in self.s["model_factions"]:
            p = runner.faction_packet(self.s, state, actor)
            state = runner.accept_faction_choice(self.s, state, actor, p,
                {"packet_id": p["packet_id"], "action": None})
        return runner.advance(self.s, state)

    def test_registration_resolution_and_replay(self):
        before = runner.digest(self.state)
        pending = self.submit()
        self.assertEqual(pending["values"], self.state["values"])
        self.assertEqual(runner.digest(self.state), before)
        self.assertEqual([r["compound_index"] for r in pending["requests"]], [0, 1])
        self.assertFalse(observe(self.s, pending, "patron_b")["own_requests"])
        end = self.finish(pending)
        runner.verify_checkpoint(self.s, end)
        self.assertEqual(end["values"]["patron_a_free"], 2)
        self.assertEqual(end["values"]["patron_a_depleted"], 6)
        self.assertEqual(end["values"]["transit_access"], 7)
        self.assertEqual(end["values"]["network_cohesion"], 7)
        self.assertEqual([r["fulfillment"] for r in end["requests"][:2]], ["spent", "spent"])

    def test_reject_stale_duplicate_foreign_and_partial(self):
        before = runner.digest(self.state)
        for kwargs in ({"revision": "stale"}, {"actions": ["patron_a_routes", "patron_b_routes"]},
                       {"actions": ["patron_a_routes", "patron_a_routes"]},
                       {"actor": "patron_b"}, {"actions": ["patron_a_routes", "invented"]}):
            with self.assertRaises(ValueError):
                self.submit(**kwargs)
            self.assertEqual(runner.digest(self.state), before)
        pending = self.submit()
        with self.assertRaises(ValueError):
            self.submit(state=pending)
        pending["requests"].pop()
        with self.assertRaises(ValueError):
            runner.verify_checkpoint(self.s, pending)

    def test_shared_budget_conflict_is_not_bypassed(self):
        pending = runner.submit_request(self.s, self.state, "patron_a",
                                        {"action": "patron_a_routes"})
        end = self.finish(self.submit(state=pending))
        runner.verify_checkpoint(self.s, end)
        self.assertEqual(end["values"]["patron_a_free"], 8)
        self.assertEqual([r["fulfillment"] for r in end["requests"][:3]],
                         ["allocation_conflict"] * 3)

    def test_checkpoint_rejects_component_tampering(self):
        pending = self.submit()
        pending["requests"][1]["intent"] = "altered"
        with self.assertRaises(ValueError):
            runner.verify_checkpoint(self.s, pending)

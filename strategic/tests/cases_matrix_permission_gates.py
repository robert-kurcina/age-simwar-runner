import copy
import json
import unittest
from pathlib import Path

from strategic.runtime import runner
from strategic.runtime.observations import observe
from strategic.runtime.decision_support import matrix_choices


class MatrixPermissionGateTests(unittest.TestCase):
    def setUp(self):
        self.s = json.loads((Path(__file__).resolve().parents[2] /
                             "strategic/scenarios/quarterly-matrix-synthetic.json").read_text())
        self.t = self.s["turn_minutes"]
        self.s["dynamic_negotiation"] = True
        self.s["permission_terms"] = {"corridor": {
            "issuer": "patron_b", "grantee": "patron_a",
            "description": "Permission to complete corridor maintenance.",
            "max_due_minute": 4*self.t}}
        self.s["initial"]["maintenance_reserved"] = 0
        self.s["actors"]["patron_a"]["visible_keys"].append("maintenance_reserved")
        self.s["reserve_accounts"]["patron_a"]["commitments"]["maintenance"] = "maintenance_reserved"
        for name, op, amount in (("prepare", "reserve", 3), ("finish", "consume", None),
                                 ("cancel", "release", None)):
            self.s["action_catalog"][name] = {"actors": ["patron_a"], "description": name}
            self.s["reserve_actions"][name] = {"account": "patron_a", "operation": op,
                                               "amount": amount, "commitment": "maintenance"}
        self.s["matrix_effects"]["finish"] = {"transit_access": 2}
        self.s["matrix_permissions"] = {"finish": ["corridor"], "patron_a_routes": ["corridor"]}

    def order(self, state, action):
        return runner.submit_request(self.s, state, "patron_a", {"action": action})

    def advance(self, state, rival=None):
        for actor in self.s["model_factions"]:
            p = runner.faction_packet(self.s, state, actor)
            state = runner.accept_faction_choice(self.s, state, actor, p,
                {"packet_id": p["packet_id"], "action": rival if actor == "patron_b" else None})
        state = runner.advance(self.s, state)
        runner.verify_checkpoint(self.s, state)
        return state

    def prepare(self, due, response):
        state = runner.initialize(self.s)
        state = runner.negotiate(self.s, state, "patron_a", runner.digest(state),
            {"kind": "propose", "id": "p", "recipient": "patron_b",
             "permission": "corridor", "due_minute": due})
        return self.advance(self.order(state, "prepare"), {"kind": response, "id": "p"})

    def test_completion_and_interruption(self):
        for due, response, revoke, success in (
                (3*self.t, "accept", False, True),
                (3*self.t, "reject", False, False),
                (2*self.t, "accept", False, False),
                (3*self.t, "accept", True, False)):
            with self.subTest(due=due, response=response, revoke=revoke):
                state = self.prepare(due, response)
                self.assertEqual(state["values"]["maintenance_reserved"], 3)
                own = observe(self.s, state, "patron_a")
                row = next(x for x in matrix_choices(own)["alternatives"] if x["id"] == "finish")
                self.assertEqual(row["permission_checks"][0]["met"], success or revoke)
                rival = observe(self.s, state, "patron_c")
                self.assertNotIn("finish", rival["matrix"]["permission_checks"])
                state = self.advance(self.order(state, "finish"),
                    {"kind": "revoke", "id": "p"} if revoke else None)
                self.assertEqual(state["values"]["maintenance_reserved"], 0 if success else 3)
                self.assertEqual(state["values"]["transit_access"], 7 if success else 5)
                record = observe(self.s, state, "patron_a")["own_requests"][-1]
                self.assertEqual(record["fulfillment"], "consumed" if success else "matrix_permission_unmet")
                if not success:
                    state = self.advance(self.order(state, "cancel"))
                    self.assertEqual(state["values"]["maintenance_reserved"], 0)
                    self.assertEqual(state["values"]["patron_a_free"], 8)
                runner.verify_checkpoint(self.s, json.loads(json.dumps(state)))

    def test_invalid_binding_and_novel_bypass(self):
        for binding in ({"finish": ["missing"]}, {"patron_b_routes": ["corridor"]},
                        {"cancel": ["corridor"]}, {"finish": ["corridor", "corridor"]}):
            bad = copy.deepcopy(self.s)
            bad["matrix_permissions"] = binding
            with self.assertRaises(ValueError):
                runner.initialize(bad)
        state = runner.initialize(self.s)
        command = {"id": "bypass", "intent": "Increase access", "rationale": "Use routes",
                   "funding": {"kind": "reserve", "account": "patron_a", "amount": 3},
                   "effects": {"transit_access": 1}, "requirements": {}}
        with self.assertRaises(ValueError):
            runner.submit_novel(self.s, state, "patron_a", runner.digest(state), command)

"""Permission-only coexistence with accounted strategic orders."""
import copy
import json
import unittest
from pathlib import Path

from strategic.runtime import runner, negotiation
from strategic.runtime.observations import observe


class MatrixPermissionTests(unittest.TestCase):
    def setUp(self):
        self.s = json.loads((Path(__file__).resolve().parents[2] /
                             "strategic/scenarios/quarterly-matrix-synthetic.json").read_text())
        self.t = self.s["turn_minutes"]
        self.s["dynamic_negotiation"] = True
        self.s["permission_terms"] = {"access": {
            "issuer": "patron_b", "grantee": "patron_a",
            "description": "Permission to consult corridor records.",
            "max_due_minute": 3*self.t}}

    def propose(self, state):
        return runner.negotiate(self.s, state, "patron_a", runner.digest(state),
            {"kind": "propose", "id": "access-1", "recipient": "patron_b",
             "permission": "access", "due_minute": 2*self.t})

    def choose(self, state, actor, action):
        packet = runner.faction_packet(self.s, state, actor)
        return runner.accept_faction_choice(self.s, state, actor, packet,
            {"packet_id": packet["packet_id"], "action": action})

    def advance(self, state, decided=()):
        for actor in self.s["model_factions"]:
            if actor not in decided:
                state = self.choose(state, actor, None)
        state = runner.advance(self.s, state)
        runner.verify_checkpoint(self.s, state)
        return state

    def test_independent_acceptance_rejection_and_scope(self):
        state = runner.initialize(self.s)
        old_packet = runner.faction_packet(self.s, state, "patron_b")
        unrelated = runner.faction_packet(self.s, state, "patron_c")
        proposed = self.propose(state)
        self.assertEqual(state["values"], proposed["values"])
        self.assertEqual(state["ledger"], proposed["ledger"])
        self.assertEqual(unrelated, runner.faction_packet(self.s, proposed, "patron_c"))
        self.assertEqual(observe(self.s, proposed, "patron_c")["negotiation"]["proposals"], [])
        with self.assertRaises(ValueError):
            runner.accept_faction_choice(self.s, proposed, "patron_b", old_packet,
                {"packet_id": old_packet["packet_id"], "action": None})
        for kind in ("accept", "reject"):
            branch = self.choose(proposed, "patron_b", {"kind": kind, "id": "access-1"})
            self.assertEqual(branch["values"], state["values"])
            self.assertEqual(branch["ledger"], state["ledger"])
            self.assertEqual(negotiation.active_permission(self.s, branch, "access",
                "patron_b", "patron_a"), kind == "accept")
            with self.assertRaises(ValueError):
                self.choose(branch, "patron_b", "patron_b_routes")
            branch = self.advance(branch, ("patron_b",))
            control = self.advance(state)
            self.assertEqual(branch["values"], control["values"])
            self.assertEqual(branch["ledger"], control["ledger"])

    def test_expiration_revocation_release_and_replay(self):
        proposed = self.propose(runner.initialize(self.s))
        accepted = self.choose(proposed, "patron_b", {"kind": "accept", "id": "access-1"})
        state = self.advance(accepted, ("patron_b",))
        for kind, actor, expected in (("revoke", "patron_b", "revoked"),
                                     ("release", "patron_a", "released")):
            command = {"kind": kind, "id": "access-1"}
            if actor == "patron_b":
                changed = self.choose(state, actor, command)
            else:
                changed = runner.negotiate(self.s, state, actor, runner.digest(state), command)
            self.assertEqual(changed["negotiations"]["access-1"]["status"], expected)
            self.assertEqual(changed["values"], state["values"])
            self.assertFalse(negotiation.active_permission(self.s, changed, "access",
                                                           "patron_b", "patron_a"))
            runner.verify_checkpoint(self.s, json.loads(json.dumps(changed)))
        expired = self.advance(state)
        self.assertEqual(expired["negotiations"]["access-1"]["status"], "expired")
        self.assertFalse(negotiation.active_permission(self.s, expired, "access",
                                                       "patron_b", "patron_a"))
        with self.assertRaises(ValueError):
            runner.negotiate(self.s, state, "patron_a", runner.digest(state),
                             {"kind": "revoke", "id": "access-1"})

    def test_legacy_writer_exclusion_and_no_unreviewed_transfer(self):
        for field in ("resource_transfers", "economy_projects", "agreements"):
            bad = copy.deepcopy(self.s)
            bad[field] = {}
            with self.assertRaises(ValueError):
                runner.initialize(bad)
        state = runner.initialize(self.s)
        before = copy.deepcopy(state)
        with self.assertRaises(ValueError):
            runner.negotiate(self.s, state, "patron_a", runner.digest(state),
                {"kind": "propose", "id": "bad", "recipient": "patron_b",
                 "transfers": ["invented"], "due_minute": self.t})
        self.assertEqual(state, before)

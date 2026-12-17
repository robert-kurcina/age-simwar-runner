"""Pilot: an incidental undertaking becomes a real, owned commitment.

No dynamic actors, accounts, or new runtime authority. Synthetic preparation
binds existing capacity to a named undertaking before scenario admission.
"""
import copy
import json
import unittest
from pathlib import Path

from strategic.runtime import runner
from strategic.runtime.observations import observe
from strategic.runtime.institutional_memory import recall


class StrategicUndertakingTests(unittest.TestCase):
    def scenario(self):
        s = json.loads((Path(__file__).resolve().parents[2] /
                        "strategic/scenarios/quarterly-matrix-synthetic.json").read_text())
        s["strategic_establishment"] = True
        # An existing independent actor sponsors a corridor maintenance office.
        # This is synthetic authored authority, not inferred from a label.
        owner = "patron_b"
        slot = "corridor_maintenance"
        key = "patron_b_maintenance_reserved"
        s["initial"][key] = 0
        s["actors"][owner]["visible_keys"].append(key)
        s["reserve_accounts"][owner]["commitments"][slot] = key
        for name, op, amount, description in (
                ("maintenance_commit", "reserve", 3, "Allocate corridor maintenance capacity"),
                ("maintenance_finish", "consume", None, "Complete the funded maintenance"),
                ("maintenance_cancel", "release", None, "Cancel and release capacity")):
            s["action_catalog"][name] = {"actors": [owner], "description": description}
            s["reserve_actions"][name] = {"account": owner, "operation": op,
                                            "amount": amount, "commitment": slot}
        s["matrix_effects"]["maintenance_finish"] = {"transit_access": 2}
        s["matrix_requirements"] = {"maintenance_finish": {
            "regional_security": {"comparison": "at_least", "threshold": 5}}}
        return s

    def advance(self, s, state, choice=None):
        for actor in s["model_factions"]:
            packet = runner.faction_packet(s, state, actor)
            state = runner.accept_faction_choice(s, state, actor, packet,
                {"packet_id": packet["packet_id"],
                 "action": choice if actor == "patron_b" else None})
        state = runner.advance(s, state)
        runner.verify_checkpoint(s, state)
        a = s["reserve_accounts"]["patron_b"]
        self.assertEqual(sum(state["values"][k] for k in
            [a["available"], a["depleted"], *a["commitments"].values()]), a["capacity"])
        return state

    def test_establishment_is_not_commitment(self):
        s = self.scenario()
        state = runner.initialize(s)
        detail = {"id": "inc:corridor_maintenance", "kind": "administrative_detail",
                  "label": "Corridor maintenance office",
                  "description": "The existing patron b office can coordinate local maintenance.",
                  "audience": ["patron_a", "patron_b"],
                  "basis": "Synthetic existing jurisdiction; no additional resources."}
        established = runner.establish_context(s, state, runner.digest(state),
                                               {"details": [detail]})
        self.assertEqual(established["values"], state["values"])
        self.assertEqual(established["ledger"], state["ledger"])
        self.assertIn(detail["id"], recall(observe(s, established, "patron_a"))["established_context"])
        self.assertNotIn("patron_b", observe(s, established, "patron_a")["reserve_accounts"])
        with self.assertRaises(ValueError):
            runner.submit_request(s, established, "patron_a", {"action": "maintenance_commit"})
        # The sponsor may decline, or independently fund the undertaking.
        declined = self.advance(s, established)
        committed = self.advance(s, established, "maintenance_commit")
        key = "patron_b_maintenance_reserved"
        self.assertEqual(declined["values"][key], 0)
        self.assertEqual(committed["values"][key], 3)
        self.assertEqual(committed["values"]["patron_b_free"], 5)
        self.assertEqual(committed["values"]["transit_access"], 5)
        resumed = json.loads(json.dumps(committed))
        runner.verify_checkpoint(s, resumed)
        owner = observe(s, resumed, "patron_b")
        self.assertEqual(owner["reserve_accounts"]["patron_b"]["commitments"]["corridor_maintenance"], 3)
        self.assertEqual(owner["own_requests"][0]["fulfillment"], "reserved")
        finished = self.advance(s, resumed, "maintenance_finish")
        cancelled = self.advance(s, resumed, "maintenance_cancel")
        waiting = self.advance(s, resumed)
        self.assertEqual(finished["values"][key], 0)
        self.assertEqual(finished["values"]["patron_b_depleted"], 3)
        self.assertEqual(finished["values"]["transit_access"], 7)
        self.assertEqual(cancelled["values"][key], 0)
        self.assertEqual(cancelled["values"]["patron_b_free"], 8)
        self.assertEqual(cancelled["values"]["transit_access"], 5)
        self.assertEqual(waiting["values"][key], 3)
        self.assertEqual(waiting["values"]["transit_access"], 5)
        inactive = self.advance(s, declined, "maintenance_finish")
        self.assertEqual(inactive["values"]["transit_access"], 5)
        self.assertEqual(observe(s, inactive, "patron_b")["own_requests"][-1]["fulfillment"],
                         "commitment_inactive")

    def test_changed_circumstances_block_completion_without_consumption(self):
        s = self.scenario()
        state = runner.initialize(s)
        state = runner.submit_request(s, state, "patron_a", {"action": "patron_a_routes"})
        state = self.advance(s, state, "maintenance_commit")
        self.assertEqual(state["values"]["regional_security"], 4)
        state = self.advance(s, state, "maintenance_finish")
        self.assertEqual(state["values"]["patron_b_maintenance_reserved"], 3)
        self.assertEqual(state["values"]["transit_access"], 7)
        self.assertEqual(observe(s, state, "patron_b")["own_requests"][-1]["fulfillment"],
                         "matrix_prerequisite_unmet")

    def test_no_duplicate_capacity_or_external_writer(self):
        s = self.scenario()
        bad = copy.deepcopy(s)
        bad["initial"]["patron_b_maintenance_reserved"] = 3
        with self.assertRaises(ValueError):
            runner.initialize(bad)
        bad = copy.deepcopy(s)
        bad["dependent_events"] = [{"id": "free-capacity", "minute": s["turn_minutes"],
            "participant": "patron_b", "requires": [{"key": "transit_access", "at_least": 5}],
            "updates": {"patron_b_maintenance_reserved": 3}}]
        with self.assertRaises(ValueError):
            runner.initialize(bad)

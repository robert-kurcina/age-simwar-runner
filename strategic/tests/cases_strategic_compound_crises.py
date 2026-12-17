"""Controlled strategic drama trajectories, not independent LLM gameplay."""
import json
import unittest
from pathlib import Path

from strategic.runtime import runner
from strategic.runtime.observations import observe
from strategic.runtime.institutional_memory import recall
from strategic.runtime.decision_support import matrix_choices


class CompoundCrisisTests(unittest.TestCase):
    def setUp(self):
        self.s = json.loads((Path(__file__).resolve().parents[2] /
                             "strategic/scenarios/quarterly-matrix-synthetic.json").read_text())
        self.s.update(dynamic_developments=True, strategic_establishment=True,
                      dynamic_negotiation=True)
        self.t = self.s["turn_minutes"]
        self.s["permission_terms"] = {"cross_border": {
            "issuer": "patron_b", "grantee": "patron_a",
            "description": "Joint humanitarian access through the border.",
            "max_due_minute": 6*self.t}}
        self.s["initial"]["evacuated_population"] = 0
        self.s["matrix_properties"]["evacuated_population"] = {"minimum": 0, "maximum": 10}
        self.s["actors"]["patron_a"]["visible_keys"].append("evacuated_population")
        self.s["matrix_effects"]["patron_a_routes"]["evacuated_population"] = 4
        self.s["matrix_permissions"] = {"patron_a_routes": ["cross_border"]}

    def step(self, state, orders=(), choices=None):
        choices = choices or {}
        for action in orders:
            state = runner.submit_request(self.s, state, "patron_a", {"action": action})
        for actor in self.s["model_factions"]:
            packet = runner.faction_packet(self.s, state, actor)
            state = runner.accept_faction_choice(self.s, state, actor, packet,
                {"packet_id": packet["packet_id"], "action": choices.get(actor)})
        state = runner.advance(self.s, state)
        runner.verify_checkpoint(self.s, state)
        for account in self.s["reserve_accounts"].values():
            self.assertEqual(sum(state["values"][k] for k in [
                account["available"], account["depleted"], *account["commitments"].values()]),
                account["capacity"])
        return state

    def event(self, state, ident, turn, guard, updates, description, concern, after=()):
        return runner.schedule_development(self.s, state, runner.digest(state), {
            "stage": {"id": "dsc:" + ident, "minute": turn*self.t,
                      "participant": "patron_a", "requires": [guard],
                      "updates": updates, "after": list(after)},
            "description": description, "concern": concern,
            "basis": "Synthetic qualification assumption, not calibrated likelihood."})

    def opening(self, response="accept"):
        state = runner.initialize(self.s)
        state = runner.establish_context(self.s, state, runner.digest(state), {"details": [{
            "id": "inc:cross_border_family", "kind": "setting_detail",
            "label": "Cross-border relatives",
            "description": "The two delegations include estranged siblings. Neither has pledged cooperation.",
            "audience": ["patron_a", "patron_b"],
            "basis": "Synthetic latent relationship; attitudes do not determine consent."}]})
        state = runner.negotiate(self.s, state, "patron_a", runner.digest(state), {
            "kind": "propose", "id": "access", "recipient": "patron_b",
            "permission": "cross_border", "due_minute": 5*self.t})
        return self.step(state, choices={"patron_b": {"kind": response, "id": "access"}})

    def test_disaster_after_success_preparedness_and_quiet_control(self):
        opening = self.opening()
        evacuated = self.step(opening, ["patron_a_routes"])
        self.assertEqual(evacuated["values"]["evacuated_population"], 4)
        # Independent hazard is admitted after success, not conditional upon it.
        hazard = self.event(evacuated, "earthquake", 3,
            {"key": "transit_access", "at_least": 0}, {"transit_access": -3},
            "An earthquake disrupts roads and utilities.", "Earthquake")
        quiet = self.step(evacuated)
        shaken = self.step(hazard)
        self.assertEqual(quiet["values"]["transit_access"], 7)
        self.assertEqual(shaken["values"]["transit_access"], 4)
        self.assertEqual(shaken["values"]["evacuated_population"], 4)
        self.assertEqual(shaken["values"]["patron_a_free"], quiet["values"]["patron_a_free"])
        # After observing the hazard, the GM admits a conditional shelter crisis.
        exposed = self.event(shaken, "shelter_strain", 4,
            {"key": "network_cohesion", "at_most": 5}, {"regional_security": -2},
            "Overloaded reception centers cause unrest.", "Overcrowding")
        unprepared = self.step(exposed)
        prepared = self.step(exposed, ["patron_a_cohesion"])
        self.assertEqual(unprepared["values"]["regional_security"], 2)
        self.assertEqual(prepared["values"]["regional_security"], 4)
        self.assertEqual(prepared["values"]["evacuated_population"], 4)
        self.assertEqual(prepared["background_events"][-1]["outcome"], "prerequisite_unmet")
        self.assertEqual(unprepared["background_events"][-1]["outcome"], "completed")
        self.assertEqual(len(quiet["background_events"]), 0)

    def test_relationship_is_not_consent_and_revocation_changes_outcome(self):
        accepted = self.opening()
        refused = self.opening("reject")
        for state in (accepted, refused):
            visible = recall(observe(self.s, state, "patron_a"))["established_context"]
            self.assertIn("inc:cross_border_family", visible)
            self.assertEqual(observe(self.s, state, "patron_c")["established_context"], {})
        granted = self.step(accepted, ["patron_a_routes"])
        blocked = self.step(refused, ["patron_a_routes"])
        revoked = self.step(accepted, ["patron_a_routes"],
            {"patron_b": {"kind": "revoke", "id": "access"}})
        self.assertEqual(granted["values"]["evacuated_population"], 4)
        for state in (blocked, revoked):
            self.assertEqual(state["values"]["evacuated_population"], 0)
            self.assertEqual(state["values"]["patron_a_free"], 8)
            self.assertEqual(observe(self.s, state, "patron_a")["own_requests"][-1]["fulfillment"],
                             "matrix_permission_unmet")

    def test_beneficial_wildcard_after_hazard_requires_actual_followup(self):
        state = self.step(self.opening(), ["patron_a_routes"])
        hazard = self.event(state, "quake", 3, {"key": "transit_access", "at_least": 0},
            {"transit_access": -3}, "Earthquake damages roads.", "Earthquake")
        shaken = self.step(hazard)
        wildcard = self.event(shaken, "archive", 4, {"key": "transit_access", "at_most": 4},
            {"local_autonomy": 2}, "Exposed old records clarify local jurisdiction.",
            "W-034")
        restored = self.step(wildcard)
        self.assertEqual(restored["values"]["local_autonomy"], 7)
        self.assertEqual(restored["values"]["transit_access"], 4)
        self.assertEqual(restored["values"]["evacuated_population"], 4)
        self.assertEqual(restored["values"]["patron_a_free"], self.step(shaken)["values"]["patron_a_free"])
        # Wildcard is not a new account, permission, or automatic road repair.
        resumed = json.loads(json.dumps(restored))
        runner.verify_checkpoint(self.s, resumed)
        history = recall(observe(self.s, resumed, "patron_a"))["matrix_development_history"]
        self.assertEqual([e["id"] for e in history], ["dsc:quake", "dsc:archive"])
        self.assertEqual(recall(observe(self.s, resumed, "patron_b"))["matrix_development_history"], [])
        self.assertEqual(resumed["negotiations"]["access"]["status"], "active")
        self.assertEqual(self.step(resumed)["values"]["local_autonomy"], 7)

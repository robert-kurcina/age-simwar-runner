"""Competing Communion interests, using the existing event and action contracts."""
import unittest

from age_runtime.mythos import events, fear_cascades, mythos, epistemic


class CommunionResponseTests(unittest.TestCase):
    def setUp(self):
        _, self.rules = mythos.load("boothbay-expanded")
        self.state = mythos.initial("boothbay-expanded", 17)
        self.actions = {a["id"]: a for a in self.rules["actions"]}

    def tick(self, seconds):
        events.advance_time(self.state, self.rules, seconds)

    def reach_invitation(self):
        self.state["flags"].append("croft_recruitment_prepared")
        for _ in range(3):
            self.tick(1800)

    def test_independent_disclosure_and_no_retroactive_progress(self):
        self.state["location"] = "Harbor Docks"
        self.tick(7200)
        self.assertNotIn("chief_croft_request_received", self.state["flags"])
        self.state["flags"].append("croft_recruitment_prepared")
        self.tick(1800)
        self.assertIn("chief_croft_request_received", self.state["flags"])
        self.assertNotIn("croft_chief_refusal_received", self.state["flags"])
        self.tick(1800)
        self.assertIn("croft_chief_refusal_received", self.state["flags"])
        self.assertNotIn("croft_invitation_posted", self.state["flags"])
        self.tick(1800)
        self.assertIn("croft_invitation_posted", self.state["flags"])
        self.assertNotIn("croft_invitation_seen", self.state["flags"])
        self.assertNotIn("croft_refusal_reported", self.state["flags"])
        hidden = {"croft_invitation_delivery", "chief_refusal_delivery",
                  "croft_invites_guests", "croft_discussion_window"}
        self.assertTrue(hidden.isdisjoint(c["id"] for c in events.projection(self.state, self.rules)["clocks"]))
        self.assertFalse(epistemic.sources(self.state, self.rules, "pc", "croft_refusal_report"))
        nodes = {n["clock"]: n for n in fear_cascades.projection(self.state, self.rules)["nodes"]}
        self.assertEqual(nodes["croft_invites_guests"]["depends_on"], ["chief_refusal_delivery"])

    def test_deferral_requires_evidence_and_preserves_prior_events(self):
        self.reach_invitation()
        self.state["location"] = "Sailor's Rest Boarding House"
        action = self.actions["request_croft_deferral"]
        self.assertFalse(mythos.action_prerequisites(self.state, self.rules, action))
        self.state["flags"].extend(["croft_invitation_seen", "medical_account"])
        self.assertTrue(mythos.action_prerequisites(self.state, self.rules, action))
        self.state["flags"].append("croft_discussion_deferred")
        self.tick(14400)
        self.assertNotIn("croft_window_elapsed", self.state["flags"])
        self.assertIn("croft_invitation_posted", self.state["flags"])
        self.assertIn("croft_chief_refusal_received", self.state["flags"])

    def test_missed_window_is_not_proof_of_exposure(self):
        self.reach_invitation()
        self.tick(14400)
        self.assertIn("croft_window_elapsed", self.state["flags"])
        self.state["location"] = "Sailor's Rest Boarding House"
        self.state["flags"].extend(["croft_invitation_seen", "medical_account"])
        self.assertFalse(mythos.action_prerequisites(self.state, self.rules, self.actions["request_croft_deferral"]))
        self.assertEqual(self.rules["event_clocks"]["croft_discussion_window"]["grant"], ["croft_window_elapsed"])


if __name__ == "__main__":
    unittest.main()

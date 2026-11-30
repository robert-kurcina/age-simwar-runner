"""Bounded institution response pilot using the existing clock and action contracts."""
import copy
import unittest

from age_runtime.mythos import events, fear_cascades, mythos, epistemic


class InstitutionalResponseTests(unittest.TestCase):
    def setUp(self):
        _, self.rules = mythos.load("boothbay-expanded")
        self.state = mythos.initial("boothbay-expanded", 1)
        self.actions = {a["id"]: a for a in self.rules["actions"]}

    def tick(self, seconds):
        events.advance_time(self.state, self.rules, seconds)

    def test_limited_receipt_precedes_response(self):
        self.state["location"] = "Harbor Docks"
        self.tick(7200)
        self.assertNotIn("mayor_notice_received", self.state["flags"])
        self.state["flags"].append("medical_disclosed")
        self.tick(3600)
        self.assertIn("medical_scrutiny", self.state["flags"])
        self.assertNotIn("mayor_notice_received", self.state["flags"])
        self.tick(1800)
        self.assertIn("mayor_notice_received", self.state["flags"])
        self.assertNotIn("municipal_access_deferred", self.state["flags"])
        self.tick(1800)
        self.assertIn("municipal_access_deferred", self.state["flags"])
        self.assertNotIn("municipal_review_notice", self.state["flags"])
        hidden = {"municipal_notice_receipt", "municipal_access_review"}
        self.assertTrue(hidden.isdisjoint(c["id"] for c in events.projection(self.state, self.rules)["clocks"]))
        nodes = {n["clock"]: n for n in fear_cascades.projection(self.state, self.rules)["nodes"]}
        self.assertEqual(nodes["municipal_access_review"]["depends_on"], ["municipal_notice_receipt"])
        self.assertEqual(nodes["municipal_access_review"]["status"], "resolved")

    def test_access_change_preserves_prior_permission_and_evidence(self):
        self.state["flags"].extend(["medical_disclosed", "municipal_offer", "municipal_access", "register_record"])
        self.tick(3600)
        self.tick(1800)
        self.tick(1800)
        self.assertIn("municipal_access", self.state["flags"])
        self.assertIn("register_record", self.state["flags"])
        self.assertTrue(mythos.action_prerequisites(self.state, self.rules, self.actions["review_municipal_register"]))

    def test_new_access_has_recovery_route(self):
        self.state["location"] = "Town Hall"
        self.state["flags"].extend(["municipal_offer", "medical_disclosed"])
        self.assertTrue(mythos.action_prerequisites(self.state, self.rules, self.actions["accept_municipal_access"]))
        self.tick(3600)
        self.tick(1800)
        self.tick(1800)
        self.assertFalse(mythos.action_prerequisites(self.state, self.rules, self.actions["accept_municipal_access"]))
        self.assertTrue(mythos.action_prerequisites(self.state, self.rules, self.actions["check_municipal_access"]))
        self.assertFalse(mythos.action_prerequisites(self.state, self.rules, self.actions["request_supervised_register"]))
        self.state["flags"].append("municipal_review_notice")
        self.assertTrue(mythos.action_prerequisites(self.state, self.rules, self.actions["request_supervised_register"]))


if __name__ == "__main__":
    unittest.main()

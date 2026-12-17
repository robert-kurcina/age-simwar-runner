"""Read-only staff projection tests; no referee state is supplied."""
from copy import deepcopy
import unittest

from strategic.runtime.staff_briefing import staff_brief


def opening():
    return {
        "complete": False, "scenario": "Matrix", "perspective": "Patron A",
        "turn": 0, "date": "2026-01-01", "revision": "abc",
        "context": [], "objectives": {"routes": {"description": "Open routes", "observed_result": None}},
        "reports": {"transit": {"status": "current", "value": 3},
                    "enemy_stock": {"status": "unknown"}},
        "available_requests": {"routes": {"description": "Improve access"}},
        "own_requests": [],
        "matrix": {"remaining_turns": 8, "reported_changes": {}},
        "consequential_choices": {"alternatives": [
            {"id": "routes", "opening_feasibility": "within_opening_limits",
             "contributions": {"transit": 2}, "cost": {"amount": 1}}
        ]},
        "reserve_accounts": {"treasury": {"available": 3, "commitments": {"corridor": 1}}},
        "objective_outcomes": {},
    }


class StaffBriefingTests(unittest.TestCase):
    def test_opening_scope_detachment_and_domains(self):
        brief = opening()
        before = deepcopy(brief)
        result = staff_brief(brief, {"domains": [
            {"id": "logistics", "label": "Logistics"}],
            "action_domains": {"routes": "logistics"}})
        self.assertEqual(result["kind"], "opening")
        self.assertEqual(result["interventions"]["domains"][0]["orders"][0]["id"], "routes")
        self.assertEqual(result["position"]["commitments"]["treasury"]["corridor"], 1)
        self.assertEqual(result["assessment"]["main_concern"]["uncertain_reports"],
                         {"enemy_stock": {"status": "unknown"}})
        result["situation"]["reports"]["transit"]["value"] = -999
        self.assertEqual(brief, before)

    def test_unmapped_order_not_misclassified(self):
        result = staff_brief(opening())
        self.assertEqual(len(result["interventions"]["domains"]), 5)
        self.assertTrue(all(not domain["orders"] for domain in result["interventions"]["domains"]))
        self.assertEqual(result["interventions"]["unclassified_orders"][0]["id"], "routes")
        self.assertFalse(result["interventions"]["custom_order"]["automatically_adjudicated"])

    def test_turn_and_terminal_do_not_infer_opposition(self):
        brief = opening()
        brief["turn"] = 1
        brief["matrix"]["reported_changes"] = {"transit": {"before": 3, "value": 4, "delta": 1}}
        brief["own_requests"] = [{"turn": 0, "status": "reviewed", "action": "routes",
                                   "fulfillment": "fulfilled"},
                                  {"turn": 1, "status": "validated_request", "action": "routes"}]
        result = staff_brief(brief)
        self.assertEqual(result["kind"], "turn")
        self.assertEqual(len(result["execution"]["previous_turn_own_orders"]), 1)
        self.assertEqual(len(result["execution"]["pending_own_orders"]), 1)
        self.assertEqual(result["opposition"]["observable_activity"], [])
        self.assertEqual(result["execution"]["reported_net_changes"]["transit"]["delta"], 1)
        brief["complete"] = True
        brief["available_requests"] = {}
        end = staff_brief(brief)
        self.assertEqual(end["kind"], "terminal")
        self.assertFalse(end["orders_allowed"])
        self.assertFalse(end["terminal"]["further_orders"])

    def test_unknown_domain_rejected(self):
        with self.assertRaises(ValueError):
            staff_brief(opening(), {"domains": [{"id": "one", "label": "One"}],
                                    "action_domains": {"routes": "two"}})


if __name__ == "__main__":
    unittest.main()

"""Eight-turn synthetic matrix qualification; not a historical scenario."""
import unittest
from strategic.runtime import runner
from strategic.runtime.observations import observe
from strategic.runtime.decision_support import decision_brief


def scenario():
    return {
        "version": 1, "id": "synthetic-matrix", "turn_minutes": 10, "end_minute": 80,
        "initial": {"free": 6, "depleted": 0, "grain": 8, "support": 5},
        "events": [], "constraints": [],
        "actors": {
            "deity": {"label": "Synthetic deity", "visible_keys": ["free", "depleted", "support"],
                      "objectives": {"influence": {"key": "support", "threshold": 7,
                                      "comparison": "at_least", "description": "Increase support"}}},
            "council": {"label": "Independent council", "visible_keys": ["grain", "support"],
                        "objectives": {"autonomy": {"key": "support", "threshold": 5,
                                        "comparison": "at_most", "description": "Limit influence"}}}},
        "model_factions": ["council"],
        "action_catalog": {"intervene": {"description": "Intervene", "actors": ["deity"]},
                           "resist": {"description": "Resist", "actors": ["council"]}},
        "reserve_accounts": {"pr": {"owner": "deity", "capacity": 6, "available": "free",
                                      "depleted": "depleted", "commitments": {}, "recovery": 1}},
        "reserve_actions": {"intervene": {"account": "pr", "operation": "spend",
                                          "amount": 3, "commitment": None}},
        "stock_accounts": {"food": {"owner": "council", "key": "grain", "unit": "grain"}},
        "stock_actions": {"resist": {"source": "food", "destination": None,
                                      "amount": 2, "purpose": "Institutional response"}},
        "matrix_properties": {"support": {"minimum": 0, "maximum": 10}},
        "matrix_effects": {"intervene": {"support": 3}, "resist": {"support": -3}}}


def model_choice(s, state, action):
    packet = runner.faction_packet(s, state, "council")
    return runner.accept_faction_choice(s, state, "council", packet,
                                         {"packet_id": packet["packet_id"], "action": action})


class MatrixEffectsTests(unittest.TestCase):
    def test_opposition_and_replay(self):
        s = scenario()
        state = runner.submit_request(s, runner.initialize(s), "deity", {"action": "intervene"})
        state = model_choice(s, state, "resist")
        state = runner.advance(s, state)
        runner.verify_checkpoint(s, state)
        self.assertEqual(state["values"], {"free": 3, "depleted": 3, "grain": 6, "support": 5})
        self.assertEqual([r["matrix_contribution"] for r in state["requests"]],
                         [{"support": 3}, {"support": -3}])

    def test_unfunded_effect_is_not_applied(self):
        s = scenario()
        state = runner.initialize(s)
        for _ in range(3):
            state = runner.submit_request(s, state, "deity", {"action": "intervene"})
        state = runner.advance(s, model_choice(s, state, None))
        runner.verify_checkpoint(s, state)
        self.assertEqual(state["values"], s["initial"])
        self.assertTrue(all("matrix_contribution" not in r for r in state["requests"]))

    def test_bounds_apply_after_aggregation(self):
        s = scenario()
        s["initial"]["support"] = 9
        for council_first in (False, True):
            state = runner.initialize(s)
            if council_first:
                state = model_choice(s, state, "resist")
            state = runner.submit_request(s, state, "deity", {"action": "intervene"})
            if not council_first:
                state = model_choice(s, state, "resist")
            state = runner.advance(s, state)
            runner.verify_checkpoint(s, state)
            self.assertEqual(state["values"]["support"], 9)

    def test_reject_overlapping_writer(self):
        for key in ("free", "grain"):
            s = scenario()
            s["matrix_properties"][key] = {"minimum": 0, "maximum": 10}
            with self.subTest(key=key), self.assertRaises(ValueError):
                runner.initialize(s)

    def test_private_options(self):
        s = scenario()
        state = runner.submit_request(s, runner.initialize(s), "deity", {"action": "intervene"})
        brief = decision_brief(observe(s, state, "council"))
        self.assertEqual(brief["matrix"]["own_options"], {"resist": {"support": -3}})
        self.assertNotIn("free", observe(s, state, "council")["values"])
        self.assertFalse(observe(s, state, "council")["own_requests"])

    def test_eight_turns_diverge_by_mortal_choice(self):
        s = scenario()
        results = []
        for resist in (False, True):
            state = runner.initialize(s)
            for _ in range(8):
                state = runner.submit_request(s, state, "deity", {"action": "intervene"})
                state = runner.advance(s, model_choice(s, state, "resist" if resist else None))
                runner.verify_checkpoint(s, state)
            self.assertEqual(state["turn"], 8)
            self.assertEqual(state["minute"], 80)
            results.append(state["values"]["support"])
        self.assertGreater(results[0], results[1])


    def test_consequential_choice_cost_and_goal_tension(self):
        s = scenario()
        s["actors"]["deity"]["strategy"] = {
            "motivation": "Preserve influence", "priorities": ["influence"]}
        state = runner.initialize(s)
        brief = decision_brief(observe(s, state, "deity"))
        choice = brief["consequential_choices"]["alternatives"][0]
        self.assertEqual(brief["remaining_turns"], 8)
        self.assertEqual(choice["opening_feasibility"], "within_opening_limits")
        self.assertEqual(choice["cost"]["amount"], 3)
        self.assertEqual(choice["goal_tradeoffs"][0]["direction"], "advances")
        self.assertEqual(choice["goal_tradeoffs"][0]["isolated_if_fulfilled"], 8)
        state = runner.submit_request(s, state, "deity", {"action": "intervene"})
        state = runner.advance(s, model_choice(s, state, "resist"))
        brief = decision_brief(observe(s, state, "deity"))
        result = brief["consequential_choices"]
        self.assertEqual(result["remaining_turns"], 7)
        self.assertEqual(result["reported_changes"], {})
        self.assertEqual(result["recent_own_resolutions"][0]["fulfillment"], "spent")
        self.assertEqual(result["recent_own_resolutions"][0]["matrix_contribution"], {"support": 3})
        self.assertNotIn("grain", str(result))
        self.assertNotIn("resist", str(result))
        state = runner.submit_request(s, state, "deity", {"action": "intervene"})
        result = decision_brief(observe(s, state, "deity"))["consequential_choices"]
        self.assertEqual(result["alternatives"][0]["opening_feasibility"],
                         "insufficient_unallocated_balance")

    def test_reported_change_not_opponent_intention(self):
        s = scenario()
        state = runner.submit_request(s, runner.initialize(s), "deity", {"action": "intervene"})
        state = runner.advance(s, model_choice(s, state, None))
        result = decision_brief(observe(s, state, "council"))["consequential_choices"]
        self.assertEqual(result["reported_changes"], {"support": {"before": 5, "value": 8, "delta": 3}})
        self.assertEqual([a["id"] for a in result["alternatives"]], ["resist"])
        self.assertNotIn("intervene", str(result))


    def test_position_prerequisite_precedes_accounting_and_uses_opening_snapshot(self):
        s = scenario()
        s["matrix_requirements"] = {"intervene": {
            "support": {"comparison": "at_least", "threshold": 7}}}
        # An independent action opens the opportunity, but only next turn.
        s["matrix_effects"]["resist"] = {"support": 3}
        state = runner.initialize(s)
        brief = decision_brief(observe(s, state, "deity"))
        self.assertEqual(brief["consequential_choices"]["alternatives"][0]["opening_feasibility"],
                         "prerequisite_unmet")
        self.assertNotIn("intervene", observe(s, state, "council")["matrix"]["requirements"])
        state = runner.submit_request(s, state, "deity", {"action": "intervene"})
        state = runner.advance(s, model_choice(s, state, "resist"))
        runner.verify_checkpoint(s, state)
        self.assertEqual(state["values"]["free"], 6)
        self.assertEqual(state["values"]["support"], 8)
        self.assertEqual(state["requests"][0]["fulfillment"], "matrix_prerequisite_unmet")
        self.assertNotIn("matrix_contribution", state["requests"][0])
        brief = decision_brief(observe(s, state, "deity"))
        self.assertEqual(brief["consequential_choices"]["alternatives"][0]["opening_feasibility"],
                         "within_opening_limits")
        state = runner.submit_request(s, state, "deity", {"action": "intervene"})
        state = runner.advance(s, model_choice(s, state, None))
        runner.verify_checkpoint(s, state)
        self.assertEqual(state["values"]["free"], 3)
        self.assertEqual(state["values"]["support"], 10)

    def test_position_guard_rejects_hidden_or_out_of_range_conditions(self):
        for key, threshold in (("grain", 1), ("support", 11), ("support", True)):
            s = scenario()
            s["matrix_requirements"] = {"intervene": {
                key: {"comparison": "at_least", "threshold": threshold}}}
            with self.subTest(key=key, threshold=threshold), self.assertRaises(ValueError):
                runner.initialize(s)
        s = scenario()
        s["initial"]["hidden_position"] = 1
        s["matrix_properties"]["hidden_position"] = {"minimum": 0, "maximum": 1}
        s["matrix_requirements"] = {"intervene": {
            "hidden_position": {"comparison": "equal", "threshold": 1}}}
        with self.assertRaises(ValueError):
            runner.initialize(s)


    def test_conditional_development_after_opposition(self):
        s = scenario()
        s["dependent_events"] = [{
            "id": "shortage", "minute": 10, "participant": "council",
            "requires": [{"key": "grain", "at_most": 6}],
            "updates": {"support": -8}}]
        outcomes = []
        for active in (False, True):
            state = runner.submit_request(s, runner.initialize(s), "deity", {"action": "intervene"})
            state = runner.advance(s, model_choice(s, state, "resist" if active else None))
            runner.verify_checkpoint(s, state)
            row = state["background_events"][0]
            self.assertEqual(row["outcome"], "completed" if active else "prerequisite_unmet")
            self.assertEqual(state["values"]["support"], 0 if active else 8)
            self.assertEqual(state["values"]["grain"], 6 if active else 8)
            self.assertEqual(observe(s, state, "deity")["matrix"]["recent_developments"], [])
            report = observe(s, state, "council")["matrix"]["recent_developments"][0]
            self.assertEqual(report["outcome"], row["outcome"])
            self.assertEqual(report["realized_changes"],
                             [{"key": "support", "delta": -5, "value": 0}] if active else [])
            state = runner.advance(s, model_choice(s, state, None))
            runner.verify_checkpoint(s, state)
            self.assertEqual(len(state["background_events"]), 1)
            outcomes.append(state["values"]["support"])
        self.assertNotEqual(*outcomes)

    def test_matrix_development_cannot_debit_stock_or_reserve(self):
        for key in ("grain", "free"):
            s = scenario()
            s["dependent_events"] = [{
                "id": "invalid", "minute": 10, "participant": "council",
                "requires": [{"key": "grain", "at_least": 2}],
                "updates": {key: -2}}]
            with self.subTest(key=key), self.assertRaises(ValueError):
                runner.initialize(s)
        s = scenario()
        s["dependent_events"] = [{
            "id": "invalid", "minute": 5, "participant": "council",
            "requires": [{"key": "grain", "at_most": 6}],
            "updates": {"support": -2}}]
        with self.assertRaises(ValueError):
            runner.initialize(s)

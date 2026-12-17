"""Novel interventions remain bounded, actor-local, and replayable."""
import copy
import unittest
from pathlib import Path
import json

from strategic.runtime import runner
from strategic.runtime.observations import observe


class NovelInterventionTests(unittest.TestCase):
    def setUp(self):
        self.s = json.loads((Path(__file__).resolve().parents[2] /
                             "strategic/scenarios/quarterly-matrix-synthetic.json").read_text())
        self.state = runner.initialize(self.s)
        self.command = {"id": "limited-corridor", "intent": "Improve routes with limited disruption",
                        "rationale": "A smaller intervention within the existing access capability.",
                        "funding": {"kind": "reserve", "account": "patron_a", "amount": 3},
                        "effects": {"transit_access": 1}, "requirements": {}}

    def submit(self, state=None, command=None, revision=None):
        state = self.state if state is None else state
        return runner.submit_novel(self.s, state, "patron_a",
            runner.digest(state) if revision is None else revision,
            self.command if command is None else command)

    def finish(self, state, opposition=False):
        for actor in self.s["model_factions"]:
            p = runner.faction_packet(self.s, state, actor)
            action = "patron_b_routes" if opposition and actor == "patron_b" else None
            state = runner.accept_faction_choice(self.s, state, actor, p,
                {"packet_id": p["packet_id"], "action": action})
        return runner.advance(self.s, state)

    def test_novel_order_shares_existing_resolution(self):
        before = runner.digest(self.s)
        rival = runner.faction_packet(self.s, self.state, "patron_b")
        pending = self.submit()
        self.assertEqual(pending["values"], self.state["values"])
        self.assertEqual(runner.faction_packet(self.s, pending, "patron_b"), rival)
        view = observe(self.s, pending, "patron_a")
        self.assertEqual(view["reserve_accounts"]["patron_a"]["pending_gross_allocations"], 3)
        self.assertNotIn(pending["requests"][0]["action"], view["available_requests"])
        final = self.finish(pending, opposition=True)
        self.assertEqual(final["values"]["patron_a_free"], 5)
        self.assertEqual(final["values"]["transit_access"], 4)
        self.assertEqual(final["requests"][0]["fulfillment"], "spent")
        runner.verify_checkpoint(self.s, final)
        self.assertEqual(runner.digest(self.s), before)

    def test_shared_budget_and_prerequisite(self):
        state = runner.submit_request(self.s, self.state, "patron_a", {"action": "patron_a_routes"})
        state = runner.submit_request(self.s, state, "patron_a", {"action": "patron_a_cohesion"})
        final = self.finish(self.submit(state=state))
        self.assertEqual(final["values"]["patron_a_free"], 8)
        self.assertEqual(final["requests"][2]["fulfillment"], "allocation_conflict")
        command = copy.deepcopy(self.command)
        command["requirements"] = {"transit_access": {"comparison": "at_least", "threshold": 7}}
        final = self.finish(self.submit(command=command))
        self.assertEqual(final["requests"][0]["fulfillment"], "matrix_prerequisite_unmet")
        self.assertEqual(final["values"]["patron_a_free"], 8)

    def test_reject_unauthorized_or_unbounded_changes(self):
        for change in ({"effects": {"patron_b_free": -1}},
                       {"effects": {"transit_access": 3}},
                       {"effects": {"transit_access": -1}},
                       {"funding": {"kind": "reserve", "account": "patron_b", "amount": 3}},
                       {"funding": {"kind": "reserve", "account": "patron_a", "amount": 1}},
                       {"effects": {"transit_access": 2, "network_cohesion": 2}}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.submit(command={**self.command, **change})
        with self.assertRaises(ValueError):
            self.submit(revision="stale")
        pending = self.submit()
        with self.assertRaises(ValueError):
            self.submit(state=pending)
        pending["requests"][0]["action"] = "altered"
        with self.assertRaises(ValueError):
            runner.verify_checkpoint(self.s, pending)

    def test_cannot_omit_authored_prerequisite(self):
        self.s["matrix_requirements"] = {"patron_a_routes":
            {"regional_security": {"comparison": "at_least", "threshold": 4}}}
        self.state = runner.initialize(self.s)
        with self.assertRaises(ValueError):
            self.submit()
        self.command["requirements"] = copy.deepcopy(self.s["matrix_requirements"]["patron_a_routes"])
        runner.verify_checkpoint(self.s, self.submit())

    def test_stronger_prerequisites_preserve_authority(self):
        self.s["matrix_requirements"] = {"patron_a_routes":
            {"regional_security": {"comparison": "at_least", "threshold": 4}}}
        self.state = runner.initialize(self.s)
        for comparison, threshold, accepted in (
                ("at_least", 4, True), ("at_least", 5, True),
                ("equal", 5, True), ("at_least", 3, False),
                ("at_most", 5, False), ("equal", 3, False)):
            command = copy.deepcopy(self.command)
            command["requirements"] = {"regional_security":
                {"comparison": comparison, "threshold": threshold}}
            with self.subTest(comparison=comparison, threshold=threshold):
                if accepted:
                    pending = self.submit(command=command)
                    runner.verify_checkpoint(self.s, pending)
                    runner.verify_checkpoint(self.s, self.finish(pending))
                else:
                    with self.assertRaises(ValueError):
                        self.submit(command=command)
        # No debit when stronger, legitimate guard is not yet met.
        command = copy.deepcopy(self.command)
        command["requirements"] = {"regional_security":
            {"comparison": "at_least", "threshold": 10}}
        final = self.finish(self.submit(command=command))
        self.assertEqual(final["requests"][0]["fulfillment"], "matrix_prerequisite_unmet")
        self.assertEqual(final["values"]["patron_a_free"], 8)

    def test_guard_implication_exhaustive_on_bounded_integer_domain(self):
        from strategic.runtime.novel_interventions import requirement_implies
        bounds = {"minimum": -2, "maximum": 3}
        values = range(-2, 4)
        rules = [{"comparison": op, "threshold": n}
                 for op in ("at_least", "at_most", "equal") for n in values]
        def allowed(rule):
            n = rule["threshold"]
            return {v for v in values if {"at_least": v >= n,
                "at_most": v <= n, "equal": v == n}[rule["comparison"]]}
        for proposed in rules:
            for authored in rules:
                self.assertEqual(requirement_implies(proposed, authored, bounds),
                                 allowed(proposed) <= allowed(authored))
        self.assertFalse(requirement_implies(None, rules[0], bounds))

    def rival_command(self):
        return {"id": "limited-counter", "intent": "Apply limited counterpressure",
                "rationale": "Use existing counterpressure capability.",
                "funding": {"kind": "reserve", "account": "patron_b", "amount": 3},
                "effects": {"transit_access": -1}, "requirements": {}}

    def test_independent_novel_orders_cancel_without_information_leak(self):
        pending = self.submit()
        rival = runner.faction_packet(self.s, pending, "patron_b")
        other = runner.faction_packet(self.s, pending, "patron_c")
        player = observe(self.s, pending, "patron_a")
        pending = runner.accept_faction_choice(self.s, pending, "patron_b", rival,
            {"packet_id": rival["packet_id"], "action": {"intervention": self.rival_command()}})
        self.assertEqual(observe(self.s, pending, "patron_a"), player)
        self.assertEqual(runner.faction_packet(self.s, pending, "patron_c"), other)
        with self.assertRaises(ValueError):
            runner.faction_packet(self.s, pending, "patron_b")
        self.assertEqual(observe(self.s, pending, "patron_b")["reserve_accounts"]
                         ["patron_b"]["pending_gross_allocations"], 3)
        for actor in self.s["model_factions"]:
            if actor == "patron_b":
                continue
            packet = runner.faction_packet(self.s, pending, actor)
            pending = runner.accept_faction_choice(self.s, pending, actor, packet,
                {"packet_id": packet["packet_id"], "action": None})
        final = runner.advance(self.s, pending)
        self.assertEqual(final["values"]["transit_access"], 5)
        self.assertEqual(final["values"]["patron_a_free"], 5)
        self.assertEqual(final["values"]["patron_b_free"], 5)
        self.assertEqual(final["requests"][1]["origin"], "model")
        self.assertEqual(final["requests"][1]["matrix_contribution"], {"transit_access": -1})
        runner.verify_checkpoint(self.s, final)

    def test_model_novel_requires_own_capability_and_packet(self):
        packet = runner.faction_packet(self.s, self.state, "patron_b")
        original = runner.digest(self.state)
        for command in (self.command, {**self.rival_command(), "effects": {"transit_access": -3}}):
            with self.assertRaises(ValueError):
                runner.accept_faction_choice(self.s, self.state, "patron_b", packet,
                    {"packet_id": packet["packet_id"], "action": {"intervention": command}})
        with self.assertRaises(ValueError):
            runner.accept_faction_choice(self.s, self.state, "patron_b", packet,
                {"packet_id": "stale", "action": {"intervention": self.rival_command()}})
        with self.assertRaises(ValueError):
            runner.submit_novel(self.s, self.state, "patron_b", original, self.rival_command())
        self.assertEqual(runner.digest(self.state), original)

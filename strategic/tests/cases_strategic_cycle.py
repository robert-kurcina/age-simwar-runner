import json
from copy import deepcopy
from pathlib import Path
import unittest
from unittest.mock import patch

from age_runtime.core import runner, faction_deliberation as fd
from age_runtime.core import strategic_interaction as gm, strategic_cycle as sc
from age_runtime.core import strategic_settlement as ss
from age_runtime.core.observations import observe


class StrategicCycleTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[2] / "strategic/scenarios/qualification"
        self.s = json.loads((root / "strait-compact-s5a.json").read_text())
        self.opening = json.loads((root / "strait-compact-s5a-opening.json").read_text())
        self.state = self.initialize()

    def initialize(self):
        state = runner.initialize(self.s)
        return runner.establish_context(self.s, state, runner.digest(state), self.opening)

    def window(self, state, actors, intents=None, messages=None):
        intents, messages = intents or {}, messages or {}
        w = fd.open_window(self.s, state, actors)
        choices = {a: {"packet_id": p["packet_id"], "intent": intents.get(a),
                       "limits": [], "messages": messages.get(a, [])}
                   for a, p in w["packets"].items()}
        e = gm.exchange(self.s, state, w, choices)
        p = {"exchange_id": e["exchange_id"], "actors": {}, "interactions": []}
        for a, choice in choices.items():
            active = choice["intent"] is not None
            p["actors"][a] = {"disposition": "proposed" if active else
                              ("communication_only" if choice["messages"] else "restraint"),
                              "assessment": "Consider actual means." if active else "No new action.",
                              "proposed_terms": "Authorize own initiative." if active else None,
                              "evidence": ["intent:" + a]}
        return w, choices, e, p

    def round(self, state, actors, intents=None, messages=None, actions=None):
        w, c, e, p = self.window(state, actors, intents, messages)
        actions = actions or {}
        args = (self.s, state, w, c, e, p)
        release = sc.prepare(*args, actions)
        packets = sc.authorization_packets(*args, release, release["release_id"])
        responses = {a: {"packet_id": packet["packet_id"], "approved": True,
                         "reason": "Accepted exact terms."} for a, packet in packets.items()}
        receipt = sc.review_round(*args, release, release["release_id"], responses)
        return {"kind": "unilateral", "window": w, "choices": c, "exchange": e,
                "proposal": p, "release": release, "approve": release["release_id"],
                "responses": responses, "confirmation_id": receipt["confirmation_id"]}

    def stage(self, state, row):
        return sc.confirm_round(self.s, state, row["window"], row["choices"], row["exchange"],
                                row["proposal"], row["release"], row["approve"],
                                row["responses"], row["confirmation_id"])["checkpoint"]

    def advance(self, rounds, actors, windows=None):
        return sc.review_advance(self.s, self.state, rounds, required_actors=actors,
                                 response_windows=windows or [], basis="Reviewed actual windows.")

    def action_round(self):
        effects = [{"id": "inc:east_notice", "kind": "administrative_detail",
                    "label": "New eastern service",
                    "description": "League announced a new independently operated service.",
                    "audience": ["league", "maris"], "basis": "Synthetic immediate announcement."}]
        return self.round(self.state, ["league", "maris"],
                          intents={"league": "Develop an independent service."},
                          actions={"league": {"terms": "Announce a service; no borrowing.",
                                              "effects": effects}})

    def test_unilateral_does_not_require_rival_consent_and_persists_policy(self):
        row = self.action_round()
        self.assertEqual(set(row["responses"]), {"league"})
        before = runner.digest(self.state)
        state = self.stage(self.state, row)
        runner.verify_checkpoint(self.s, state)
        self.assertEqual(state["minute"], self.state["minute"])
        self.assertEqual(state["values"], self.state["values"])
        maris = observe(self.s, state, "maris")["established_context"]
        league = observe(self.s, state, "league")["established_context"]
        self.assertIn("inc:east_notice", maris)
        self.assertIn(sc._policy_id("league"), league)
        self.assertNotIn(sc._policy_id("league"), maris)
        self.assertIn("no borrowing", league[sc._policy_id("league")]["description"])
        self.assertEqual(runner.digest(self.state), before)
        with self.assertRaises(ValueError):
            self.stage(state, row)
        with self.assertRaises(ValueError):
            self.advance([row], ["league", "maris"])
        response = self.round(state, ["maris"])
        review = self.advance([row, response], ["league", "maris"])
        result = sc.confirm_advance(self.s, self.state, [row, response],
            required_actors=["league", "maris"], response_windows=[],
            basis="Reviewed actual windows.", advance_id=review["advance_id"])
        self.assertEqual(result["checkpoint"]["minute"], self.s["turn_minutes"])
        runner.verify_checkpoint(self.s, result["checkpoint"])

    def test_refusal_and_missing_authorization_do_not_stage(self):
        row = self.action_round()
        before = runner.digest(self.state)
        for responses in ({}, {**row["responses"], "league": {
                **row["responses"]["league"], "approved": False}}):
            bad = {**row, "responses": responses}
            with self.assertRaises(ValueError):
                self.stage(self.state, bad)
        self.assertEqual(runner.digest(self.state), before)

    def test_new_speech_requires_fresh_recipient_window(self):
        row = self.round(self.state, ["league", "ridge"],
                         messages={"league": [{"recipients": ["ridge"], "claim": "Discuss access?"}]})
        staged = self.stage(self.state, row)
        with self.assertRaises(ValueError):
            self.advance([row], ["league", "ridge"])
        fresh = self.round(staged, ["ridge"])
        self.assertIn("Discuss access?", json.dumps(fresh["window"]["packets"]["ridge"]))
        self.assertEqual(self.advance([row, fresh], ["league", "ridge"])["end_minute"],
                         self.s["turn_minutes"])

    def test_sequential_settlement_in_cycle(self):
        first = self.round(self.state, ["league"],
                           messages={"league": [{"recipients": ["ridge"], "claim": "Discuss survey?"}]})
        state = self.stage(self.state, first)
        w, c, e, p = self.window(state, ["ridge"], intents={"ridge": "Agree to discuss a survey."})
        p["interactions"] = [{"actors": ["ridge", "league"], "assessment": "Possible cooperation.",
                             "possible_consequence": "A discussion.", "evidence": ["intent:ridge"]}]
        args = (self.s, state, w, c, e, p)
        offer = {"id": "inc:survey_terms", "initiator": "ridge", "parties": ["ridge", "league"],
                 "label": "Survey discussion", "terms": "Agree to discuss a survey; no work authorized."}
        release = ss.prepare(*args, offer)
        packets = ss.consent_packets(*args, release, release["release_id"])
        responses = {a: {"packet_id": x["packet_id"], "approved": True, "reason": "Agreed."}
                     for a, x in packets.items()}
        receipt = ss.review_consent(*args, release, release["release_id"], responses)
        second = {"kind": "settlement", "window": w, "choices": c, "exchange": e, "proposal": p,
                  "release": release, "approve": release["release_id"], "responses": responses,
                  "confirmation_id": receipt["confirmation_id"]}
        review = self.advance([first, second], ["league", "ridge"])
        result = sc.confirm_advance(self.s, self.state, [first, second],
            required_actors=["league", "ridge"], response_windows=[],
            basis="Reviewed actual windows.", advance_id=review["advance_id"])
        self.assertIn("inc:survey_terms", observe(self.s, result["checkpoint"], "ridge")["established_context"])
        self.assertNotIn("inc:survey_terms", observe(self.s, result["checkpoint"], "maris")["established_context"])

    def test_unresolved_proposal_deadline_duplicate_and_missing_actor_block(self):
        pending = self.round(self.state, ["league"], intents={"league": "Explore a new option."})
        with self.assertRaises(ValueError):
            self.advance([pending], ["league"])
        quiet = self.round(self.state, ["maris"])
        with self.assertRaises(ValueError):
            self.advance([quiet], ["maris", "ridge"])
        with self.assertRaises(ValueError):
            self.advance([quiet], ["maris"], [{"due_minute": 10, "reason": "Answer offer."}])
        with self.assertRaises(ValueError):
            self.advance([quiet, quiet], ["maris"])
        review = self.advance([quiet], ["maris"])
        with self.assertRaises(ValueError):
            sc.confirm_advance(self.s, self.state, [quiet], required_actors=["maris"],
                response_windows=[], basis="Reviewed actual windows.", advance_id="wrong")
        self.assertEqual(review["status"], "requires_referee_confirmation")

    def test_mid_interval_delivery_blocks_and_boundary_delivery_allowed(self):
        for delay in (10, self.s["turn_minutes"]):
            self.s["communication_delay_minutes"] = {"league": {"ridge": delay}}
            self.state = self.initialize()
            row = self.round(self.state, ["league", "ridge"],
                             messages={"league": [{"recipients": ["ridge"], "claim": "Offer."}]})
            state = self.stage(self.state, row)
            self.assertNotIn("Offer.", json.dumps(observe(self.s, state, "ridge")))
            if delay == 10:
                with self.assertRaises(ValueError):
                    self.advance([row], ["league", "ridge"])
            else:
                review = self.advance([row], ["league", "ridge"])
                result = sc.confirm_advance(self.s, self.state, [row],
                    required_actors=["league", "ridge"], response_windows=[],
                    basis="Reviewed actual windows.", advance_id=review["advance_id"])
                self.assertIn("Offer.", json.dumps(observe(self.s, result["checkpoint"], "ridge")))
                quiet = self.round(result["checkpoint"], ["league"])
                with self.assertRaises(ValueError):
                    sc.review_advance(self.s, result["checkpoint"], [quiet],
                        required_actors=["league"], response_windows=[], basis="Check deliveries.")

    def test_local_authorization_is_actor_scoped(self):
        row = self.action_round()
        args = (self.s, self.state, row["window"], row["choices"], row["exchange"], row["proposal"],
                row["release"], row["approve"])
        packets = sc.authorization_packets(*args)
        text = sc.authorization_prompt(packets["league"])
        self.assertNotIn("inc:maris", text)
        self.assertNotIn(row["release"]["revision"], text)
        self.assertNotIn("Synthetic immediate announcement.", text)
        with patch("age_runtime.interfaces.local_model.complete_json",
                   return_value=row["responses"]["league"]) as infer:
            result = sc.collect_local(*args, player_actor="maris", player_response=None, model="test")
        self.assertEqual(result, row["responses"])
        self.assertEqual(infer.call_count, 1)
        with patch("age_runtime.interfaces.local_model.complete_json") as infer:
            with self.assertRaises(ValueError):
                sc.collect_local(*args, player_actor="league", player_response=None, model="test")
            infer.assert_not_called()

    def test_failed_native_batch_leaves_original_unchanged(self):
        row = self.action_round()
        before = runner.digest(self.state)
        native = runner.establish_context
        calls = []
        def fail_second(*args):
            calls.append(1)
            if len(calls) == 2:
                raise ValueError("synthetic failure")
            return native(*args)
        with patch.object(runner, "establish_context", side_effect=fail_second):
            with self.assertRaises(ValueError):
                self.stage(self.state, row)
        self.assertEqual(len(calls), 2)
        self.assertEqual(runner.digest(self.state), before)

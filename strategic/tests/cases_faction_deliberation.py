import json
from copy import deepcopy
from pathlib import Path
import unittest
from unittest.mock import patch

from strategic.runtime import runner, faction_deliberation as fd
from strategic.runtime.observations import observe


class FactionDeliberationTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[2] / "strategic/scenarios/qualification"
        self.s = json.loads((root / "strait-compact-s5a.json").read_text())
        opening = json.loads((root / "strait-compact-s5a-opening.json").read_text())
        state = runner.initialize(self.s)
        self.state = runner.establish_context(self.s, state, runner.digest(state), opening)
        self.actors = ["maris", "ridge", "league", "guild"]

    @staticmethod
    def choice(packet, intent=None, limits=None, messages=None):
        return {"packet_id": packet["packet_id"], "intent": intent,
                "limits": limits or [], "messages": messages or []}

    def batch(self):
        window = fd.open_window(self.s, self.state, self.actors)
        responses = {actor: self.choice(p) for actor, p in window["packets"].items()}
        responses["league"] = self.choice(window["packets"]["league"],
            "Develop eastern producer distribution cooperatives.", ["No new debt."],
            [{"recipients": ["ridge"], "claim": "Would Ridge consider a joint survey?"}])
        return window, responses

    def test_frozen_scoped_packets(self):
        window, responses = self.batch()
        self.assertEqual(window, fd.open_window(self.s, self.state, list(reversed(self.actors))))
        north = window["packets"]["maris"]
        self.assertNotIn("revision", north)
        self.assertNotIn("inc:league", json.dumps(north))
        self.assertIn("inc:maris", north["observation"]["established_context"])
        self.assertEqual(north, fd.actor_packet(self.s, self.state, "maris"))
        review = fd.gm_exchange(self.s, self.state, window, responses)
        self.assertIn("inc:league", review["established"])
        self.assertNotIn("responses", north)
        self.assertIn("Develop eastern", fd.gm_prompt(review))
        self.assertEqual(review["revision"], runner.digest(self.state))

    def test_actual_adapter_delivery_with_explicit_player(self):
        packet = fd.actor_packet(self.s, self.state, "maris")
        human = self.choice(packet, "PLAYER_PRIVATE_INTENT", ["Reserve protected."])
        before = runner.digest(self.state)
        delivered = []

        def infer(prompt, model, base, timeout, **kwargs):
            data = json.loads(prompt.split("\n", 1)[1])
            self.assertNotIn("PLAYER_PRIVATE_INTENT", prompt)
            for other in delivered:
                self.assertNotIn("PRIVATE_PLAN_" + other, prompt)
            actor = data["actor"]
            delivered.append(actor)
            return self.choice(data, "PRIVATE_PLAN_" + actor)

        with patch("strategic.runtime.local_model.complete_json", side_effect=infer) as call:
            trace = fd.collect_local(self.s, self.state, self.actors, player_actor="maris",
                                     player_response=human, model="test")
        self.assertEqual(call.call_count, 3)
        self.assertEqual(delivered, ["guild", "league", "ridge"])
        self.assertEqual(trace["responses"]["maris"], human)
        self.assertEqual(runner.digest(self.state), before)
        self.assertIn("PRIVATE_PLAN_league", trace["gm_prompt"])
        with patch("strategic.runtime.local_model.complete_json") as call:
            with self.assertRaises(ValueError):
                fd.collect_local(self.s, self.state, self.actors, player_actor="maris",
                                 player_response=None, model="test")
            call.assert_not_called()

    def test_invalid_missing_and_stale_responses(self):
        w, r = self.batch()
        bad = deepcopy(r)
        del bad["ridge"]
        with self.assertRaises(ValueError):
            fd.gm_exchange(self.s, self.state, w, bad)
        bad = deepcopy(r)
        bad["ridge"] = r["league"]
        with self.assertRaises(ValueError):
            fd.gm_exchange(self.s, self.state, w, bad)
        bad = deepcopy(r)
        bad["league"]["messages"][0]["recipients"] = ["league"]
        with self.assertRaises(ValueError):
            fd.gm_exchange(self.s, self.state, w, bad)
        altered = deepcopy(w)
        altered["packets"]["ridge"]["observation"]["minute"] += 1
        with self.assertRaises(ValueError):
            fd.gm_exchange(self.s, self.state, altered, r)
        state = runner.advance(self.s, self.state)
        with self.assertRaises(ValueError):
            fd.gm_exchange(self.s, state, w, r)

    def test_shared_private_prose_budget_preserves_grouped_conditions(self):
        # Synthetic equivalent of the H5.2 live failure: a 384-character
        # grouped condition, not a different decision or altered authorization.
        packet = fd.actor_packet(self.s, self.state, "ridge")
        limit = ("Keep independent access; preserve reserves; require actual consent. " * 8)[:383] + "."
        intent = "Develop a cooperative corridor. " * 30
        response = self.choice(packet, intent.strip(), [limit])
        self.assertGreater(len(response["intent"]), 800)
        self.assertEqual(len(limit), 384)
        self.assertEqual(fd.validate_choice(packet, response), response)
        w = fd.open_window(self.s, self.state, ["ridge"])
        review = fd.gm_exchange(self.s, self.state, w, {"ridge": response})
        self.assertEqual(review["choices"]["ridge"], response)
        self.assertIn(limit, fd.gm_prompt(review))
        self.assertNotIn(limit, fd.actor_prompt(fd.actor_packet(self.s, self.state, "maris")))
        self.assertEqual(fd.validate_choice(packet, self.choice(packet, "A" * 1000, ["B" * 760]))["limits"], ["B" * 760])
        short = self.choice(packet, "Consider alternatives.\nNo new debt.", ["Consent.\tReserve."] * fd.MAX_LIMITS)
        self.assertEqual(fd.validate_choice(packet, short), short)

    def test_shared_budget_still_rejects_unsafe_or_oversized_envelopes(self):
        packet = fd.actor_packet(self.s, self.state, "ridge")
        cases = [
            (self.choice(packet, "A" * 1000, ["B" * 761]), r"intent \+ limits: 1761 characters exceeds shared budget 1760"),
            (self.choice(packet, "A" * 1761), "intent: 1761 characters exceeds 1760"),
            (self.choice(packet, "Intent", ["a"] * (fd.MAX_LIMITS + 1)), "limits: expected list"),
            (self.choice(packet, "Intent", ["bad\x00control"]), r"limits\[0\]: disallowed control character"),
            (self.choice(packet, "Intent", [" "]), r"limits\[0\]: expected nonempty text"),
            (self.choice(packet, "Intent", messages=[{"recipients": ["maris"], "claim": "x" * 801}]), r"messages\[0\]\.claim: 801 characters exceeds 800"),
            (self.choice(packet, "Intent", messages=[{"recipients": ["maris"], "claim": "PRIVATE\nMARKER"}]), r"messages\[0\]\.claim: invalid native communication text"),
            (self.choice(packet, "Intent", messages=[{"recipients": ["maris", "maris"], "claim": "Offer"}]), r"messages\[0\]\.recipients"),
            ({**self.choice(packet), "packet_id": "stale"}, "packet_id: mismatched faction packet"),
            ({**self.choice(packet), "approved": True}, "response: expected exactly"),
        ]
        for response, reason in cases:
            with self.subTest(reason=reason), self.assertRaisesRegex(fd.ChoiceValidationError, reason) as caught:
                fd.validate_choice(packet, response)
            self.assertNotIn("PRIVATE", str(caught.exception))
        valid = self.choice(packet, "Intent", messages=[{"recipients": ["maris"], "claim": "x" * 400}])
        self.assertEqual(fd.validate_choice(packet, valid), valid)

    def test_shared_speech_budget_and_native_claim_stage(self):
        packet = fd.actor_packet(self.s, self.state, "ridge")
        msg = lambda n: {"recipients": ["maris"], "claim": "x" * n}
        valid = self.choice(packet, "Consider an offer.", messages=[msg(427), msg(800), msg(373)])
        self.assertEqual(fd.validate_choice(packet, valid), valid)
        invalid = self.choice(packet, "Consider an offer.", messages=[msg(800), msg(800), msg(1)])
        with self.assertRaisesRegex(fd.ChoiceValidationError, "1601 characters exceeds shared budget 1600"):
            fd.validate_choice(packet, invalid)
        w = fd.open_window(self.s, self.state, ["ridge"])
        r = {"ridge": valid}
        exchange = fd.gm_exchange(self.s, self.state, w, r)
        candidate = fd.stage_communications(self.s, self.state, w, r, exchange["review_id"])
        messages = [x["communication"]["claim"] for x in candidate["requests"] if x["origin"] == "communication"]
        self.assertEqual(messages, [m["claim"] for m in valid["messages"]])
        runner.verify_checkpoint(self.s, candidate)
        with self.assertRaises(ValueError):
            runner.communicate(self.s, self.state, "ridge", runner.digest(self.state),
                               {"id": "oversize", **msg(801)})

    def test_native_speech_stage_does_not_commit_private_intent(self):
        w, r = self.batch()
        review = fd.gm_exchange(self.s, self.state, w, r)
        before = runner.digest(self.state)
        with self.assertRaises(ValueError):
            fd.stage_communications(self.s, self.state, w, r, "wrong")
        result = fd.stage_communications(self.s, self.state, w, r, review["review_id"])
        runner.verify_checkpoint(self.s, result)
        self.assertEqual(result["minute"], self.state["minute"])
        self.assertEqual(runner.digest(self.state), before)
        self.assertEqual(len(result["requests"]), len(self.state["requests"]) + 1)
        self.assertIn("joint survey", json.dumps(observe(self.s, result, "ridge")))
        self.assertNotIn("joint survey", json.dumps(observe(self.s, result, "maris")))
        self.assertNotIn("distribution cooperatives", json.dumps(result))
        self.assertNotIn("No new debt", json.dumps(result))
        with self.assertRaises(ValueError):
            fd.stage_communications(self.s, result, w, r, review["review_id"])
        fresh = fd.actor_packet(self.s, result, "ridge")
        self.assertIn("joint survey", json.dumps(fresh))

    def test_failed_stage_does_not_mutate_input(self):
        w, r = self.batch()
        r["ridge"] = self.choice(w["packets"]["ridge"], "Offer terms",
            messages=[{"recipients": ["league"], "claim": "I can discuss terms."}])
        review = fd.gm_exchange(self.s, self.state, w, r)
        before = runner.digest(self.state)
        native = runner.communicate
        calls = []

        def fail_second(*args):
            calls.append(1)
            if len(calls) == 2:
                raise ValueError("synthetic native validation failure")
            return native(*args)

        with patch.object(runner, "communicate", side_effect=fail_second):
            with self.assertRaises(ValueError):
                fd.stage_communications(self.s, self.state, w, r, review["review_id"])
        self.assertEqual(len(calls), 2)
        self.assertEqual(runner.digest(self.state), before)

    def test_inference_failure_and_terminal(self):
        before = runner.digest(self.state)
        human = self.choice(fd.actor_packet(self.s, self.state, "maris"))
        with patch("strategic.runtime.local_model.complete_json",
                   side_effect=TimeoutError("synthetic")):
            with self.assertRaises(TimeoutError):
                fd.collect_local(self.s, self.state, self.actors, player_actor="maris",
                                 player_response=human, model="test")
        self.assertEqual(runner.digest(self.state), before)
        state = self.state
        while state["minute"] < self.s["end_minute"]:
            state = runner.advance(self.s, state)
        with self.assertRaises(ValueError):
            fd.open_window(self.s, state, self.actors)

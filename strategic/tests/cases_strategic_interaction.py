import json
from copy import deepcopy
from pathlib import Path
import unittest
from unittest.mock import patch

from strategic.runtime import runner, faction_deliberation as fd
from strategic.runtime import strategic_interaction as gm


class StrategicInteractionTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[2] / "strategic/scenarios/qualification"
        self.s = json.loads((root / "strait-compact-s5a.json").read_text())
        opening = json.loads((root / "strait-compact-s5a-opening.json").read_text())
        state = runner.initialize(self.s)
        self.state = runner.establish_context(self.s, state, runner.digest(state), opening)
        self.w = fd.open_window(self.s, self.state, ["maris", "league", "ridge", "guild"])
        self.r = {a: {"packet_id": p["packet_id"], "intent": None,
                      "limits": [], "messages": []} for a, p in self.w["packets"].items()}
        self.r["league"]["intent"] = "Explore a producer cooperative."
        self.r["league"]["limits"] = ["No new borrowing."]
        self.r["ridge"]["messages"] = [{"recipients": ["league"], "claim": "We can discuss access."}]

    def packet(self, **kwargs):
        return gm.exchange(self.s, self.state, self.w, self.r, **kwargs)

    def answer(self, packet):
        rows = {a: {"disposition": "restraint", "assessment": "No new action.",
                    "proposed_terms": None, "evidence": ["intent:" + a]}
                for a in self.r}
        rows["ridge"]["disposition"] = "communication_only"
        rows["league"] = {"disposition": "proposed", "assessment": "Potential survey.",
                          "proposed_terms": "Explore without debt; obtain Ridge consent.",
                          "evidence": ["intent:league", "detail:inc:geography"]}
        return {"exchange_id": packet["exchange_id"], "actors": rows,
                "interactions": [{"actors": ["league", "ridge"],
                                  "assessment": "Interests may overlap.",
                                  "possible_consequence": "A survey may be negotiated.",
                                  "evidence": ["intent:league", "intent:ridge"]}]}

    def validate(self, packet, response):
        return gm.review(self.s, self.state, self.w, self.r, packet, response)

    def test_tp1c_deferred_objective_is_not_execution_authority(self):
        from strategic.runtime import strategic_cycle as cycle
        self.r["guild"]["deferred_intent"] = "Seek access for a future funded survey."
        packet = self.packet()
        proposal = self.answer(packet)
        proposal["actors"]["guild"]["disposition"] = "deferred"
        self.validate(packet, proposal)
        altered = deepcopy(proposal)
        altered["actors"]["guild"].update(disposition="proposed", proposed_terms="Fund a survey now.")
        with self.assertRaisesRegex(ValueError, "cannot substitute"):
            self.validate(packet, altered)
        altered = deepcopy(proposal)
        altered["actors"]["league"].update(disposition="deferred", proposed_terms=None)
        with self.assertRaisesRegex(ValueError, "cannot erase"):
            self.validate(packet, altered)
        with self.assertRaises(ValueError):
            cycle.prepare(self.s, self.state, self.w, self.r, packet, proposal,
                          {"guild": {"terms": "Fund a survey now.", "effects": []}})
        # The optional field does not expand the original private prose budget.
        response = deepcopy(self.r["guild"])
        response["deferred_intent"] = "x" * fd.MAX_PRIVATE_PROSE
        response["limits"] = ["No expenditure."]
        with self.assertRaisesRegex(ValueError, "shared budget"):
            fd.validate_choice(self.w["packets"]["guild"], response)
        legacy = deepcopy(self.r["guild"])
        del legacy["deferred_intent"]
        self.assertNotIn("deferred_intent", fd.validate_choice(self.w["packets"]["guild"], legacy))
        response = {**legacy, "deferred_intent": None}
        self.assertIsNone(fd.validate_choice(self.w["packets"]["guild"], response)["deferred_intent"])

    def test_cp2b_references_preserve_actor_scope_and_canonical_evidence(self):
        original = self.packet()
        legacy = gm.delivery_exchange(original)
        compact = gm.compact_delivery(legacy)
        self.assertEqual(compact["evidence_index"], legacy["evidence_index"])
        self.assertEqual(compact["exchange_id"], legacy["exchange_id"])
        self.assertEqual(legacy, original)
        self.assertEqual(self.expand_compact(compact), legacy)
        self.assertIn("Private compact referee packet", gm.prompt(original, compact_context=True))
        self.assertNotIn("Private compact referee packet", gm.prompt(original))
        # The compact representation itself is never a native exchange.
        with self.assertRaises(ValueError):
            self.validate(compact, self.answer(original))
        self.assertEqual(self.validate(original, self.answer(original)), self.validate(self.packet(), self.answer(original)))

        # Exact observations are factored; a redacted/older view or nonmatching
        # report stays inline and cannot be inflated to current private truth.
        packet = deepcopy(original)
        obs = packet["observations"]["maris"]
        ident = "inc:geography"
        obs["established_context"][ident]["description"] = "Older actor-visible report."
        ref = "claim:synthetic"
        packet["evidence_index"][ref] = {"kind": "recorded_speech_not_proof",
                                         "speaker": "ridge", "minute": 0,
                                         "message": {"id": "synthetic", "recipients": ["maris"],
                                                     "claim": "Conditional offer."}}
        observation = {"id": "synthetic", "recipients": ["maris"], "claim": "Conditional offer.",
                       "minute": 0, "turn": 0, "speaker": "ridge"}
        obs["communications"] = [observation, {**observation, "claim": "Actor-specific differing report."}]
        before = deepcopy(packet)
        compact = gm.compact_delivery(packet)
        self.assertEqual(packet, before)
        view = compact["observations"]["maris"]
        self.assertEqual(view["communications"][0], {"evidence_ref": ref, "turn": 0})
        self.assertEqual(view["communications"][1], obs["communications"][1])
        self.assertEqual(view["established_context"][ident], obs["established_context"][ident])
        self.assertEqual(self.expand_compact(compact), packet)
        self.assertNotIn("synthetic", json.dumps(compact["observations"]["league"]))

    @staticmethod
    def expand_compact(compact):
        result = deepcopy(compact)
        evidence = result["evidence_index"]
        result["choices"] = {actor: evidence[ref]["choice"] for actor, ref in result["choices"].items()}
        for observation in result["observations"].values():
            for i, record in enumerate(observation.get("communications", [])):
                if "evidence_ref" in record:
                    row = evidence[record["evidence_ref"]]
                    observation["communications"][i] = {**row["message"], "speaker": row["speaker"],
                                                        "minute": row["minute"], "turn": record["turn"]}
            for ident, record in observation.get("established_context", {}).items():
                if "evidence_ref" in record:
                    row = evidence[record["evidence_ref"]]["record"]
                    observation["established_context"][ident] = {k: row[k] for k in record["fields"]}
        return result

    def test_cp2b_provider_reported_usage_only_numeric_counters(self):
        from age_runtime.interfaces.model_transport import reported_usage
        self.assertEqual(reported_usage({}), {})
        self.assertEqual(reported_usage({"usage": {"prompt_tokens": 123, "completion_tokens": 17,
                                                    "total_tokens": 140,
                                                    "prompt_tokens_details": {"cached_tokens": 100, "text": "private"},
                                                    "completion_tokens_details": {"reasoning_tokens": 5},
                                                    "output_tokens": True, "input_tokens": -1,
                                                    "other": "private"}}),
                         {"prompt_tokens": 123, "completion_tokens": 17, "total_tokens": 140,
                          "prompt_tokens_details": {"cached_tokens": 100},
                          "completion_tokens_details": {"reasoning_tokens": 5}})

    def test_cp2b_reserved_effects_are_read_only_and_native_guard_remains(self):
        from strategic.runtime import strategic_cycle as cycle, establishment, pilot_support
        packet = self.packet()
        proposal = self.answer(packet)
        reviewed = self.validate(packet, proposal)
        prompt = pilot_support.draft_prompt(packet, reviewed, compact_context=True)
        for prefix in (cycle.POLICY_PREFIX, cycle.REFUSAL_PREFIX, establishment.OCCURRENCE_PREFIX):
            self.assertIn(prefix, prompt)
            effect = {"id": prefix + "test", "kind": "administrative_detail", "label": "Invalid",
                      "description": "Unsupported duplicate native record.", "audience": ["league"],
                      "basis": "Test fixture."}
            with self.assertRaisesRegex(ValueError, "duplicate or reserved effect identity"):
                cycle.prepare(self.s, self.state, self.w, self.r, packet, proposal,
                              {"league": {"terms": "Assess own opportunity.", "effects": [effect]}})

    def test_cp2b_transport_usage_callback_keeps_original_response(self):
        from io import BytesIO
        from age_runtime.interfaces import model_transport
        usage = {"prompt_tokens": 10, "completion_tokens": 2,
                 "completion_tokens_details": {"reasoning_tokens": 1}, "total_tokens": 12}
        model_envelope = {"choices": [{"message": {"content": '{"ok":true}', "reasoning_content": "not recorded"}}],
                          "usage": usage}
        actual = []
        with patch.object(model_transport, "build_opener") as opener:
            opener.return_value.open.return_value = BytesIO(json.dumps(model_envelope).encode())
            response = model_transport.complete_json("fixture", "mock", usage_callback=actual.append)
        self.assertEqual(response, {"ok": True})
        self.assertEqual(actual, [usage])

    def test_review_is_private_advisory_and_read_only(self):
        before = runner.digest(self.state)
        p = self.packet()
        result = self.validate(p, self.answer(p))
        self.assertEqual(result["status"], "advisory_only")
        self.assertEqual(result["affected_party_candidates"], ["league", "ridge"])
        self.assertIn("contextual_direction", p)
        self.assertIn("inc:league", json.dumps(p))
        self.assertNotIn("inc:league", json.dumps(self.w["packets"]["maris"]))
        self.assertNotIn("contextual_direction", self.w["packets"]["league"])
        self.assertEqual(runner.digest(self.state), before)
        self.assertEqual(result, self.validate(p, self.answer(p)))

    def test_direction_control_and_actual_adapter_delivery(self):
        for enabled in (False, True):
            p = self.packet(contextual_direction=enabled)
            with patch("strategic.runtime.local_model.complete_json",
                       return_value=self.answer(p)) as infer:
                trace = gm.propose_local(self.s, self.state, self.w, self.r,
                                         model="test", contextual_direction=enabled)
            delivered = infer.call_args.args[0]
            self.assertEqual("contextual_direction" in trace["exchange"], enabled)
            self.assertEqual("Use these private evidence-linked reminders" in delivered, enabled)
            self.assertIn("Explore a producer cooperative.", delivered)
            self.assertIn("No new borrowing.", delivered)
            self.assertEqual(trace["review"]["status"], "advisory_only")

    def test_reject_missing_actor_erasure_and_fabricated_action(self):
        p = self.packet()
        a = self.answer(p)
        del a["actors"]["guild"]
        with self.assertRaises(ValueError):
            self.validate(p, a)
        a = self.answer(p)
        a["actors"]["guild"] = deepcopy(a["actors"]["league"])
        with self.assertRaises(ValueError):
            self.validate(p, a)
        a = self.answer(p)
        a["actors"]["league"] = deepcopy(a["actors"]["maris"])
        with self.assertRaises(ValueError):
            self.validate(p, a)

    def test_reject_unknown_references_parties_and_commands(self):
        p = self.packet()
        a = self.answer(p)
        a["actors"]["league"]["evidence"] = ["detail:inc:imaginary"]
        with self.assertRaises(ValueError):
            self.validate(p, a)
        a = self.answer(p)
        a["interactions"][0]["actors"].append("invented")
        with self.assertRaises(ValueError):
            self.validate(p, a)
        a = self.answer(p)
        a["commands"] = [{"action": "advance"}]
        with self.assertRaises(ValueError):
            self.validate(p, a)
        a = self.answer(p)
        a["interactions"][0]["evidence"] = ["intent:maris"]
        with self.assertRaises(ValueError):
            self.validate(p, a)

    def test_host_choice_identity_bindings_are_separate_from_model_citations(self):
        p = self.packet()
        raw = self.answer(p)
        explicit = self.validate(p, raw)
        self.assertNotIn("host_choice_bindings", explicit)
        raw["actors"]["league"]["evidence"] = ["detail:inc:geography"]
        raw["interactions"][0]["evidence"] = ["detail:inc:league", "detail:inc:ridge"]
        # Towns is known but not selected this window: no invented current choice.
        raw["interactions"][0]["actors"].append("towns")
        before = deepcopy(raw)
        state_before = runner.digest(self.state)
        review = self.validate(p, raw)
        self.assertEqual(raw, before)
        self.assertEqual(review["actors"]["league"]["evidence"], ["detail:inc:geography"])
        self.assertEqual(review["interactions"][0]["evidence"], ["detail:inc:league", "detail:inc:ridge"])
        self.assertEqual(review["host_choice_bindings"], {
            "actors": {"league": ["intent:league"]},
            "interactions": {"0": ["intent:league", "intent:ridge"]}})
        self.assertEqual(review["status"], "advisory_only")
        self.assertEqual(review["review_id"], runner.digest({k:v for k,v in review.items() if k != "review_id"}))
        self.assertEqual(review, self.validate(p, raw))
        self.assertEqual(runner.digest(self.state), state_before)
        self.assertIn('"league": "intent:league"', gm.prompt(p))
        self.assertNotIn("host_choice_bindings", json.dumps(self.w["packets"]["maris"]))

    def test_bindings_do_not_repair_wrong_empty_duplicate_or_invented_citations(self):
        p = self.packet()
        for refs in ([], ["intent:maris"], ["detail:inc:unknown"],
                     ["detail:inc:geography", "detail:inc:geography"]):
            a = self.answer(p)
            a["actors"]["league"]["evidence"] = refs
            with self.subTest(refs=refs), self.assertRaisesRegex(gm.ReviewValidationError, r"actors\.league\.evidence"):
                self.validate(p, a)
        for refs in ([], ["intent:maris"], ["detail:inc:unknown"]):
            a = self.answer(p)
            a["interactions"][0]["evidence"] = refs
            with self.subTest(refs=refs), self.assertRaisesRegex(gm.ReviewValidationError, r"interactions\[0\]\.evidence"):
                self.validate(p, a)
        a = self.answer(p)
        a["interactions"][0]["actors"] = ["bank", "towns"]  # neither selected
        a["interactions"][0]["evidence"] = ["detail:inc:geography"]
        with self.assertRaisesRegex(gm.ReviewValidationError, r"interactions\[0\]\.actors"):
            self.validate(p, a)
        a = self.answer(p)
        a["actors"]["league"]["evidence"] = ["detail:inc:geography"]
        a["actors"]["league"]["assessment"] = "x" * 801
        with self.assertRaisesRegex(gm.ReviewValidationError, r"actors\.league\.assessment: 801 characters exceeds 800"):
            self.validate(p, a)

    def test_stale_tampered_and_failed_inference(self):
        p = self.packet()
        a = self.answer(p)
        changed = deepcopy(p)
        changed["choices"]["league"]["limits"] = []
        with self.assertRaises(ValueError):
            self.validate(changed, a)
        later = runner.advance(self.s, self.state)
        with self.assertRaises(ValueError):
            gm.review(self.s, later, self.w, self.r, p, a)
        before = runner.digest(self.state)
        with patch("strategic.runtime.local_model.complete_json", side_effect=TimeoutError):
            with self.assertRaises(TimeoutError):
                gm.propose_local(self.s, self.state, self.w, self.r, model="test")
        self.assertEqual(runner.digest(self.state), before)

    def test_speech_staging_order_canonical(self):
        original = fd.gm_exchange(self.s, self.state, self.w, self.r)
        reordered = deepcopy(self.w)
        reordered["packets"] = dict(reversed(list(reordered["packets"].items())))
        first = fd.stage_communications(self.s, self.state, self.w, self.r,
                                        original["review_id"])
        second = fd.stage_communications(self.s, self.state, reordered, self.r,
                                         original["review_id"])
        self.assertEqual(runner.digest(first), runner.digest(second))

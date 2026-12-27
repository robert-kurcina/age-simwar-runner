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

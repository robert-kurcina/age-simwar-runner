import json
from pathlib import Path
import unittest

from strategic.runtime import runner, referee_exchange, concern_exchange
from strategic.runtime.strategic_direction import state_only_staff_prompt, STAFF_DIRECTION, GM_DIRECTION
from strategic.runtime.strategic_revelation_trial import opening_for_trial


class StrategicDirectionTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[2] / "strategic/scenarios/qualification"
        cfg = json.loads((root / "harbor-compact-combined.json").read_text())
        self.spec = json.loads((root / cfg["scenario"]).read_text())
        opening = opening_for_trial(json.loads((root / cfg["opening"]).read_text()),
                                    cfg["opening_replacements"])
        state = runner.initialize(self.spec)
        self.state = runner.establish_context(self.spec, state, runner.digest(state), opening)

    def test_prompt_is_scoped_and_read_only(self):
        before = runner.digest(self.state)
        prompt = state_only_staff_prompt(self.spec, self.state, "meridian", initiative="meridian")
        body = json.loads(prompt.split("\n", 1)[1])
        self.assertTrue(body["orders_allowed"])
        self.assertIn("inc:meridian", body["observation"]["established_context"])
        self.assertNotIn("inc:haven", body["observation"]["established_context"])
        self.assertNotIn("cue_wings", prompt)
        self.assertEqual(runner.digest(self.state), before)
        self.assertIn("known unavailable", prompt)
        self.assertIn("claim is not proof", prompt)
        self.assertIn("Never choose or execute", prompt)

    def test_refresh_after_material_change_and_capacity(self):
        state = runner.establish_context(self.spec, self.state, runner.digest(self.state),
            {"details": [{"id": "inc:extra_cargo", "kind": "administrative_detail",
              "label": "Cargo", "description": "Extra cargo already booked; unavailable.",
              "audience": ["meridian", "haven"], "basis": "Synthetic test"}]})
        text = state_only_staff_prompt(self.spec, state, "meridian", initiative="meridian",
                                       occupied=("negotiating",))
        body = json.loads(text.split("\n", 1)[1])
        self.assertIn("unavailable", body["observation"]["established_context"]["inc:extra_cargo"]["description"])
        self.assertEqual(body["available_management_leads"], ["operations"])
        blocked = state_only_staff_prompt(self.spec, state, "meridian", initiative=None)
        self.assertFalse(json.loads(blocked.split("\n", 1)[1])["orders_allowed"])
        full = state_only_staff_prompt(self.spec, state, "meridian", initiative="meridian",
                                       occupied=("negotiating", "operations"))
        self.assertFalse(json.loads(full.split("\n", 1)[1])["orders_allowed"])
        with self.assertRaises(ValueError):
            state_only_staff_prompt(self.spec, state, "meridian", initiative="haven")

    def test_terminal_and_existing_prompt_integration(self):
        state = self.state
        for _ in range(6):
            state = runner.advance(self.spec, state)
        text = state_only_staff_prompt(self.spec, state, "meridian", initiative="meridian")
        body = json.loads(text.split("\n", 1)[1])
        self.assertTrue(body["terminal"])
        self.assertFalse(body["orders_allowed"])
        self.assertIn(STAFF_DIRECTION, referee_exchange.prompt({"test": True}))
        self.assertIn(GM_DIRECTION, concern_exchange.prompt({"test": True}))

    def test_dilemma_review_is_opt_in_and_preserves_actor_packet(self):
        from strategic.runtime.strategic_direction import DILEMMA_DIRECTION
        ordinary = state_only_staff_prompt(self.spec, self.state, "meridian", initiative="meridian")
        treatment = state_only_staff_prompt(self.spec, self.state, "meridian",
                                           initiative="meridian", dilemma_review=True)
        self.assertNotIn(DILEMMA_DIRECTION, ordinary)
        self.assertEqual(treatment.replace(DILEMMA_DIRECTION, ""), ordinary)
        self.assertEqual(json.loads(ordinary.split("\n", 1)[1]),
                         json.loads(treatment.split("\n", 1)[1]))
        for builder in (referee_exchange.prompt, concern_exchange.prompt):
            control = builder({"test": True})
            treated = builder({"test": True}, dilemma_review=True)
            self.assertEqual(treated.replace(DILEMMA_DIRECTION, ""), control)
            with self.assertRaises(ValueError):
                builder({}, dilemma_review="yes")
        with self.assertRaises(ValueError):
            state_only_staff_prompt(self.spec, self.state, "meridian",
                                    initiative="meridian", dilemma_review=1)

    def test_estuary_opening_and_private_preferences(self):
        from strategic.runtime.observations import observe
        root = Path(__file__).resolve().parents[2] / "strategic/scenarios/qualification"
        spec = json.loads((root / "estuary-assurance-state-only.json").read_text())
        opening = json.loads((root / "estuary-assurance-state-only-opening.json").read_text())
        state = runner.initialize(spec)
        state = runner.establish_context(spec, state, runner.digest(state), opening)
        runner.verify_checkpoint(spec, state)
        visible = observe(spec, state, "north")["established_context"]
        self.assertIn("inc:north", visible)
        self.assertIn("inc:joint", visible)
        self.assertNotIn("inc:south", visible)
        self.assertNotIn("inc:board", visible)

    def test_stakes_disclosure_common_to_both_treatments(self):
        from strategic.runtime.strategic_direction import STAKES_DISCLOSURE
        before = runner.digest(self.state)
        for enabled in (False, True):
            prompt = state_only_staff_prompt(self.spec, self.state, "meridian",
                initiative="meridian", dilemma_review=enabled)
            self.assertIn(STAKES_DISCLOSURE, prompt)
            body = json.loads(prompt.split("\n", 1)[1])
            self.assertNotIn("inc:haven", body["observation"]["established_context"])
            self.assertNotIn("STAKES_DISCLOSURE", body)
            self.assertIn(STAKES_DISCLOSURE,
                          referee_exchange.prompt({"test": True}, dilemma_review=enabled))
        self.assertIn("conditional on relevant counterpart responses", STAKES_DISCLOSURE)
        self.assertIn("not which response", STAKES_DISCLOSURE)
        self.assertIn("Never name or display", STAKES_DISCLOSURE)
        self.assertEqual(runner.digest(self.state), before)

    def test_punctuated_guidance_is_shared_and_not_execution_authority(self):
        from strategic.runtime.strategic_direction import PUNCTUATED_STAFF, PUNCTUATED_GM
        before = runner.digest(self.state)
        for enabled in (False, True):
            text = state_only_staff_prompt(self.spec, self.state, "meridian",
                initiative=None, dilemma_review=enabled)
            self.assertIn(PUNCTUATED_STAFF, text)
            self.assertFalse(json.loads(text.split("\n", 1)[1])["orders_allowed"])
            self.assertIn(PUNCTUATED_STAFF,
                          referee_exchange.prompt({"test": True}, dilemma_review=enabled))
            self.assertIn(PUNCTUATED_GM,
                          concern_exchange.prompt({"test": True}, dilemma_review=enabled))
        self.assertEqual(runner.digest(self.state), before)
        self.assertIn("Silence is not consent", PUNCTUATED_STAFF)
        self.assertIn("never infer permission", PUNCTUATED_GM)

    def test_punctuated_native_boundary_rehearsal(self):
        # Scripted authority/chronology regression, not an experiential trial.
        from strategic.runtime.observations import observe
        s = self.spec
        state = runner.establish_context(s, self.state, runner.digest(self.state),
            {"details": [{"id": "inc:standing_policy", "kind": "administrative_detail",
              "label": "Standing policy",
              "description": "Player authorizes existing service only for one week; no new commitments.",
              "audience": ["meridian"], "basis": "Synthetic player authorization"}]})
        state = runner.advance(s, state)
        self.assertEqual(state["minute"], s["turn_minutes"])
        runner.verify_checkpoint(s, state)
        # Independent rival communicates a material opportunity before the next advance.
        state = runner.communicate(s, state, "haven", runner.digest(state),
            {"id": "punctuation-offer", "recipients": ["meridian"],
             "claim": "We offer a new shared service agreement, subject to your consent."})
        before = runner.digest(state)
        brief = state_only_staff_prompt(s, state, "meridian", initiative="meridian")
        body = json.loads(brief.split("\n", 1)[1])
        self.assertTrue(body["orders_allowed"])
        self.assertIn("shared service agreement", brief)
        self.assertNotIn("inc:haven", body["observation"]["established_context"])
        self.assertEqual(runner.digest(state), before)
        # Explicit player refusal, not inferred consent or automatic rival abstention.
        state = runner.communicate(s, state, "meridian", runner.digest(state),
            {"id": "punctuation-refusal", "recipients": ["haven"],
             "claim": "We decline the new shared service agreement."})
        self.assertIn("decline", json.dumps(observe(s, state, "haven")["communications"]))
        for _ in range(5):
            state = runner.advance(s, state)
            runner.verify_checkpoint(s, state)
        self.assertEqual(state["minute"], s["end_minute"])
        self.assertEqual(runner.digest(runner.advance(s, state)), runner.digest(state))
        final = state_only_staff_prompt(s, state, "meridian", initiative="meridian")
        self.assertFalse(json.loads(final.split("\n", 1)[1])["orders_allowed"])

    def test_qualitative_stakes_common_and_preserves_native_observation(self):
        from strategic.runtime.strategic_direction import QUALITATIVE_STAKES
        from strategic.runtime.observations import observe
        before = runner.digest(self.state)
        for enabled in (False, True):
            prompt = state_only_staff_prompt(self.spec, self.state, "meridian",
                initiative="meridian", dilemma_review=enabled)
            self.assertIn(QUALITATIVE_STAKES, prompt)
            self.assertIn(QUALITATIVE_STAKES,
                          referee_exchange.prompt({"test": True}, dilemma_review=enabled))
            body = json.loads(prompt.split("\n", 1)[1])
            self.assertEqual(body["observation"], observe(self.spec, self.state, "meridian"))
            self.assertTrue(body["orders_allowed"])
            self.assertNotIn("inc:haven", body["observation"]["established_context"])
        self.assertIn("not numerical game modifiers", QUALITATIVE_STAKES)
        self.assertIn("when necessary for informed consent", QUALITATIVE_STAKES)
        self.assertIn("never substitute qualitative prose for accounting", QUALITATIVE_STAKES)
        self.assertIn("Do not hide unaffordability", QUALITATIVE_STAKES)
        self.assertEqual(runner.digest(self.state), before)

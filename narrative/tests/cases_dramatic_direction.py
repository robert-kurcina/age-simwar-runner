"""Pre-proposal direction is advisory and never public execution authority."""
import copy
import unittest

from age_runtime.mythos import mythos, npc_agency, dramatic_direction
from age_runtime.core import dxd_conditions, dxd_injury


class DramaticDirectionTests(unittest.TestCase):
    def test_review_is_private_read_only_and_bound_to_revision(self):
        for sid in ("boothbay-integrated", "ram-island-revised", "last-dry-road"):
            with self.subTest(sid=sid):
                state = mythos.initial(sid, 42)
                before = copy.deepcopy(state)
                public = mythos.view(state)
                for compact in (False, True):
                    gm = mythos.gm_context(state, compact=compact)
                    review = gm["referee"]["dramatic_direction_review"]
                    self.assertEqual(review["revision"], public["revision"])
                    self.assertEqual(review["stage"], "before_consequential_proposal")
                    self.assertEqual(len(review["questions"]), 7)
                    self.assertNotIn("dramatic_direction_review", gm["player_surface"])
                    self.assertLessEqual(len(review["active_pressures"]), 4)
                    self.assertLessEqual(len(review["actors"]), 8)
                    self.assertTrue(all(t["status"] == "encountered"
                                        for t in review["encountered_threads"]))
                self.assertNotIn("dramatic_direction_review", public)
                self.assertEqual(state, before)
                mythos.verify(state)

    def test_dramatic_obligations_reach_both_private_contexts(self):
        for sid in ("boothbay-integrated", "seal-beneath-city-s24"):
            with self.subTest(sid=sid):
                state = mythos.initial(sid, 42)
                before = copy.deepcopy(state)
                for compact in (False, True):
                    packet = mythos.gm_context(state, compact=compact)
                    review = packet["referee"]["dramatic_direction_review"]
                    procedure = " ".join(review["procedure"])
                    for phrase in ("causal succession", "punctuated dilemmas", "physical jeopardy",
                                   "conditional stakes", "feasible third options",
                                   "consequential dialogue", "earned closure",
                                   "need not require a Test"):
                        self.assertIn(phrase, procedure)
                    self.assertNotIn("dramatic_direction_review", packet["player_surface"])
                self.assertEqual(state, before)
                mythos.verify(state)

    def test_native_thresholds_and_per_method_risk(self):
        state = mythos.initial("boothbay-integrated", 42)
        _, rules = mythos.load("boothbay-integrated")
        # Controlled projection fixture, not a claim of actual exposure.
        pc = state["dxd"]
        dxd_conditions.add(pc["concerns"], stress=pc["concerns"]["capacity"]["resilience"])
        dxd_injury.apply(pc["injury"], (pc["injury"]["capacity"] + 1) // 2)
        state["location"] = "The Hollow Crown"
        state["flags"].extend(["pack_contested_margin", "pack_contested_seen"])
        before = copy.deepcopy(state)
        public = mythos.view(state)
        context = dramatic_direction.risk_context(state, rules, public)
        self.assertEqual(context["pivoton"]["degrees"]["stress"], 1)
        self.assertGreaterEqual(context["pivoton"]["condition_penalty_dice"]["decision"], 1)
        self.assertEqual(context["pivoton"]["injury_penalty_dice"], 1)
        offers = {o["approach"]: o for o in context["available_danger_methods"]
                  if o["action"] == "beat:contested_feeding_margin"}
        self.assertIn("enter", offers)
        self.assertIn("withdraw", offers)
        self.assertEqual(offers["enter"]["failure_consequences"]["resolved_injury_on_dof"], 24)
        self.assertNotIn("resolved_injury_on_dof", offers["withdraw"]["failure_consequences"])
        self.assertEqual(state, before)
        self.assertNotIn("consequential_risk", public)

    def test_terminal_has_no_direction(self):
        state = mythos.initial("boothbay-integrated", 42)
        state = mythos.step(state, "depart")
        self.assertTrue(state["ending"])
        self.assertNotIn("dramatic_direction_review", mythos.gm_context(state)["referee"])
        mythos.verify(state)

    def test_actor_owned_review_without_mystery_improvisation(self):
        state = {"npc_objectives": [{"operation": "create", "id": "goal:help",
                  "npc": "a", "goal": "Help", "intention": "Wait", "priority": "normal",
                  "sources": [], "at": "1927-01-01T08:00:00", "turn": 1}],
                 "dialogue": [
                     {"listener": "b", "speaker": "pc", "id": 1, "proposition": "private",
                      "at": "1927-01-01T08:01:00", "turn": 2},
                     {"listener": "a", "speaker": "pc", "id": 2, "proposition": "received",
                      "at": "1927-01-01T08:02:00", "turn": 3}]}
        result = npc_agency.adaptation_candidates(state, {"npc_objective_continuity": True})
        self.assertEqual(len(result), 1)
        self.assertEqual([c["source"]["id"] for c in result[0]["candidates"]], [2])

    def test_relational_direction_preserves_direction_and_resolved_history(self):
        state = {"relationships": {"a": 2, "b": 4, "c": 5}}
        ref = {
            "relational_context": {
                "a": {"current": {"trust": {"text": "Cautious", "claim_id": 1}},
                      "experiences": [{"claim_id": 1, "significance": "Prior help"}]},
                "c": {"current": {"trust": {"text": "Private", "claim_id": 3}}}},
            "contextual_reminders": {
                "a": {"resolved_commitments": [{"id": "agr:help", "status": "broken"}]},
                "b": {"active_agreements": [{"id": "agr:wait", "issuer": "b"}]}}}
        before = copy.deepcopy((state, ref))
        result = dramatic_direction.relational_direction(ref, state, {"a", "b"})
        self.assertEqual([e["npc"] for e in result], ["b", "a"])
        self.assertEqual(result[1]["resolved_commitments"][0]["status"], "broken")
        self.assertEqual(result[1]["subjective_appraisals"]["trust"]["claim_id"], 1)
        self.assertEqual(result[1]["direction"], {"observer": "a", "subject": "pc"})
        self.assertEqual(result[1]["reciprocal_assessment"], "not-inferred")
        self.assertEqual((state, ref), before)

    def test_actual_shared_dialogue_enters_private_direction(self):
        state = mythos.initial("boothbay-integrated", 42)
        state = mythos.step(state, "talk_eleanor")
        state = mythos.dialogue_step(state, {
            "npc": "eleanor", "speaker": "pc",
            "claim": "I will listen before deciding what to do.",
            "stance": "unstated", "intent": "unstated"})
        for compact in (False, True):
            packet = mythos.gm_context(state, compact=compact)
            review = packet["referee"]["dramatic_direction_review"]
            actor = next(e for e in review["relational_direction"] if e["npc"] == "eleanor")
            self.assertEqual(actor["shared_utterances"][-1]["claim"],
                             "I will listen before deciding what to do.")
            self.assertNotIn("relational_direction", packet["player_surface"])
        mythos.verify(state)

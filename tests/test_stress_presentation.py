"""Native Stress labels and condition-grounded GM guidance, not a new action gate."""
import copy
import unittest

from age_runtime.core import dxd_conditions
from age_runtime.mythos import mythos, projections

SID = "second-whistle-dxd-epistemic"


class StressPresentationTests(unittest.TestCase):
    def test_degree_boundaries_and_no_new_mechanics(self):
        state = mythos.initial(SID, 42)
        base = state["dxd"]["concerns"]
        for points, label in ((0, "Composed"), (8, "Under pressure"), (9, "Irritable"),
                              (18, "Anxious"), (27, "Emotional"), (36, "Unhinged"),
                              (53, "Unhinged"), (54, "Regress"), (86, "Regress"), (94, "Regress")):
            with self.subTest(points=points):
                concerns = copy.deepcopy(base)
                dxd_conditions.add(concerns, stress=points)
                snapshot = copy.deepcopy(concerns)
                self.assertEqual(dxd_conditions.describe(concerns)["stress"], label)
                self.assertEqual(dxd_conditions.penalty_dice(concerns, decision=True),
                                 points // 9 + concerns["weariness"] // 12)
                self.assertEqual(concerns, snapshot)

    def test_actual_exposure_and_recovery_cross_regress(self):
        state = mythos.initial(SID, 42)
        state = mythos.step(state, "move:Mill Yard")
        state = mythos.step(state, "move:Clinic")
        state = mythos.establish_step(state, {"gm_fact": {
            "id": "fact:stress_fixture", "location": "Clinic", "known_by": ["pc"],
            "description": "Reviewed distress fixture.", "basis": "Controlled test only."}})
        state = mythos.narrative_step(state, {"kind": "native_adjudication", "fact": "fact:stress_fixture",
            "basis": "Controlled direct Stress fixture.", "stakes": "Psychological duress",
            "seconds": 1, "resolution": "certain", "exposure": {"concerns": {"stress": 86}}})
        self.assertEqual(state["dxd"]["morale"]["fear"], 0)
        before = copy.deepcopy(state)
        for compact in (False, True):
            packet = mythos.gm_context(state, compact=compact)
            self.assertEqual(packet["player_surface"]["condition"]["stress"], "Regress")
            instruction = packet["rendering_contract"]["instruction"]
            for term in ("involuntary inner experience", "qualified misperceptions", "Suspend ordinary adventuring",
                         "do not dictate consent", "not physical unconsciousness"):
                self.assertIn(term, instruction)
            self.assertNotIn("Suspend ordinary adventuring", str(packet["player_surface"]))
        self.assertEqual(state, before)
        for _ in range(4):
            state = mythos.step(state, "rest_clinic")
        self.assertEqual(state["dxd"]["concerns"]["stress"], 54)
        self.assertEqual(mythos.view(state)["condition"]["stress"], "Regress")
        state = mythos.step(state, "rest_clinic")
        self.assertEqual(state["dxd"]["concerns"]["stress"], 46)
        self.assertEqual(mythos.view(state)["condition"]["stress"], "Unhinged")
        self.assertNotIn("Suspend ordinary adventuring", mythos.gm_context(state)["rendering_contract"]["instruction"])
        for _ in range(3):
            state = mythos.step(state, "rest_clinic")
        self.assertEqual(state["dxd"]["concerns"]["stress"], 22)
        self.assertEqual(mythos.view(state)["condition"]["stress"], "Anxious")
        mythos.verify(state)

    def test_sleep_unconscious_and_terminal_precedence(self):
        state = mythos.initial(SID, 42)
        dxd_conditions.add(state["dxd"]["concerns"], stress=86)
        _, rules = mythos.load(SID)
        for unconscious in (False, True):
            fixture = copy.deepcopy(state)
            if unconscious:
                fixture["dxd"]["hitpoints"]["unconscious"] = True
            else:
                fixture["dxd"]["activity"]["status"] = "asleep"
            instruction = projections.rendering_contract(fixture, rules)["instruction"]
            self.assertIn("do not narrate waking perceptions or decisions", instruction)
            self.assertNotIn("Suspend ordinary adventuring", instruction)
        state["ending"] = {"reason": "depart"}
        terminal = projections.rendering_contract(state, rules)
        self.assertEqual(terminal["purpose"], "terminal_epilogue")
        self.assertIn("actual remaining distress", terminal["instruction"])
        self.assertNotIn("Suspend ordinary adventuring", terminal["instruction"])

    def test_not_genre_specific(self):
        state = mythos.initial("seal-beneath-city", 42)
        dxd_conditions.add(state["dxd"]["concerns"], stress=6 * state["dxd"]["concerns"]["capacity"]["resilience"])
        _, rules = mythos.load("seal-beneath-city")
        self.assertIn("Regress:", projections.rendering_contract(state, rules)["instruction"])

"""G4b: transfer the existing immediate Fear authority only to reviewed Safety."""
import copy
import unittest

from age_runtime.mythos import admission, fear_behavior, mythos
from tests.test_boothbay_immediate_fear import fact, adjudicate


PROFILES = ("last-dry-road-s24-dxd", "last-dry-road-relief-s24-dxd")
SAFETY = {"safety": {"High Road Refuge": {}}, "nervous_all_tests": True}


class PortableFearSafetyTests(unittest.TestCase):
    def test_exact_profile_delta_and_readiness(self):
        for prefix in PROFILES:
            with self.subTest(prefix=prefix):
                story, old = mythos.load(prefix + "-responsive")
                new_story, new = mythos.load(prefix + "-fear")
                self.assertEqual(new_story, story)
                self.assertEqual(new.pop("compulsory_fear"), SAFETY)
                self.assertEqual(new, old)
                old_state = mythos.initial(prefix + "-responsive", 42)
                new_state = mythos.initial(prefix + "-fear", 42)
                self.assertNotEqual(old_state["source"], new_state["source"])
                self.assertEqual(old_state["dxd"], new_state["dxd"])
                _, rules = mythos.load(prefix + "-fear")
                admission.validate_native_baseline(rules)
                self.assertTrue(fear_behavior.safe(new_state, rules, "High Road Refuge"))
                for loc in ("Station Yard", "Intake Platform", "Workers' Row"):
                    self.assertFalse(fear_behavior.safe(new_state, rules, loc))
                mythos.verify(old_state)
                mythos.verify(new_state)

    def test_failed_bravery_and_ordinary_test_then_actual_retreat(self):
        for prefix in PROFILES:
            with self.subTest(prefix=prefix):
                for seed in range(1, 41):
                    state = mythos.initial(prefix + "-fear", seed)
                    if state["location"] != "Station Yard":
                        state = mythos.step(state, "move:Station Yard")
                    state = fact(state, "peril")
                    result = adjudicate(state, "peril", resolution="morale",
                                        morale={"kind": "bravery", "trigger": "harm"})
                    if result["dxd"]["morale"]["fear"] == 1:
                        break
                else:
                    self.fail("no native failed Bravery Test in bounded seed search")
                self.assertFalse(result["last_result"]["success"])
                mythos.verify(result)
                state = fact(result, "next")
                state = adjudicate(state, "next", resolution="test",
                                   test={"attribute": "INT", "tn": 7,
                                         "significance": "important", "decision": False})
                self.assertEqual(state["dxd"]["tests"][-1]["components"]["fear_penalty_dice"], 1)
                stress = state["dxd"]["concerns"]["stress"]
                self.assertGreater(stress, 0)
                state = mythos.step(state, "move:High Road Refuge")
                self.assertEqual(state["location"], "High Road Refuge")
                self.assertEqual(state["dxd"]["morale"]["fear"], 0)
                self.assertEqual(state["dxd"]["concerns"]["stress"], stress)
                mythos.verify(state)

    def test_disordered_after_low_route_closure_fixture(self):
        # Projection/route control only: synthetic severe Fear, not a replayed
        # episode and not evidence that this PC incurred Disordered in play.
        for prefix in PROFILES:
            state = mythos.initial(prefix + "-fear", 42)
            _, rules = mythos.load(prefix + "-fear")
            state["location"] = "Workers' Row"
            state["flags"].append("low_route_closed")
            state["dxd"]["morale"]["fear"] = 2
            before = copy.deepcopy(state)
            self.assertTrue(fear_behavior.constrained(state, rules))
            self.assertEqual({x["destination"] for x in fear_behavior.retreat_routes(state, rules)},
                             {"High Road Refuge"})
            self.assertEqual({a["id"] for a in mythos.options(state, rules)},
                             {"move:High Road Refuge"})
            self.assertEqual(state, before)

    def test_genre_scope_and_no_unreviewed_safety(self):
        for sid in ("ram-island-revised-s24-dxd-responsive",
                    "castine-revised-s24-dxd-responsive",
                    "seal-beneath-city-s24-dxd-cumulative"):
            _, rules = mythos.load(sid)
            self.assertNotIn("compulsory_fear", rules)
            state = mythos.initial(sid, 42)
            for compact in (False, True):
                packet = mythos.gm_context(state, compact=compact)
                instruction = packet["rendering_contract"]["instruction"]
                self.assertEqual("Horror Affordance" in instruction, rules["setting"] == "Fear!")
                self.assertIn("dramatic_direction_review", packet["referee"])
                self.assertNotIn("dramatic_direction_review", packet["player_surface"])
            mythos.verify(state)


if __name__ == "__main__":
    unittest.main()

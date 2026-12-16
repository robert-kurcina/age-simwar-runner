import copy
import unittest

from age_runtime.mythos import aftermath, mythos


class ConsequentialClosureTests(unittest.TestCase):
    def test_native_score_cap_is_not_a_new_mechanic(self):
        pc = {"injury": {"capacity": 12, "injury": 6}}
        before = copy.deepcopy(pc)
        self.assertEqual(aftermath.preservation_score(100, pc), 50)
        self.assertEqual(aftermath.preservation_score(40, pc), 40)
        self.assertEqual(pc, before)
        self.assertEqual(aftermath.preservation_score(100, {}), 100)
        self.assertEqual(aftermath.preservation_score(100, {"injury": {
            "capacity": 12, "injury": 36, "size": 12}}), 0)

    def test_unseen_casualties_not_terminal_knowledge(self):
        state = mythos.initial("boothbay-integrated", 42)
        for action in ("move:Harbor Diner", "wait:240", "wait:60", "wait:60"):
            state = mythos.step(state, action)
        self.assertIn("passenger_child_injured", state["flags"])
        self.assertIn("passenger_child_safe", state["flags"])
        _, rules = mythos.load(state["scenario"])
        before = copy.deepcopy(state)
        closure = aftermath.projection(state, rules)
        self.assertFalse(closure["known_consequences"])
        self.assertEqual(state, before)
        # An actual local report supplies earned closure, not mere world flags.
        state = mythos.step(state, "move:Harbor Docks")
        state = mythos.step(state, "learn_passenger_reunion")
        state = mythos.step(state, "learn_passenger_injury")
        state = mythos.step(state, "depart")
        facts = {f["thread"]: f["summary"] for f in state["ending"]["aftermath"]["known_consequences"]}
        self.assertIn("crew confirmed", facts["passenger_family"])
        self.assertIn("prognosis remains unknown", facts["passenger_injury"])
        self.assertNotIn("dockworkers", facts)
        mythos.verify(state)

    def test_legacy_source_retains_existing_rubric(self):
        state = mythos.step(mythos.initial("boothbay", 42), "depart")
        self.assertNotIn("aftermath", state["ending"])
        self.assertEqual(state["ending"]["scores"]["Self Preserved"], 10.0)
        mythos.verify(state)

    def test_bad_evidence_reference_rejected(self):
        _, rules = mythos.load("boothbay-integrated")
        rules["consequential_closure"]["threads"][0]["cases"][0]["evidence"] = ["flag:landing_worker_dead"]
        with self.assertRaises(ValueError):
            aftermath.validate(rules)

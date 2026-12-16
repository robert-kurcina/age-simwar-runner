"""Source-bound synthetic lethal Beat qualification, not admitted Fear content."""
import copy
import unittest
from unittest.mock import patch

from age_runtime.core import dxd_injury
from age_runtime.mythos import beats, mythos


class NativeMortalityQualification(unittest.TestCase):
    SID = "boothbay-integrated"
    ACTION = "beat:qualification_mortality"

    def fixture(self, *, dying):
        story, rules = mythos.load(self.SID)
        opening = mythos.initial(self.SID, 42)
        injury = opening["dxd"]["injury"]
        # Use native thresholds, not an assumed fixed human capacity.
        amount = injury["capacity"] + injury["size"] * (1 if dying else 2)
        rules = copy.deepcopy(rules)
        rules["danger_beats"][self.ACTION] = {
            "location": opening["location"], "seconds": 60,
            "objective": "Resolve qualification danger",
            "stakes": "Degree of Failure can cause incapacitating Injury.",
            "terrain": "Qualification fixture only", "objects": [],
            "approaches": {"intervene": {
                "description": "Attempt the objective",
                "test": {"attribute": "REF", "tn": 10,
                         "significance": "minor", "decision": True,
                         "narrative": True},
                "allow_incapacity": True,
                "resolved_injury_on_dof": amount}},
            "success_observation": "The qualification objective is achieved.",
            "failure_observation": "The qualification objective fails."}
        return story, rules

    def resolve(self, rules, seed):
        state = mythos.initial(self.SID, seed)
        before = copy.deepcopy(state)
        request = {"action": self.ACTION, "approach": "intervene",
                   "intent": "Attempt the qualification objective"}
        self.assertTrue(any(x["action"] == self.ACTION
                            for x in beats.available(state, rules)))
        result = mythos.step(state, self.ACTION, request)
        primary = result["dxd"]["tests"][-1]["result"]
        if not primary["passed"] and not primary["dof"]:
            self.assertEqual(result["dxd"]["injury"], state["dxd"]["injury"])
        self.assertEqual(result["last_result"]["success"], primary["passed"])
        self.assertEqual(state, before)
        mythos.verify(result)
        return result

    def test_authored_contested_margin_dying_and_withdrawal(self):
        # Production consequence, isolated opening location/prerequisites.
        # No fabricated dice outcomes; actual registered journey is F4f.
        story, rules = mythos.load(self.SID)
        key = "beat:contested_feeding_margin"
        cfg = rules["danger_beats"][key]
        cfg["location"] = mythos.initial(self.SID, 42)["location"]
        cfg["requires_flags"] = []
        with patch.object(mythos, "load", side_effect=lambda sid:
                          (copy.deepcopy(story), copy.deepcopy(rules))):
            opening = mythos.initial(self.SID, 42)
            withdrawal = mythos.step(opening, key, {"action": key,
                "approach": "withdraw", "intent": "Leave the feeding area"})
            self.assertEqual(withdrawal["dxd"]["injury"]["injury"], 0)
            mythos.verify(withdrawal)
            dying = None
            for seed in range(1, 101):
                state = mythos.initial(self.SID, seed)
                result = mythos.step(state, key, {"action": key,
                    "approach": "enter", "intent": "Examine the remains",
                    "dice": {"favor": 0}})
                if dxd_injury.projection(result["dxd"]["injury"])["status"] == "dying":
                    dying = result
                    break
            self.assertIsNotNone(dying, "exercise authored severe danger")
            self.assertFalse(dying.get("pending_morale"))
            self.assertFalse(any(e["event"] == key + ":morale"
                                 for e in dying["dxd"]["morale"]["events"]))
            self.assertEqual([a["id"] for a in mythos.options(dying, rules)],
                             ["await_assistance"])
            mythos.verify(dying)
            for _ in range(dying["dxd"]["injury"]["size"] + 2):
                if dying["ending"]:
                    break
                dying = mythos.step(dying, "await_assistance")
            self.assert_terminal(dying, rules)

    def test_success_and_immediate_death_are_native_and_replayable(self):
        story, rules = self.fixture(dying=False)
        success = dead = None
        with patch.object(mythos, "load", side_effect=lambda sid:
                          (copy.deepcopy(story), copy.deepcopy(rules))):
            for seed in range(1, 101):
                result = self.resolve(rules, seed)
                status = dxd_injury.projection(result["dxd"]["injury"])["status"]
                if result["last_result"]["success"]:
                    self.assertEqual(status, "uninjured")
                    self.assertIsNone(result["ending"])
                    success = result
                elif status == "dead":
                    dead = result
                if success is not None and dead is not None:
                    break
            self.assertIsNotNone(success, "exercise native success")
            self.assertIsNotNone(dead, "exercise native lethal Degree of Failure")
            self.assert_terminal(dead, rules)

    def assert_terminal(self, state, rules):
        self.assertEqual(state["ending"]["reason"], "character_death")
        self.assertFalse(mythos.options(state, rules))
        self.assertFalse(beats.available(state, rules))
        self.assertFalse(mythos.view(state)["choices"])
        for compact in (False, True):
            self.assertEqual(mythos.gm_context(state, compact=compact)
                             ["rendering_contract"]["purpose"], "terminal_epilogue")
        before = copy.deepcopy(state)
        for execute in (
                lambda: mythos.step(state, "await_assistance"),
                lambda: mythos.step(state, "depart"),
                lambda: mythos.dialogue_step(state, {}),
                lambda: mythos.establish_step(state, {}),
                lambda: mythos.narrative_step(state, {"kind": "open",
                    "id": "after_death", "label": "After death"})):
            with self.assertRaises(ValueError):
                execute()
            self.assertEqual(state, before)
        mythos.verify(state)

    def test_dying_is_not_death_and_elapsed_deterioration_terminates(self):
        story, rules = self.fixture(dying=True)
        with patch.object(mythos, "load", side_effect=lambda sid:
                          (copy.deepcopy(story), copy.deepcopy(rules))):
            dying = None
            for seed in range(1, 101):
                result = self.resolve(rules, seed)
                if dxd_injury.projection(result["dxd"]["injury"])["status"] == "dying":
                    dying = result
                    break
            self.assertIsNotNone(dying, "exercise native Dying threshold")
            self.assertIsNone(dying["ending"])
            self.assertEqual([a["id"] for a in mythos.options(dying, rules)],
                             ["await_assistance"])
            with self.assertRaises(ValueError):
                mythos.step(dying, "depart")
            # No injected rescue or direct edits to the checkpoint.
            for _ in range(dying["dxd"]["injury"]["size"] + 2):
                if dying["ending"]:
                    break
                dying = mythos.step(dying, "await_assistance")
            self.assert_terminal(dying, rules)

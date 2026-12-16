"""Native Injury Fear uses the existing secondary Morale and replay path."""
import copy
import unittest
from unittest.mock import patch
from age_runtime.mythos import mythos
from age_runtime.core import dxd_injury


class InjuryFearTests(unittest.TestCase):
    def test_injury_morale_is_once_only_and_replayable(self):
        sid = "boothbay-integrated"
        story, rules = mythos.load(sid)
        opening = mythos.initial(sid, 42)
        # Use production approach, relocated only for a bounded source fixture.
        key = "beat:pack_warning"
        cfg = rules["danger_beats"][key]
        cfg["location"] = opening["location"]
        cfg["requires_flags"] = []
        results = set()
        with patch.object(mythos, "load", side_effect=lambda sid:
                          (copy.deepcopy(story), copy.deepcopy(rules))):
            for seed in range(1, 101):
                state = mythos.initial(sid, seed)
                trial = mythos.step(state, key, {"action": key, "approach": "drive_off",
                    "intent": "Drive the animal away", "dice": {"favor": 0}})
                primary = next(t["result"] for t in trial["dxd"]["tests"] if t["action"] == key)
                injured = not primary["passed"] and bool(primary["dof"])
                if trial.get("pending_morale"):
                    self.assertTrue(injured)
                    self.assertEqual(trial["dxd"]["injury"]["injury"], 6)
                    trial = mythos.narrative_step(trial, {"kind": "resolve_morale",
                        "dice": {"favor": 0, "drama": 0}})
                records = [e for e in trial["dxd"]["morale"]["events"]
                           if e["event"] == key + ":morale"]
                self.assertEqual(len(records), int(injured))
                self.assertEqual(trial["dxd"]["injury"]["injury"], 6 if injured else 0)
                if injured:
                    self.assertEqual(records[0]["kind"], "fear")
                    self.assertEqual(records[0]["trigger"], "injury")
                self.assertEqual(trial["last_result"]["success"], primary["passed"])
                mythos.verify(trial)
                results.add("injury" if injured else "success" if primary["passed"] else "ordinary_failure")
                if len(results) == 3:
                    break
        self.assertEqual(results, {"injury", "success", "ordinary_failure"})

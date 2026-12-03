import copy
import json
import unittest
from age_runtime.mythos import crucible, mythos

SID = "boothbay-integrated-s36-dxd-crucible-xp"


class CrucibleSocialDriveTests(unittest.TestCase):
    def test_original_contest_actor_feedback(self):
        state = mythos.initial(SID, 42)
        state = mythos.establish_step(state, {"npc_travel": {"npc": "gilman", "destination": "Harbor Docks", "basis": "Visit Vane."}})
        state = mythos.step(state, "wait:10")
        state = mythos.establish_step(state, {"npc_exchange": {"speaker": "vane", "listener": "gilman", "claim": "Help the crew; arrange assistance now.", "stance": "unstated", "intent": "sincere"}})
        req = {"npc_social_test": {"id": "social:urgent_appeal", "claim": state["dialogue"][-1]["id"], "basis": "GM reviews Vane's immediate appeal to Gilman.", "contest": {"active": {"attribute": "PRE", "skill": "Leadership"}, "opposition": {"attribute": "POW"}}}}
        before = copy.deepcopy(state)
        for bad in ({"attribute": "STR"}, {"attribute": "PRE", "skill": "Invented Skill"}, {"attribute": "PRE", "fixed_dm": 9}):
            wrong = copy.deepcopy(req)
            wrong["npc_social_test"]["contest"]["active"] = bad
            with self.assertRaises(ValueError):
                mythos.establish_step(state, wrong)
        result = mythos.establish_step(state, req)
        self.assertEqual(state, before)
        self.assertEqual(result["flags"], state["flags"])
        self.assertEqual(result["time"], state["time"])
        self.assertEqual(result["dxd"], state["dxd"])
        self.assertEqual(result["npc_social_tests"][-1]["source"], {"kind": "claim", "id": 1})
        packets = crucible.packets(result, ["vane", "gilman", "croft"])
        for actor in ("vane", "gilman"):
            outcome = packets[actor]["social_outcomes"][0]
            self.assertIn("recipient retains its decision", outcome["assessment"])
            self.assertNotIn("inputs", outcome)
        self.assertEqual(packets["croft"]["social_outcomes"], [])
        self.assertNotIn("social:urgent_appeal", json.dumps(mythos.view(result)))
        due = crucible.reassessment(result, state)
        self.assertEqual({row["actor"] for row in due["actors"]}, {"vane", "gilman"})
        with self.assertRaises(ValueError):
            mythos.establish_step(result, req)
        stale = mythos.step(state, "wait:10")
        with self.assertRaises(ValueError):
            mythos.establish_step(stale, req)
        mythos.verify(result)

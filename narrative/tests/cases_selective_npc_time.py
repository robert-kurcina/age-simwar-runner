"""Selective temporal pilot: ordinary life is not continuous exertion."""
import copy
import json
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

from age_runtime.core import dxd_conditions
from age_runtime.mythos import crucible, mythos, npc_time

SID = "the-unflooded-dxd-trial"


def fixture():
    story, rules = mythos.load(SID)
    rules = copy.deepcopy(rules)
    rules["npc_temporal"]["selective"] = True
    rules["npc_lifecycle"] = True
    return story, rules


def advance(state, rules, seconds, engaged=None):
    state["time"] = (datetime.fromisoformat(state["time"]) + timedelta(seconds=seconds)).isoformat()
    npc_time.advance(state, rules, seconds, engaged=engaged)


class SelectiveNPCTimeTests(unittest.TestCase):
    def setUp(self):
        self.story, self.rules = fixture()
        self.s = mythos._initial(SID, 42, self.story, self.rules)

    def test_dormant_conditions_and_accounting_are_unchanged(self):
        npc = self.s["npcs"]["june"]
        dxd_conditions.add(npc["concerns"], stress=12, weariness=3)
        before = copy.deepcopy(self.s["npcs"])
        advance(self.s, self.rules, 3 * 86400)
        self.assertEqual(self.s["npcs"], before)
        self.assertEqual(npc_time.projection(self.s, ["june"])["june"]["wakefulness"], "unaccounted_interval")
        advance(self.s, self.rules, 60, "june")
        self.assertEqual(npc["activity"]["awake_seconds"], 60)
        self.assertEqual(npc["concerns"], before["june"]["concerns"])
        self.assertEqual(npc_time.projection(self.s, ["june"])["june"]["wakefulness"], "lower_bound")
        self.assertEqual(npc["activity"]["sleep_episode"], 0)

    def test_plan_expiry_subdivision_and_explicit_sleep(self):
        s = self.s
        june = s["npcs"]["june"]
        dxd_conditions.add(june["concerns"], stress=12, weariness=3)
        npc_time.record(s, self.rules, {"npc": "june", "mode": "rest", "safe": True,
            "minutes": 10, "basis": "Quiet secure sitting room."}, mythos.npc_available, lambda x, _: x)
        split = copy.deepcopy(s)
        advance(s, self.rules, 1200)
        advance(split, self.rules, 600)
        advance(split, self.rules, 600)
        self.assertEqual(s, split)
        self.assertIsNone(june["activity_plan"])
        self.assertEqual(june["activity"]["awake_seconds"], 39600 + 600)
        self.assertLess(june["concerns"]["stress"], 12)
        npc_time.lifecycle(s, self.rules, {"operation": "sleep", "npc": "june", "basis": "She goes to bed."}, mythos.npc_available, lambda x, _: x)
        required = june["activity"]["required_sleep_seconds"]
        advance(s, self.rules, required + 3600)
        self.assertEqual(june["activity"]["status"], "awake")
        self.assertEqual(june["activity"]["awake_seconds"], 0)
        self.assertFalse(june["wakefulness_lower_bound"])
        self.assertEqual(june["activity"]["sleep_episode"], 1)
        self.assertEqual(npc_time.projection(s, ["june"])["june"]["wakefulness"], "unaccounted_interval")

    def test_pending_sleep_and_independent_work_do_not_disappear(self):
        june = self.s["npcs"]["june"]
        june["activity"]["pending_sleep_seconds"] = 60
        self.s["timed_detail_events"] = [{"npc": "gideon", "status": "scheduled", "authority": "npc_native_test", "work_seconds": 0, "location": self.s["npcs"]["gideon"]["location"]}]
        self.s["npc_travel"] = [{"npc": "iris", "status": "traveling", "walk_seconds": 0}]
        advance(self.s, self.rules, 600)
        self.assertEqual(june["activity"]["status"], "asleep")
        self.assertEqual(june["activity"]["sleep_seconds"], 540)
        self.assertEqual(self.s["timed_detail_events"][0]["work_seconds"], 600)
        self.assertEqual(self.s["npc_travel"][0]["walk_seconds"], 600)
        self.assertEqual(self.s["npcs"]["elias"]["activity"]["awake_seconds"], 39600)

    def test_sparse_detailed_advances_and_projection(self):
        s = self.s
        for i in range(500):
            s["npcs"][f"dormant{i}"] = copy.deepcopy(s["npcs"]["arthur"])
        with patch.object(dxd_conditions, "advance_activity", wraps=dxd_conditions.advance_activity) as work:
            advance(s, self.rules, 600, "june")
            self.assertEqual(work.call_count, 1)
            advance(s, self.rules, 86400)
            self.assertEqual(work.call_count, 1)
        self.assertEqual(s["npcs"]["dormant499"]["activity"]["awake_seconds"], 39600)
        self.assertEqual(npc_time.selective_participants(s), set())
        self.assertEqual(len(npc_time.projection(s, {"june"})), 1)

    def test_integration_replay_and_private_projection(self):
        with patch.object(mythos, "load", side_effect=lambda _: (copy.deepcopy(self.story), copy.deepcopy(self.rules))):
            s = mythos.initial(SID, 42)
            before = copy.deepcopy(s["npcs"]["arthur"])
            s = mythos.establish_step(s, {"npc_activity": {"npc": "june", "mode": "rest", "safe": True, "minutes": 10, "basis": "She sits quietly at home."}})
            s = mythos.step(s, "wait:10")
            self.assertEqual(s["npcs"]["arthur"], before)
            ref = mythos.gm_context(s, compact=True)["referee"]
            self.assertNotIn("arthur", ref["npc_temporal"])
            packets = crucible.packets(s, ["june", "arthur"])
            self.assertEqual(packets["arthur"]["self"]["activity_accounting"]["wakefulness"], "unaccounted_interval")
            self.assertNotIn("arthur", json.dumps(packets["june"]["self"]["activity_accounting"]))
            self.assertNotIn("accounted_until", json.dumps(mythos.view(s)))
            mythos.verify(s)

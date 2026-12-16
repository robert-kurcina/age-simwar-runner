"""Bounded current resolution of a confirmed unaccounted interval."""
import copy
import json
import unittest
from datetime import datetime, timedelta

from age_runtime.core import dxd_conditions
from age_runtime.mythos import crucible, mythos, npc_time

SID = "the-unflooded-dxd-selective"
LEGACY = "the-unflooded-dxd-trial"


def request(mode, minutes, *, npc="june", safe=True):
    return {"npc_lifecycle": {"operation": "reconcile", "npc": npc, "mode": mode,
            "minutes": minutes, "safe": safe, "basis": "GM establishes the actual uninterrupted interval; no other material event affected the actor."}}


def native_reconcile(s, rules, mode, minutes, **kwargs):
    npc_time.lifecycle(s, rules, request(mode, minutes, **kwargs)["npc_lifecycle"],
                       mythos.npc_available, lambda value, _: value)


def elapse(s, minutes):
    s["time"] = (datetime.fromisoformat(s["time"]) + timedelta(minutes=minutes)).isoformat()


class SelectiveReconciliationTests(unittest.TestCase):
    def setUp(self):
        self.story, self.rules = mythos.load(SID)
        self.s = mythos.initial(SID, 42)

    def test_separate_profile_and_initialization(self):
        legacy_story, legacy_rules = mythos.load(LEGACY)
        self.assertEqual(self.story, legacy_story)
        self.assertNotIn("selective", legacy_rules["npc_temporal"])
        self.assertTrue(self.rules["npc_temporal"]["selective"])
        self.assertTrue(self.rules["npc_temporal"]["reconcile"])
        self.assertTrue(self.rules["npc_lifecycle"])
        self.assertNotEqual(mythos.initial(LEGACY, 42)["source"], self.s["source"])
        mythos.verify(self.s)

    def test_confirmed_rest_and_unknown_prefix_not_recovered(self):
        s = self.s
        n = s["npcs"]["june"]
        dxd_conditions.add(n["concerns"], stress=12, weariness=3)
        # Fixture of established prior conditions, sealed at actual anchor.
        npc_time.seal_accounting(s, "june")
        initial = copy.deepcopy(n["concerns"])
        elapse(s, 240)
        old_time, old_turn = s["time"], s["turn"]
        native_reconcile(s, self.rules, "rest", 10)
        n = s["npcs"]["june"]
        expected = copy.deepcopy(initial)
        dxd_conditions.recover_rest_overlap(expected, 0, 600, safe=True)
        self.assertEqual(n["concerns"], expected)
        self.assertEqual(n["activity"]["awake_seconds"], 600)
        self.assertTrue(n["wakefulness_lower_bound"])
        self.assertEqual(n["activity_accounted_until"], old_time)
        self.assertEqual((s["time"], s["turn"]), (old_time, old_turn))
        self.assertEqual(s["npc_activity_history"][-1]["authority"], "current_resolution_of_established_interval")
        self.assertEqual(s["npc_activity_history"][-1]["concern_before"]["stress"], initial["stress"])
        before = copy.deepcopy(s)
        with self.assertRaises(ValueError):
            native_reconcile(s, self.rules, "rest", 10)
        self.assertEqual(s, before)

    def test_full_sleep_uses_native_recovery_not_a_prior_test(self):
        s = self.s
        n = s["npcs"]["june"]
        dxd_conditions.add(n["concerns"], stress=12, weariness=3)
        npc_time.seal_accounting(s, "june")
        duration = dxd_conditions.required_sleep(n["concerns"], n["dxd_attributes"]) // 60
        elapse(s, duration)
        before = copy.deepcopy(n)
        expected = copy.deepcopy(n)
        c, concerns, attrs = expected["activity"], expected["concerns"], expected["dxd_attributes"]
        dxd_conditions.begin_sleep(concerns, c, attrs)
        dxd_conditions.advance_activity(concerns, c, duration * 60, "sleep", seed="42:npc:june", attributes=attrs)
        dxd_conditions.wake(concerns, c, attrs, seed="42:npc:june")
        native_reconcile(s, self.rules, "sleep", duration)
        n = s["npcs"]["june"]
        self.assertEqual(n["activity"], c)
        self.assertEqual(n["concerns"], concerns)
        self.assertEqual(n["injury"], before["injury"])
        self.assertFalse(n["wakefulness_lower_bound"])
        self.assertEqual(n["activity"]["checks"], before["activity"]["checks"])
        self.assertEqual(n["activity"]["sleep_episode"], 1)

    def test_reject_changed_condition_receipt_commitment_and_historical_test(self):
        for case in ("condition", "test_receipt", "plan", "pending_sleep", "overlap", "short_sleep", "historical_test"):
            with self.subTest(case=case):
                s = copy.deepcopy(self.s)
                elapse(s, 1440)
                n = s["npcs"]["june"]
                mode, minutes, safe = "rest", 10, True
                if case == "condition":
                    dxd_conditions.add(n["concerns"], stress=10)
                elif case == "test_receipt":
                    s.setdefault("npc_social_tests", []).append({"npc": "gideon", "target": "june", "id": "social:fixture"})
                elif case == "plan":
                    n["activity_plan"] = {"until": s["time"]}
                elif case == "pending_sleep":
                    n["activity"]["pending_sleep_seconds"] = 60
                elif case == "overlap":
                    n["activity_accounted_until"] = s["time"]
                elif case == "short_sleep":
                    mode = "sleep"
                else:
                    # Establish severe deprivation so continuous activity would
                    # require past native Sleep Checks. No outcome may be chosen.
                    dxd_conditions.add(n["concerns"], weariness=30)
                    npc_time.seal_accounting(s, "june")
                    mode, minutes, safe = "active", 1440, False
                before = copy.deepcopy(s)
                with self.assertRaises(ValueError):
                    native_reconcile(s, self.rules, mode, minutes, safe=safe)
                self.assertEqual(s, before)

    def test_current_resolution_replays_and_is_private(self):
        s = mythos.step(self.s, "wait:60")
        before = copy.deepcopy(s["npcs"]["arthur"])
        s = mythos.establish_step(s, request("active", 60, safe=False))
        self.assertEqual(s["npcs"]["june"]["activity"]["awake_seconds"], 43200)
        self.assertEqual(s["npcs"]["arthur"], before)
        mythos.verify(s)
        packets = crucible.packets(s, ["june", "arthur"])
        self.assertEqual(packets["june"]["self"]["activity_accounting"]["wakefulness"], "accounted")
        self.assertEqual(packets["arthur"]["self"]["activity_accounting"]["wakefulness"], "unaccounted_interval")
        self.assertNotIn("activity_reconciliation_guard", json.dumps(packets))
        self.assertNotIn("current_resolution_of_established_interval", json.dumps(mythos.view(s)))
        with self.assertRaises(ValueError):
            mythos.establish_step(s, request("active", 60, safe=False))

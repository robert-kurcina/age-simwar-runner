"""Qualify actual local NPC pools and interruption, not a tactical scheduler."""
import copy
import unittest

from age_runtime.core import dxd
from age_runtime.mythos import mythos, npc_morale, npc_agency

SID = "boothbay-integrated-s36-dxd-npc-morale"
OLD = "boothbay-integrated-s36-dxd-confirmed-damage"
NPC = "vane"


def fact(state, identity="fact:npc-harm", audience=None):
    return mythos.establish_step(state, {"gm_fact": {
        "id": identity, "location": state["location"],
        "description": "The captain faces an immediate dangerous exchange at the docks.",
        "basis": "Controlled local Morale trigger and actual native actor.",
        "known_by": [NPC] if audience is None else audience}})


def request(identity="fact:npc-harm", kind="bravery", trigger="harm", context="combat"):
    return {"npc_morale": {"npc": NPC, "fact": identity, "kind": kind,
        "trigger": trigger, "context": context,
        "intended_action": "Continue working despite the immediate danger.",
        "basis": "Actor perceives the danger; no available friend or leader support."}}


WORK = {"npc_activity": {"npc": NPC, "mode": "active", "safe": False,
                         "minutes": 10, "basis": "Actual ongoing local work."}}


class NPCMoraleTests(unittest.TestCase):
    def test_local_bravery_interruption_and_replay(self):
        for seed in range(1, 65):
            state = mythos.establish_step(mythos.initial(SID, seed), WORK)
            state = fact(state)
            before = copy.deepcopy(state)
            result = mythos.establish_step(state, request())
            npc = result["npcs"][NPC]
            old = state["npcs"][NPC]
            receipt = npc["morale"]["events"][-1]
            self.assertEqual(state, before)
            self.assertEqual(result["time"], state["time"])
            self.assertEqual(result["turn"], state["turn"])
            self.assertEqual(result["dxd"], state["dxd"])
            self.assertEqual(npc["favor"], old["favor"])
            self.assertEqual(receipt["inputs"]["dm"],
                dxd.attribute_dm(old["dxd_attributes"]["POW"]) - 3)
            self.assertEqual(receipt["result"],
                dxd.test(f"{seed}:npc-morale:vane:bravery:fact:npc-harm", **receipt["inputs"]))
            self.assertEqual(npc["concerns"]["stress"] - old["concerns"]["stress"],
                max(0, -receipt["result"]["margin"]) if not receipt["passed"] else 0)
            mythos.verify(result)
            if receipt["passed"]:
                self.assertEqual(npc["activity_plan"], old["activity_plan"])
                continue
            self.assertEqual(npc["morale"]["fear"], 1)
            self.assertEqual(receipt["lost_actions"], 1)
            self.assertTrue(receipt["initiative_handoff_due"])
            self.assertTrue(receipt["interrupted_activity"])
            self.assertIsNone(npc["activity_plan"])
            self.assertTrue(npc_morale.interrupted_now(result, mythos.load(SID)[1], NPC))
            with self.assertRaisesRegex(ValueError, "lost Action"):
                mythos.establish_step(result, WORK)
            with self.assertRaises(ValueError):
                mythos.establish_step(result, request())
            another = fact(result, "fact:other-harm")
            with self.assertRaisesRegex(ValueError, "within ten seconds"):
                mythos.establish_step(another, request("fact:other-harm"))
            for compact in (False, True):
                packet = mythos.gm_context(result, compact=compact)
                self.assertIn(NPC, packet["referee"]["npc_morale_review"])
                self.assertNotIn("npc_morale_review", packet["player_surface"])
            _, rules = mythos.load(SID)
            _, audit = npc_agency.modifiers(result, rules, NPC,
                                            {"attribute": "POW"}, "minor")
            self.assertGreaterEqual(audit["condition_penalty_dice"], 1)
            break
        else:
            self.fail("expected at least one seeded Bravery failure")

    def test_shock_reports_compulsory_duration(self):
        for context in ("combat", "safety"):
            for seed in range(1, 65):
                state = fact(mythos.initial(SID, seed), "fact:shock")
                result = mythos.establish_step(state, request("fact:shock", "shock", "surprise", context))
                receipt = result["npcs"][NPC]["morale"]["events"][-1]
                if receipt["passed"]:
                    continue
                expected = 1 + receipt["result"]["dof"]
                self.assertEqual(receipt["lost_actions"], expected if context == "combat" else 0)
                self.assertEqual(receipt["idle_combat_turns"], expected if context == "safety" else 0)
                self.assertFalse(receipt["initiative_handoff_due"])
                if context == "safety":
                    self.assertEqual(npc_morale.idle_seconds_remaining(result, mythos.load(SID)[1], NPC), expected * 10)
                    with self.assertRaisesRegex(ValueError, "Shock idle interval"):
                        mythos.establish_step(result, WORK)
                mythos.verify(result)
                break
            else:
                self.fail("expected at least one seeded Shock failure")

    def test_invalid_scope_and_legacy(self):
        state = mythos.initial(SID, 42)
        with self.assertRaises(ValueError):
            mythos.establish_step(state, request())
        hidden = fact(state, audience=["pc"])
        with self.assertRaises(ValueError):
            mythos.establish_step(hidden, request())
        state = fact(state)
        for changes in ({"npc": "hale"}, {"kind": "invalid"}, {"context": "unknown"},
                        {"trigger": "injury"}, {"dm": 9}):
            req = request()
            req["npc_morale"].update(changes)
            before = copy.deepcopy(state)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                mythos.establish_step(state, req)
            self.assertEqual(state, before)
        old = fact(mythos.initial(OLD, 42))
        with self.assertRaises(ValueError):
            mythos.establish_step(old, request())
        mythos.verify(old)

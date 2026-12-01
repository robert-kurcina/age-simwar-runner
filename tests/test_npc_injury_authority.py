"""Opt-in NPC casualty fixture; no production scenario effects."""
import copy
import unittest
from unittest.mock import patch
from age_runtime.core import dxd_injury
from age_runtime.mythos import mythos, npc_injury


class NPCInjuryTests(unittest.TestCase):
    def test_native_beat_casualty_and_replay(self):
        sid = "boothbay-integrated"
        story, rules = mythos.load(sid)
        rules = copy.deepcopy(rules)
        opening = mythos.initial(sid, 42)
        nid = "vane"
        self.assertEqual(opening["npcs"][nid]["location"], opening["location"])
        rules["native_npc_injury"] = [nid]
        key = "beat:npc_casualty_fixture"
        npc = opening["npcs"][nid]
        # Bodypoints are intentionally absent for legacy NPC profiles.
        self.assertIsNone(npc["body"]["physical"]["bodypoints"])
        rules["dxd"]["body_profiles"][nid]["bodypoint_adjustment"] = 0
        amount = 3 * npc["dxd_attributes"]["SIZ"]
        rules["danger_beats"][key] = {
            "location": opening["location"], "seconds": 60,
            "objective": "Qualification rescue", "stakes": "Severe failure can be fatal to Vane.",
            "terrain": "Qualification fixture", "objects": [],
            "approaches": {"intervene": {"description": "Attempt rescue",
                "test": {"attribute": "REF", "tn": 10, "significance": "minor",
                         "decision": True, "narrative": True},
                "npc_injury_on_dof": {"npc": nid, "injury": amount}}},
            "success_observation": "The rescue succeeds.",
            "failure_observation": "The rescue fails."}
        with patch.object(mythos, "load", side_effect=lambda sid:
                          (copy.deepcopy(story), copy.deepcopy(rules))):
            dead = None
            for seed in range(1, 101):
                state = mythos.initial(sid, seed)
                result = mythos.step(state, key, {"action": key,
                    "approach": "intervene", "intent": "Attempt rescue"})
                mythos.verify(result)
                if dxd_injury.projection(result["npcs"][nid]["injury"])["status"] == "dead":
                    dead = result
                    break
                self.assertEqual(state["npcs"][nid]["injury"], result["npcs"][nid]["injury"])
            self.assertIsNotNone(dead)
            self.assertIsNone(dead["ending"])
            self.assertFalse(mythos.npc_available(dead, rules,
                {"npc": nid, "location": dead["location"]}))
            self.assertFalse(any(a.get("npc") == nid for a in mythos.options(dead, rules)))
            for compact in (False, True):
                packet = mythos.gm_context(dead, compact=compact)
                self.assertEqual(packet["referee"]["npc_injury"][nid]["status"], "dead")
                self.assertNotIn("npc_injury", packet["player_surface"])
            before = copy.deepcopy(dead)
            npc_injury.advance(dead, 3600)
            self.assertEqual(dead, before)
            mythos.verify(dead)

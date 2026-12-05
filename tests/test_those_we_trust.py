"""Those We Trust: prospective native initialization, actor scope and replay."""
import json
import unittest
from age_runtime.mythos import admission, crucible, mythos

SID = "those-we-trust-dxd-trial"


class ThoseWeTrustTests(unittest.TestCase):
    def test_native_opening_and_replay(self):
        story, rules = mythos.load(SID)
        admission.validate_native_baseline(rules)
        state = mythos.initial(SID, 42)
        self.assertEqual(state["location"], "Hale Home")
        self.assertEqual(state["relationships"], {"clara": 4, "owen": 3, "ada": 0, "silas": 0})
        self.assertEqual(set(state["npcs"]), {"clara", "owen", "ada", "silas"})
        self.assertEqual(rules["pacing"]["target_spotlights"], 24)
        self.assertTrue(rules["epistemic_shock"])
        self.assertGreater(state["dxd"]["injury"]["capacity"], 0)
        self.assertGreater(state["dxd"]["hitpoints"]["capacity"], 0)
        for npc in state["npcs"].values():
            self.assertGreater(npc["injury"]["capacity"], 0)
        self.assertIn("Eleanor has stopped laughing.", rules["opening"])
        self.assertEqual(rules["dxd"]["body_profiles"]["owen"]["attribute_rolls"]["KNO"] + 1,
                         rules["dxd"]["npc_attributes"]["owen"]["KNO"])
        self.assertEqual(rules["dxd"]["attributes"], rules["dxd"]["body_profiles"]["pc"]["attribute_rolls"])
        mythos.verify(state)

    def test_actor_opening_scope(self):
        state = mythos.initial(SID, 42)
        packets = crucible.packets(state, ["clara", "owen", "ada", "silas"])
        for actor, packet in packets.items():
            other = set(packets) - {actor}
            serialized = json.dumps(packet)
            self.assertEqual(len(packet["self"]["opening_drives"]["desires"]), 2)
            self.assertIn(actor + "-secret", serialized)
            for ident in other:
                self.assertNotIn(ident + "-secret", serialized)
            self.assertNotIn("omitted accident report", serialized)
            self.assertEqual(packet["experience_focus"], "unrestrained_v1")

    def test_opening_observation_and_real_elapsed_route(self):
        state = mythos.initial(SID, 42)
        state = mythos.step(state, "look_at_ruth")
        self.assertIn("ruth_observed", state["flags"])
        self.assertEqual(state["time"], "1931-02-09T18:01:00")
        state = mythos.step(state, "move:Residential Street")
        self.assertEqual(state["location"], "Residential Street")
        mythos.verify(state)

import copy
import json
import random
import unittest
from unittest.mock import Mock, patch

from age_runtime.mythos import crucible, mythos, vocal_delivery


SID = "boothbay-integrated-s36-extended"


class VocalDeliveryTests(unittest.TestCase):
    def test_count_boundaries_and_distinct_compatible_generation(self):
        for roll, count in ((0, 1), (29, 1), (30, 2), (79, 2), (80, 3), (99, 3)):
            rng = Mock()
            rng.randrange.return_value = roll
            rng.choice.side_effect = lambda pool: pool[0]
            result = vocal_delivery.generate(rng)
            self.assertEqual(len(result), count)
            self.assertEqual(result[0], "Vocal")
            self.assertEqual(vocal_delivery.validate(result), result)
        rng = random.Random(42)
        for _ in range(300):
            result = vocal_delivery.generate(rng)
            self.assertEqual(len(result), len(set(result)))
            for a, b in vocal_delivery._OPPOSED:
                self.assertFalse(set(result) & a and set(result) & b)

    def test_validation_and_detached_default(self):
        for value in (None, "Vocal", [], ["Vocal", "Vocal"], ["unknown"],
                      [True], ["Vocal", "Loud", "Chatty", "Rude"]):
            with self.subTest(value=value), self.assertRaises(ValueError):
                vocal_delivery.validate(value)
        value = ["Vocal", "Ruminating", "Outspoken"]
        validated = vocal_delivery.validate(value)
        validated.pop()
        self.assertEqual(len(value), 3)
        default = vocal_delivery.for_npc({}, "unprofiled")
        default.clear()
        self.assertEqual(vocal_delivery.for_npc({}, "unprofiled"), ["Vocal"])

    def test_legacy_projections_and_actor_scope(self):
        state = mythos.initial(SID, 42)
        before = copy.deepcopy(state)
        story, _ = mythos.load(SID)
        source_before = copy.deepcopy(story)
        for compact in (False, True):
            packet = mythos.gm_context(state, compact=compact)
            vane = next(x for x in packet["referee"]["participants"] if x["id"] == "vane")
            self.assertEqual(vane["vocal_delivery"], ["Vocal"])
            self.assertNotIn("vocal_delivery", vane["portrayal"])
            self.assertNotIn("vocal_delivery", json.dumps(packet["player_surface"]))
            vane["vocal_delivery"].clear()
        packets = crucible.packets(state, ["vane", "hale"])
        self.assertEqual(packets["vane"]["self"]["vocal_delivery"], ["Vocal"])
        self.assertNotIn("portrayal", packets["vane"]["self"])
        self.assertNotIn("vocal_delivery", json.dumps(mythos.view(state)))
        self.assertEqual(state, before)
        self.assertEqual(story, source_before)
        mythos.verify(state)

    def test_explicit_prospective_source_and_rejection(self):
        story, rules = mythos.load(SID)
        npc = next(x for x in story["antagonists"]["key_npcs"]
                   if x["name"] == "Captain Arthur Vane")
        npc["portrayal"]["vocal_delivery"] = ["Vocal", "Loud", "Outspoken"]
        with patch.object(mythos, "load", side_effect=lambda sid: (
                copy.deepcopy(story), copy.deepcopy(rules))):
            state = mythos.initial(SID, 42)
            for compact in (False, True):
                packet = mythos.gm_context(state, compact=compact)
                vane = next(x for x in packet["referee"]["participants"] if x["id"] == "vane")
                self.assertEqual(vane["vocal_delivery"], npc["portrayal"]["vocal_delivery"])
            packets = crucible.packets(state, ["vane", "hale"])
            self.assertEqual(packets["vane"]["self"]["vocal_delivery"],
                             npc["portrayal"]["vocal_delivery"])
            self.assertEqual(packets["hale"]["self"]["vocal_delivery"], ["Vocal"])
            self.assertNotIn("Outspoken", json.dumps(packets["hale"]))
            mythos.verify(state)
            npc["portrayal"]["vocal_delivery"] = ["Vocal", "Vocal"]
            with self.assertRaisesRegex(ValueError, "Vocal Delivery"):
                mythos.initial(SID, 42)


if __name__ == "__main__":
    unittest.main()

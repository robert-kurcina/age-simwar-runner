import copy
import json
import unittest

from age_runtime.mythos import improvisation, mythos, significance


class DramaticSynthesisTests(unittest.TestCase):
    def setUp(self):
        self.state = mythos.initial("boothbay-expanded", 17)
        _, self.rules = mythos.load("boothbay-expanded")

    def test_new_stimuli_and_replay(self):
        self.assertEqual(sum(map(len, improvisation.DRAMATIC_TABLES.values())), 18)
        self.assertNotIn("ordinary companionship", improvisation.DRAMATIC_TABLES["counterpoint"])
        self.assertIn("legendary accomplishment", improvisation.DRAMATIC_TABLES["counterpoint"])
        for category, ideas in improvisation.DRAMATIC_TABLES.items():
            result = mythos.establish_step(self.state, {"mystery": {
                "operation":"draw", "thread":"wet_ecology", "category":category,
                "turn":self.state["turn"]}})
            draw = improvisation.projection(result, self.rules)["stimuli"][-1]
            self.assertIn(draw["idea"], ideas)
            mythos.verify(result)
            self.assertEqual(result["flags"], self.state["flags"])
            self.assertEqual(result["time"], self.state["time"])
        self.assertNotIn("transformation", improvisation.suggested_categories(self.state, self.rules, "wet_ecology"))

    def test_private_anchors_and_no_inferred_attachment(self):
        npc = next(iter(self.state["npcs"]))
        self.state["dialogue"].append({"id":1, "speaker":npc, "listener":"pc",
                                      "at":self.state["time"], "npc_reaction":{"significance":"Shared concern"}})
        before = copy.deepcopy(self.state)
        packet = significance.projection(self.state, self.rules)
        row = next(r for r in packet["relationship_anchors"] if r["npc"] == npc)
        self.assertEqual(row["significant_claims"][0]["significance"], "Shared concern")
        self.assertNotIn("attachment", row)
        self.assertEqual(self.state, before)
        self.state["ending"] = "terminal"
        self.assertIsNone(significance.projection(self.state, self.rules))

    def test_full_compact_private_parity(self):
        full = mythos.gm_context(self.state)["referee"]["dramatic_anchors"]
        compact = mythos.gm_context(self.state, compact=True)["referee"]["dramatic_anchors"]
        self.assertEqual(full, compact)
        self.assertNotIn("dramatic_anchors", mythos.view(self.state, full_history=True))


if __name__ == "__main__":
    unittest.main()

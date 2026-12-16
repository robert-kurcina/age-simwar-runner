import copy
import json
import unittest
from unittest.mock import Mock, patch

from age_runtime.interfaces import crucible_local
from age_runtime.mythos import crucible, crucible_drives, mythos

BASE = "boothbay-integrated-s36-dxd-fear"
SID = "boothbay-integrated-s36-dxd-crucible"


class CrucibleHighDramaTests(unittest.TestCase):
    def test_source_isolation_and_actor_local_opening_drives(self):
        story, rules = mythos.load(SID)
        old_story, old_rules = mythos.load(BASE)
        self.assertEqual(story, old_story)
        self.assertEqual({k: v for k, v in rules.items() if k != "crucible_drives"}, old_rules)
        old, state = mythos.initial(BASE, 42), mythos.initial(SID, 42)
        self.assertEqual(old["dxd"], state["dxd"])
        self.assertNotEqual(old["source"], state["source"])
        before = copy.deepcopy(state)
        packets = crucible.packets(state, ["vane", "hale", "gilman", "croft"])
        for actor, packet in packets.items():
            self.assertEqual(packet["self"]["opening_drives"], rules["crucible_drives"][actor])
            for other, profile in rules["crucible_drives"].items():
                if other != actor:
                    for assignment in profile["assignments"]:
                        self.assertNotIn(assignment["id"], json.dumps(packet))
            self.assertIn("speech_register", packet["self"])
            self.assertNotIn("Interpretive tension", json.dumps(packet))
        packets["vane"]["self"]["opening_drives"]["assignments"].clear()
        self.assertEqual(state, before)
        self.assertNotIn("opening_drives", json.dumps(mythos.view(state)))
        for compact in (False, True):
            gm = mythos.gm_context(state, compact=compact)
            review = gm["referee"]["dramatic_direction_review"]
            self.assertIn("high-drama Crucible", " ".join(review["procedure"]))
            self.assertNotIn("opening_drives", json.dumps(gm["player_surface"]))
        mythos.verify(old)
        mythos.verify(state)

    def test_validation_and_core_desire_distribution(self):
        _, rules = mythos.load(SID)
        for mutation in ("unknown_actor", "invalid_desire", "duplicate_assignment"):
            bad = copy.deepcopy(rules)
            profiles = bad["crucible_drives"]
            if mutation == "unknown_actor":
                profiles["unknown"] = profiles["vane"]
            elif mutation == "invalid_desire":
                profiles["vane"]["desires"][0]["name"] = "Unknown"
            else:
                profiles["hale"]["assignments"][0]["id"] = profiles["vane"]["assignments"][0]["id"]
            with self.assertRaises(ValueError):
                crucible_drives.validate(bad)
        rng = Mock()
        for tone, low, high in ((-2, "Dominion", "Fellowship"),
                                (0, "Acquisition", "Compassion"),
                                (2, "Security", "Sacrifice")):
            rng.randint.side_effect = [1, 6]
            self.assertEqual(crucible_drives.roll_desire(rng, tone), low)
            self.assertEqual(crucible_drives.roll_desire(rng, tone), high)

    def test_actor_guidance_temperature_and_detached_review(self):
        state = mythos.initial(SID, 42)
        before = copy.deepcopy(state)
        packets = crucible.packets(state, ["vane", "hale"])
        seen = []
        def complete(prompt, model, base, timeout, **kwargs):
            packet = json.loads(prompt.split("\n", 1)[1])
            seen.append((packet["actor"], kwargs))
            self.assertIn("Take the initiative", prompt)
            self.assertIn("do not invent world facts", prompt)
            self.assertNotIn("manufacture drama", prompt)
            return {"packet_id": packet["packet_id"], "intent": "Seek a consequential bargain."}
        with patch.object(crucible_local, "complete_json", side_effect=complete):
            result = crucible_local.deliberate(state, ["vane", "hale"], "fixture")
        self.assertEqual(result["temperature"], 0.85)
        self.assertEqual(result["calls"], 2)
        self.assertEqual(result["authority"], "uncommitted_intentions")
        self.assertEqual({actor for actor, _ in seen}, set(packets))
        self.assertTrue(all(k["temperature"] == 0.85 and k["max_tokens"] == 1536 for _, k in seen))
        self.assertIn("collision and convergence", result["guidance"])
        self.assertEqual(state, before)
        with self.assertRaises(ValueError):
            crucible_local.deliberate(state, ["vane"], "fixture", temperature=float("nan"))

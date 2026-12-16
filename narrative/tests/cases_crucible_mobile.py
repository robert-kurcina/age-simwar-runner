import copy
import json
import unittest

from age_runtime.mythos import crucible, mythos

BASE = "boothbay-integrated-s36-dxd-crucible"
SID = BASE + "-mobile"


def travel(state, actor, destination):
    return mythos.establish_step(state, {"npc_travel": {
        "npc": actor, "destination": destination, "basis": "Seek a direct conversation."}})


def exchange(state, speaker, listener, claim):
    return mythos.establish_step(state, {"npc_exchange": {
        "speaker": speaker, "listener": listener, "claim": claim,
        "stance": "unstated", "intent": "sincere"}})


class CrucibleMobileTests(unittest.TestCase):
    def test_mobility_and_private_original_speech(self):
        story, old_rules = mythos.load(BASE)
        new_story, rules = mythos.load(SID)
        self.assertEqual(story, new_story)
        additions = rules.pop("crucible_mobility")
        for actor in additions:
            rules["npcs"][actor] = old_rules["npcs"][actor]
        self.assertEqual(rules, old_rules)
        old, state = mythos.initial(BASE, 42), mythos.initial(SID, 42)
        self.assertEqual(old["dxd"], state["dxd"])
        self.assertNotEqual(old["source"], state["source"])
        with self.assertRaises(ValueError):
            travel(old, "hale", "Harbor Docks")
        with self.assertRaises(ValueError):
            exchange(state, "hale", "vane", "Let me examine it.")
        state = travel(state, "hale", "Harbor Docks")
        with self.assertRaises(ValueError):
            exchange(state, "hale", "vane", "Let me examine it.")
        state = mythos.step(state, "wait:10")
        packet = crucible.packets(state, ["hale", "vane", "croft"])
        self.assertIn("vane", [p["actor"] for p in packet["hale"]["local_contact_candidates"]])
        self.assertNotIn("hale", [p["actor"] for p in packet["croft"]["local_contact_candidates"]])
        self.assertNotIn("vane-catch", json.dumps(packet["hale"]))
        before = copy.deepcopy(state)
        result = exchange(state, "hale", "vane", "Do not sell anything that could endanger the crew.")
        self.assertEqual(state, before)
        for key in ("time", "turn", "flags", "dxd", "relationships", "resources"):
            self.assertEqual(state[key], result[key])
        self.assertEqual(len(result["dialogue"]), len(state["dialogue"]) + 1)
        packets = crucible.packets(result, ["hale", "vane", "croft"])
        for actor in ("hale", "vane"):
            self.assertIn("endanger the crew", json.dumps(packets[actor]["claims"]))
        self.assertNotIn("endanger the crew", json.dumps(packets["croft"]))
        self.assertNotIn("endanger the crew", json.dumps(mythos.view(result)))
        self.assertNotIn("testimony_source", result["dialogue"][-1])
        with self.assertRaises(ValueError):
            mythos.establish_step(result, {"npc_social_test": {
                "id": "social:unreviewed", "claim": result["dialogue"][-1]["id"],
                "basis": "Speech alone is not a native Test."}})
        with self.assertRaises(ValueError):
            exchange(result, "hale", "vane", "Do not sell anything that could endanger the crew.")
        with self.assertRaises(ValueError):
            exchange(result, "hale", "pc", "Agree with me.")
        mythos.verify(result)
        mythos.verify(old)

    def test_legacy_exchange_and_remote_travel_rejected(self):
        state = mythos.initial(BASE, 42)
        state = travel(state, "eleanor", "Harbor Docks")
        state = mythos.step(state, "wait:10")
        with self.assertRaises(ValueError):
            exchange(state, "eleanor", "vane", "Where is my brother?")
        state = mythos.initial(SID, 42)
        with self.assertRaises(ValueError):
            travel(state, "hale", "The Hollow Crown")
        with self.assertRaises(ValueError):
            exchange(state, "hale", "vane", "I demand an explanation.")

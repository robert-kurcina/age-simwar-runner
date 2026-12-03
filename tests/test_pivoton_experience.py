import copy
import json
import unittest

from age_runtime.interfaces import crucible_local
from age_runtime.mythos import crucible, mythos, pivoton_experience, projections

BASE = "boothbay-integrated-s36-dxd-crucible-xp-response"
SID = "boothbay-integrated-s36-dxd-pivoton-extreme"


class PivotonExperienceTests(unittest.TestCase):
    def test_treatment_only_and_scoped_replacement(self):
        story, rules = mythos.load(SID)
        old_story, old_rules = mythos.load(BASE)
        self.assertEqual(story, old_story)
        self.assertEqual({k: v for k, v in rules.items() if k != "pivoton_experience"}, old_rules)
        state, old = mythos.initial(SID, 42), mythos.initial(BASE, 42)
        self.assertEqual(state["dxd"], old["dxd"])
        self.assertNotEqual(state["source"], old["source"])
        before = copy.deepcopy(state)
        for compact in (False, True):
            gm = mythos.gm_context(state, compact=compact)
            review = gm["referee"]["dramatic_direction_review"]
            self.assertEqual(review["procedure"], [pivoton_experience.GM_DIRECTION])
            self.assertEqual(review["questions"], [])
            self.assertNotIn("Dramatic Direction: privately consider", gm["rendering_contract"]["instruction"])
            self.assertIn("Do not invent aphorisms", gm["rendering_contract"]["instruction"])
            self.assertIn("sustain conversations", gm["rendering_contract"]["instruction"])
            self.assertNotIn("Compose an exceptionally engaging adventure", json.dumps(gm["player_surface"]))
        packets = crucible.packets(state, ["vane", "hale"])
        self.assertIn("initiate the encounter yourself", crucible_local.actor_prompt(packets["vane"]))
        self.assertNotIn("hale-patient", json.dumps(packets["vane"]))
        row = {"packet_id": packets["vane"]["packet_id"], "intent": "Ask the reporter for assistance."}
        report = crucible_local.review(state, ["vane"], {"vane": row})
        self.assertEqual(report["guidance"], pivoton_experience.GM_DIRECTION)
        self.assertEqual(crucible.reassessment(state)["guidance"], pivoton_experience.GM_DIRECTION)
        self.assertEqual(state, before)
        self.assertEqual(projections.rendering_contract(old, old_rules)["version"], 2)
        self.assertNotIn("experience_focus", crucible.packets(old, ["vane"])["vane"])
        mythos.verify(state)
        mythos.verify(old)

    def test_core_tenets_prospective_and_scoped(self):
        sid = "boothbay-integrated-s36-dxd-pivoton-pulp"
        story, rules = mythos.load(sid)
        baseline, old_rules = mythos.load(SID)
        self.assertEqual(story, baseline)
        self.assertEqual({k:v for k,v in rules.items() if k != "pivoton_experience"},
                         {k:v for k,v in old_rules.items() if k != "pivoton_experience"})
        state, old = mythos.initial(sid, 42), mythos.initial(SID, 42)
        self.assertEqual(state["dxd"], old["dxd"])
        self.assertNotEqual(state["source"], old["source"])
        for compact in (True, False):
            gm = mythos.gm_context(state, compact=compact)
            direction = gm["referee"]["dramatic_direction_review"]["procedure"][0]
            self.assertIn("weirdness belongs", direction)
            self.assertIn("Narrative Combat", direction)
            self.assertIn("not summed tiers", direction)
            self.assertNotIn("weirdness belongs", json.dumps(gm["player_surface"]))
        packet = crucible.packets(state, ["vane"])["vane"]
        self.assertEqual(packet["experience_focus"], pivoton_experience.PULP_POLICY)
        self.assertIn("initiate the encounter yourself", crucible_local.actor_prompt(packet))
        result = crucible_local.review(state, ["vane"], {"vane": {"packet_id":packet["packet_id"], "intent":"Seek assistance."}})
        self.assertEqual(result["guidance"], pivoton_experience.direction(rules))
        self.assertEqual(crucible.reassessment(state)["guidance"], result["guidance"])
        self.assertEqual(pivoton_experience.direction(old_rules), pivoton_experience.GM_DIRECTION)
        mythos.verify(old)
        mythos.verify(state)

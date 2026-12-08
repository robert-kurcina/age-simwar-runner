import copy
import json
import unittest

from age_runtime.interfaces import crucible_local
from age_runtime.mythos import genre
from age_runtime.mythos import crucible, mythos, pivoton_experience, projections, fictional_scope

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

    def test_unrestrained_replaces_advisory_prompts_and_keeps_authority(self):
        sid = "boothbay-integrated-s36-dxd-pivoton-unrestrained"
        previous = "boothbay-integrated-s36-dxd-pivoton-pulp"
        story, rules = mythos.load(sid)
        old_story, old_rules = mythos.load(previous)
        self.assertEqual(story, old_story)
        self.assertEqual({k:v for k,v in rules.items() if k != "pivoton_experience"},
                         {k:v for k,v in old_rules.items() if k != "pivoton_experience"})
        state, old = mythos.initial(sid, 42), mythos.initial(previous, 42)
        self.assertEqual(state["dxd"], old["dxd"])
        self.assertNotEqual(state["source"], old["source"])
        before = copy.deepcopy(state)
        for compact in (False, True):
            gm = mythos.gm_context(state, compact=compact)
            review = gm["referee"]["dramatic_direction_review"]
            self.assertEqual(review["procedure"], [pivoton_experience.direction(rules)])
            self.assertIn("giant alien insect bursting through a wall", review["procedure"][0])
            self.assertIn("understanding one phenomenon", review["procedure"][0].lower())
            self.assertIn("unestablished past events", review["procedure"][0])
            self.assertIn("never require exhaustive private dialogue", review["procedure"][0])
            self.assertIn("Reveal only what the Pivoton perceives or learns", review["procedure"][0])
            self.assertIn("Do not rewrite committed history", review["procedure"][0])
            self.assertNotIn("unestablished past events", json.dumps(gm["player_surface"]))
            self.assertEqual(review["questions"], [])
            self.assertEqual(review["consequential_risk"]["guidance"], [pivoton_experience.UNRESTRAINED_RISK])
            self.assertIn("Make victories exhilarating", gm["rendering_contract"]["instruction"])
            self.assertIn("Do not invent aphorisms", gm["rendering_contract"]["instruction"])
            guidance = gm["referee"]["dramatic_guidance"]
            self.assertNotEqual(guidance["literary"], story["dramatic_guidance"]["literary"])
            for key in story["dramatic_guidance"]:
                if key not in ("pivoton", "literary"):
                    self.assertEqual(guidance[key], story["dramatic_guidance"][key])
            self.assertEqual(gm["referee"]["native_adjudication_authority"],
                             mythos.gm_context(old, compact=compact)["referee"]["native_adjudication_authority"])
            self.assertNotIn("wildly entertaining", json.dumps(gm["player_surface"]))
        packet = crucible.packets(state, ["vane"])["vane"]
        prompt = crucible_local.actor_prompt(packet)
        self.assertEqual(prompt, fictional_scope.GUIDANCE + pivoton_experience.UNRESTRAINED_ACTOR + json.dumps(packet, ensure_ascii=False, sort_keys=True))
        self.assertNotIn("hale-patient", prompt)
        response = {"packet_id":packet["packet_id"], "intent":"Demand a commitment from the reporter."}
        report = crucible_local.review(state, ["vane"], {"vane":response})
        self.assertEqual(report["guidance"], pivoton_experience.direction(rules))
        self.assertEqual(crucible.reassessment(state)["guidance"], report["guidance"])
        self.assertEqual(state, before)
        self.assertIn("weirdness belongs", pivoton_experience.direction(old_rules))
        self.assertIn("Pursue bold, consequential action", crucible_local.actor_prompt(crucible.packets(old, ["vane"])["vane"]))
        self.assertNotIn("Waiting, withdrawal", crucible_local.actor_prompt(crucible.packets(old, ["vane"])["vane"]))
        mythos.verify(state)
        mythos.verify(old)

    def test_fear_escalation_reaches_active_trial_and_is_genre_scoped(self):
        sid = "second-whistle-dxd-epistemic"
        _, rules = mythos.load(sid)
        state = mythos.initial(sid, 42)
        before = copy.deepcopy(state)
        for compact in (False, True):
            gm = mythos.gm_context(state, compact=compact)
            direction = gm["referee"]["dramatic_direction_review"]["procedure"][0]
            self.assertIn(genre.FEAR_ESCALATION, direction)
            self.assertIn("visceral, epistemic, psychological and interpersonal", direction)
            self.assertIn("Recontextualize earlier encounters", direction)
            self.assertIn("collective panic", gm["rendering_contract"]["instruction"])
            self.assertIn("enabled native_adjudication", gm["referee"]["guidance"])
            self.assertIn("native_adjudication_authority", gm["referee"])
            self.assertNotIn("simulate independent NPC actions", gm["referee"]["guidance"])
            self.assertFalse(gm["referee"]["capabilities"]["free_form_proposals"])
            self.assertNotIn(genre.FEAR_ESCALATION, json.dumps(gm["player_surface"]))
        for setting in ("Sarna Len", "Riot!", None):
            other = dict(rules, setting=setting)
            self.assertEqual(pivoton_experience.direction(other), pivoton_experience.UNRESTRAINED_DIRECTION)
            self.assertEqual(pivoton_experience.rendering(other), pivoton_experience.UNRESTRAINED_RENDERING)
        terminal = projections.rendering_contract({"ending": {"reason": "depart"}}, rules)
        self.assertNotIn("collective panic", terminal["instruction"])
        self.assertEqual(state, before)
        mythos.verify(state)

    def test_fictional_scope_shared_and_nonmutating(self):
        for sid in (BASE, SID, "boothbay-integrated-s36-dxd-pivoton-pulp",
                    "boothbay-integrated-s36-dxd-pivoton-unrestrained"):
            state = mythos.initial(sid, 42)
            before = copy.deepcopy(state)
            for compact in (False, True):
                gm = mythos.gm_context(state, compact=compact)
                self.assertEqual(gm["referee"]["fictional_scope"], fictional_scope.GUIDANCE)
                self.assertTrue(gm["rendering_contract"]["instruction"].startswith(fictional_scope.GUIDANCE))
                self.assertNotIn(fictional_scope.GUIDANCE, json.dumps(gm["player_surface"]))
            packet = crucible.packets(state, ["vane"])["vane"]
            self.assertTrue(crucible_local.actor_prompt(packet).startswith(fictional_scope.GUIDANCE))
            self.assertEqual(state, before)
            mythos.verify(state)

import copy
import json
import unittest

from age_runtime.core import dxd
from age_runtime.mythos import improvisation, mythos, epistemic, proposals
from unittest.mock import patch


class MysteryImprovisationTests(unittest.TestCase):
    def setUp(self):
        self.state = mythos.initial("boothbay-expanded", 17)
        _, self.rules = mythos.load("boothbay-expanded")

    def establish(self, **request):
        self.state = mythos.establish_step(self.state, {"mystery": request})

    def create(self):
        self.establish(operation="create", id="myst:resonance",
                       question="Why does the sample respond?", basis="New private question",
                       related=["wet_ecology"])

    def commit(self, **overrides):
        request = dict(operation="commit", id="law:response", thread="myst:resonance",
                       subject="phen:sample", property="response", conditions="Intact sample",
                       value="Responds to vibration", basis="GM causal decision", prior=[], evidence=[])
        request.update(overrides)
        self.establish(**request)

    def test_reviewed_local_capability_full_standard_difficulty(self):
        story, original = mythos.load("boothbay-expanded")
        before = copy.deepcopy(original)
        for tn in dxd.STANDARD_TNS:
            rules = copy.deepcopy(original)
            rules["local_proposals"]["survey"]["test"]["tn"] = tn
            proposals.validate_local(rules)
        for tn in (1, 47, True, 13.5):
            rules = copy.deepcopy(original)
            rules["local_proposals"]["survey"]["test"]["tn"] = tn
            with self.assertRaises(ValueError):
                proposals.validate_local(rules)
        rules = copy.deepcopy(original)
        rules["local_proposals"]["survey"]["test"]["tn"] = 46
        with patch.object(mythos, "load", side_effect=lambda sid: (copy.deepcopy(story), copy.deepcopy(rules))):
            state = mythos.initial("boothbay-expanded", 17)
            cap = next(c for c in proposals.local_capabilities(state, rules, mythos.npc_available)
                       if c["approach"] == "survey")
            action = cap["action"]
            request = {"action": action, "approach": "survey", "intent": "Survey under the reviewed fixture conditions."}
            result = mythos.step(state, action, request)
            receipt = result["dxd"]["tests"][-1]
            self.assertEqual(receipt["inputs"]["tn"], 46)
            self.assertFalse(receipt["result"]["passed"])
            mythos.verify(result)
        self.assertEqual(original, before)

    def test_replay_and_private_projection(self):
        self.create()
        self.commit()
        self.establish(operation="link", **{"from":"myst:resonance", "to":"human_changes", "basis":"Possible relation"})
        self.establish(operation="draw", thread="myst:resonance", category="phenomenon", turn=self.state["turn"])
        mythos.verify(self.state)
        full = mythos.gm_context(self.state)["referee"]["mystery_improvisation"]
        compact = mythos.gm_context(self.state, compact=True)["referee"]["mystery_improvisation"]
        self.assertEqual(full, compact)
        self.assertNotIn("phen:sample", json.dumps(mythos.view(self.state, full_history=True)))
        self.assertNotIn("myst:resonance", json.dumps(mythos.view(self.state, full_history=True)))
        self.assertEqual(full["stimuli"], improvisation.projection(self.state, self.rules)["stimuli"])
        self.assertEqual(self.state["flags"], [])

    def test_no_overwrite_and_explicit_prior_reconciliation(self):
        self.create()
        self.commit()
        before = copy.deepcopy(self.state)
        with self.assertRaises(ValueError):
            self.commit(id="law:other", value="Does not respond", prior=["law:response"])
        with self.assertRaises(ValueError):
            self.commit(id="law:other", property="range")
        self.assertEqual(before, self.state)
        self.commit(id="law:range", property="range", value="Limited", prior=["law:response"])
        self.assertEqual(len(improvisation.projection(self.state, self.rules)["commitments"]), 2)

    def test_evidence_and_draw_bounds(self):
        self.create()
        with self.assertRaises(ValueError):
            self.establish(operation="evidence", thread="myst:resonance", proposition="medical_report", basis="Unseen")
        self.establish(operation="draw", thread="myst:resonance", category="event", turn=self.state["turn"])
        with self.assertRaises(ValueError):
            self.establish(operation="draw", thread="myst:resonance", category="discovery", turn=self.state["turn"])
        self.state["ending"] = "terminal"
        self.assertIsNone(improvisation.projection(self.state, self.rules))
        with self.assertRaises(ValueError):
            self.commit()

    def test_discovery_requires_successful_local_record(self):
        self.create()
        self.commit()
        request = dict(operation="discover", id="obs:response", thread="myst:resonance",
                       commitment="law:response", source=0, target=self.state["location"],
                       text="The sample vibrates.", basis="Observed during local survey")
        with self.assertRaises(ValueError):
            self.establish(**request)
        self.state["local_records"].append({"kind":"survey", "target":self.state["location"],
                                            "turn":self.state["turn"], "passed":False})
        with self.assertRaises(ValueError):
            self.establish(**request)
        self.state["local_records"][0]["passed"] = True
        with self.assertRaises(ValueError):
            self.establish(**dict(request, target="wrong location"))
        self.establish(**request)
        self.assertEqual(improvisation.public_discoveries(self.state),
                         [{"id":"obs:response", "text":"The sample vibrates."}])
        with self.assertRaises(ValueError):
            self.establish(**dict(request, id="obs:duplicate"))
        self.assertEqual(epistemic.registry(self.state, self.rules)["obs:response"]["kind"], "fact")
        self.assertTrue(epistemic.sources(self.state, self.rules, "pc", "obs:response"))
        self.assertFalse(epistemic.sources(self.state, self.rules, "hale", "obs:response"))
        self.establish(operation="evidence", thread="wet_ecology", proposition="obs:response", basis="Relevant observation")
        self.commit(id="law:range", property="range", prior=["law:response"], evidence=["obs:response"])
        self.assertEqual(improvisation.projection(self.state, self.rules)["evidence"][0]["kind"], "fact")

    def test_context_draw_preserves_selection_and_replay(self):
        self.create()
        categories = improvisation.suggested_categories(self.state, self.rules, "myst:resonance")
        self.assertEqual(categories.count("discovery"), 2)
        with self.assertRaises(ValueError):
            self.establish(operation="context_draw", thread="myst:resonance", turn=self.state["turn"], categories=["revelation"])
        self.establish(operation="context_draw", thread="myst:resonance", turn=self.state["turn"], categories=categories)
        before = improvisation.projection(self.state, self.rules)["stimuli"]
        self.commit()
        after = improvisation.projection(self.state, self.rules)
        self.assertEqual(before, after["stimuli"])
        self.assertEqual(after["context_draw_categories"]["myst:resonance"].count("phenomenon"), 2)
        with self.assertRaises(ValueError):
            self.establish(operation="draw", thread="myst:resonance", category="event", turn=self.state["turn"])
        mythos.verify(self.state)

    def test_lifecycle_and_callback(self):
        self.create()
        self.commit()
        self.establish(operation="review", thread="myst:resonance", status="dormant",
                       basis="Set aside", evidence=[], commitments=["law:response"])
        self.assertEqual(improvisation.lifecycle(self.state, self.rules, "myst:resonance")["status"], "dormant")
        self.state["local_records"].append({"kind":"survey", "target":self.state["location"],
                                            "turn":self.state["turn"], "passed":True})
        self.establish(operation="discover", id="obs:response", thread="myst:resonance",
                       commitment="law:response", source=0, target=self.state["location"],
                       text="The sample vibrates.", basis="Observed during survey")
        self.establish(operation="evidence", thread="wet_ecology", proposition="obs:response", basis="Possible relationship")
        packet = improvisation.projection(self.state, self.rules)
        self.assertIn({"thread":"myst:resonance", "kind":"shared_evidence", "related":"wet_ecology",
                       "evidence":["obs:response"]}, packet["callback_candidates"])
        self.assertEqual(packet["lifecycle"]["myst:resonance"]["status"], "dormant")
        self.establish(operation="review", thread="myst:resonance", status="resolved",
                       basis="Adequate local explanation", evidence=["obs:response"], commitments=["law:response"])
        with self.assertRaises(ValueError):
            self.establish(operation="review", thread="myst:resonance", status="open",
                           basis="No new evidence", evidence=["obs:response"], commitments=["law:response"])
        self.assertFalse(any(c["thread"] == "myst:resonance" for c in improvisation.projection(self.state, self.rules)["callback_candidates"]))

    def test_lifecycle_review_replay(self):
        self.create()
        self.establish(operation="review", thread="myst:resonance", status="dormant",
                       basis="Leave open for later", evidence=[], commitments=[])
        mythos.verify(self.state)
        self.assertNotIn("myst:resonance", json.dumps(mythos.view(self.state, full_history=True)))

    def test_followup_uses_native_capability_and_fresh_evidence(self):
        self.create()
        self.commit()
        self.state["local_records"].append({"kind":"survey", "target":self.state["location"],
                                            "turn":self.state["turn"], "passed":True})
        self.establish(operation="discover", id="obs:response", thread="myst:resonance",
                       commitment="law:response", source=0, target=self.state["location"],
                       text="The sample vibrates.", basis="Observed during survey")
        request = dict(operation="opportunity", id="opp:compare", thread="myst:resonance",
                       target=self.state["location"], capability="survey",
                       label="Survey for a comparable response", basis="New observation suggests a follow-up",
                       evidence=["obs:response"])
        self.establish(**request)
        with self.assertRaises(ValueError):
            self.establish(**dict(request, id="opp:reroll"))
        cap = next(c for c in proposals.local_capabilities(self.state, self.rules, mythos.npc_available)
                   if c["action"] == "local:opp:compare")
        action = proposals.compile_local(self.state, self.rules,
                       {"action":cap["action"], "approach":cap["approach"], "intent":cap["label"]},
                       mythos.npc_available)
        self.assertEqual(action["test"], self.rules["local_proposals"]["survey"]["test"])
        self.assertEqual(action["mystery_opportunity"], "opp:compare")
        self.state["used"].append(action["id"])
        self.assertFalse(any(c["action"] == action["id"] for c in
                             proposals.local_capabilities(self.state, self.rules, mythos.npc_available)))

    def test_batch_atomicity(self):
        before = copy.deepcopy(self.state)
        with self.assertRaises(ValueError):
            mythos.batch_step(self.state, {"operations": [
                {"establish":{"mystery":{"operation":"create","id":"myst:new","question":"What happened?","basis":"Private question","related":[]}}},
                {"establish":{"mystery":{"operation":"draw","thread":"myst:missing","category":"event","turn":self.state["turn"]}}},
            ]})
        self.assertEqual(before, self.state)


if __name__ == "__main__":
    unittest.main()

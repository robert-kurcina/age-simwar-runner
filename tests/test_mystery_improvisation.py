import copy
import json
import unittest

from age_runtime.mythos import improvisation, mythos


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

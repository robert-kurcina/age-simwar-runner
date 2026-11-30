import copy
import unittest

from age_runtime.mythos import mythos, proposals, epistemic, improvisation


class CharacterAffordanceTests(unittest.TestCase):
    def setUp(self):
        self.state = mythos.initial("boothbay-expanded", 17)
        _, self.rules = mythos.load("boothbay-expanded")

    def capabilities(self, state):
        return proposals.local_capabilities(state, self.rules, mythos.npc_available)

    def test_specialist_methods_differ_by_actual_skills_and_access(self):
        state = mythos.establish_step(self.state, {"details": [{
            "id":"inc:shipping_record", "kind":"object", "label":"Shipping record",
            "description":"A loose shipping record", "basis":"Local documentary material"}]})
        self.assertTrue(any(c["approach"] == "documentary_comparison" for c in self.capabilities(state)))
        self.assertFalse(any(c["approach"] == "coastal_reconstruction" for c in self.capabilities(state)))
        mariner = copy.deepcopy(state)
        mariner["dxd"]["skills"].pop("Investigate")
        mariner["dxd"]["skills"]["Seafaring > Sea-going"] = 2
        self.assertFalse(any(c["approach"] == "documentary_comparison" for c in self.capabilities(mariner)))
        cap = next(c for c in self.capabilities(mariner) if c["approach"] == "coastal_reconstruction")
        action = proposals.compile_local(mariner, self.rules,
            {"action":cap["action"], "approach":cap["approach"], "intent":"Reconstruct local coastal movement"}, mythos.npc_available)
        self.assertEqual(action["test"]["skill"], "Seafaring > Sea-going")
        mariner["dxd"]["skills"].pop("Seafaring > Sea-going")
        self.assertFalse(proposals.completion_available(mariner, self.rules, action, mythos.npc_available))

    def test_npc_discovery_is_private_until_communicated(self):
        state = mythos.establish_step(self.state, {"mystery": {
            "operation":"commit","id":"law:mark","thread":"missing_person",
            "subject":"phen:mark","property":"appearance","conditions":"Intact document",
            "value":"Faded initials","basis":"Private interpretation","prior":[],"evidence":[]}})
        request = {"mystery":{"operation":"npc_discover","id":"obs:initials",
                   "thread":"missing_person","commitment":"law:mark","event":"evt:exam",
                   "text":"The document bears faded initials.","basis":"Completed examination"}}
        with self.assertRaises(ValueError):
            mythos.establish_step(state, request)
        state["timed_detail_events"].append({"id":"evt:exam","npc":"burroughs",
            "authority":"npc_native_test","objective":"goal:investigate","status":"completed",
            "test":{"result":{"passed":False}}})
        with self.assertRaises(ValueError):
            mythos.establish_step(state, request)
        state["timed_detail_events"][0]["test"]["result"]["passed"] = True
        state = mythos.establish_step(state, request)
        self.assertTrue(epistemic.sources(state, self.rules, "burroughs", "obs:initials"))
        self.assertFalse(epistemic.sources(state, self.rules, "pc", "obs:initials"))
        self.assertEqual(improvisation.public_discoveries(state), [])
        with self.assertRaises(ValueError):
            mythos.establish_step(state, request)
        state["dialogue"].append({"id":1,"speaker":"burroughs","listener":"pc",
                                 "proposition":"obs:initials","asserts":True})
        self.assertTrue(epistemic.sources(state, self.rules, "pc", "obs:initials"))
        self.assertIn("obs:initials", improvisation.thread_evidence(state, self.rules, "missing_person"))

    def test_documentary_equipment_and_validation(self):
        state = copy.deepcopy(self.state)
        spec = self.rules["local_proposals"]["documentary_comparison"]
        self.assertTrue(proposals.qualification_met(state, spec))
        state["inventory"].remove("Notepad (pristine)")
        self.assertFalse(proposals.qualification_met(state, spec))
        invalid = copy.deepcopy(self.rules)
        invalid["local_proposals"]["documentary_comparison"]["qualification"]["skills"]["invented skill"] = 1
        with self.assertRaises(ValueError):
            proposals.validate_local(invalid)


if __name__ == "__main__":
    unittest.main()

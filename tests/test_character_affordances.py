import copy
import unittest

from age_runtime.mythos import mythos, proposals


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

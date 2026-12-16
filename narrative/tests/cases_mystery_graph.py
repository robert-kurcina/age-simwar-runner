import unittest
from age_runtime.mythos import mystery_graph

class MysteryGraphTests(unittest.TestCase):
    def fixture(self):
        rules = {"propositions": {"a":{"kind":"fact","flag":"seen_a","initial_knowers":[]},
                                  "b":{"kind":"report","flag":"seen_b","initial_knowers":[]}},
                 "mystery_graph":{"version":1,"threads":{
                     "first":{"question":"What happened?","depth":"personal","evidence":["a"],"related":["second"],"clocks":[],"review":"Review identity."},
                     "second":{"question":"What explains the report?","depth":"technological","evidence":["b"],"related":["first"],"clocks":[],"review":"Review provenance."}}}}
        state = {"flags":[],"dialogue":[],"ending":None}
        return rules,state

    def test_recall_and_no_inferred_resolution(self):
        rules,state=self.fixture()
        mystery_graph.validate(rules)
        self.assertEqual(mystery_graph.projection(state,rules)["threads"][0]["status"],"latent")
        state["flags"].append("seen_a")
        first=mystery_graph.projection(state,rules)["threads"][0]
        self.assertEqual(first["status"],"encountered")
        self.assertEqual(first["related_with_evidence"],[])
        state["dialogue"].append({"proposition":"b","listener":"pc","id":1,"asserts":True})
        first,second=mystery_graph.projection(state,rules)["threads"]
        self.assertEqual(first["related_with_evidence"],["second"])
        self.assertEqual(second["evidence"][0]["access"][0]["kind"],"received_claim")
        self.assertNotIn("seen_b",state["flags"])
        state["ending"]="terminal"
        self.assertIsNone(mystery_graph.projection(state,rules))

    def test_invalid_reference(self):
        rules,_=self.fixture()
        rules["mystery_graph"]["threads"]["first"]["evidence"].append("missing")
        with self.assertRaises(ValueError):
            mystery_graph.validate(rules)

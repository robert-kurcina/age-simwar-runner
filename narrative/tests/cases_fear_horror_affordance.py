"""Rendering guidance is genre-scoped and does not alter terminal authority."""
import copy
import unittest

from age_runtime.mythos.projections import rendering_contract


class FearHorrorAffordanceTests(unittest.TestCase):
    def test_active_fear_guidance_is_scoped_and_read_only(self):
        state = {"ending": None}
        rules = {"setting": "Fear!"}
        before = copy.deepcopy((state, rules))
        contract = rendering_contract(state, rules)
        self.assertIn("Paragraph Packing", contract["instruction"])
        self.assertIn("Ick Factor", contract["instruction"])
        self.assertIn("Compunction", contract["instruction"])
        self.assertIn("Introduce uncanny Events, brutal opposition", contract["instruction"])
        self.assertNotIn("Quiet turns need no fresh anomaly", contract["instruction"])
        self.assertEqual((state, rules), before)
        self.assertIn("Progressive Adversity", contract["instruction"])
        self.assertIn("Protagonist Mortality", contract["instruction"])
        self.assertIn("never by manipulating adjudication", contract["instruction"])
        for other in ({}, {"setting": "Sarna Len"}, {"setting": "Riot!"}, None):
            instruction = rendering_contract(state, other)["instruction"]
            self.assertIn("Genre Fidelity without Adjudicative Bias", instruction)
            self.assertNotIn("Horror Affordance", instruction)
            self.assertNotIn("Progressive Adversity", instruction)
            self.assertNotIn("Protagonist Mortality", instruction)

    def test_terminal_contract_takes_precedence(self):
        state = {"ending": {"reason": "depart"}}
        contract = rendering_contract(state, {"setting": "Fear!"})
        self.assertEqual(contract["purpose"], "terminal_epilogue")
        self.assertNotIn("Horror Affordance", contract["instruction"])
        self.assertNotIn("Progressive Adversity", contract["instruction"])
        self.assertNotIn("Genre Fidelity", contract["instruction"])

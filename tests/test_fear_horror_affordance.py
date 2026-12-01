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
        self.assertIn("Quiet turns need no fresh anomaly", contract["instruction"])
        self.assertEqual((state, rules), before)
        for other in ({}, {"setting": "Sarna Len"}, None):
            self.assertNotIn("Horror Affordance", rendering_contract(state, other)["instruction"])

    def test_terminal_contract_takes_precedence(self):
        state = {"ending": {"reason": "depart"}}
        contract = rendering_contract(state, {"setting": "Fear!"})
        self.assertEqual(contract["purpose"], "terminal_epilogue")
        self.assertNotIn("Horror Affordance", contract["instruction"])

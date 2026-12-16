"""Instruction delivery regression, not a literary quality classifier."""
import unittest

from age_runtime.mythos import mythos, projections


class AuthorialProseContractTests(unittest.TestCase):
    def test_active_and_terminal_contract(self):
        state = mythos.initial("boothbay-integrated", 42)
        for current in (state, mythos.step(state, "depart")):
            for compact in (False, True):
                contract = mythos.gm_context(current, compact=compact)["rendering_contract"]
                self.assertIn(projections.AUTHORIAL_PROSE, contract["instruction"])
                self.assertIn("Do not invent aphorisms", contract["instruction"])
                self.assertIn("narration or dialogue", contract["instruction"])
                self.assertIn("literary strength is not an exception", contract["instruction"])
                self.assertEqual(contract["purpose"], "terminal_epilogue" if current["ending"] else "narrative_rendering")
                for phrase in ("reflexive contrastive negation", "polished triads", "interchangeable witty voices"):
                    self.assertIn(phrase, contract["instruction"])
                if not current["ending"]:
                    for phrase in ("develop the situation creatively before selecting operations",
                                   "consistent nonconsequential sensory details",
                                   "require existing authority before narration",
                                   "Keep mechanical verification private"):
                        self.assertIn(phrase, contract["instruction"])
            mythos.verify(current)

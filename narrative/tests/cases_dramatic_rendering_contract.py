"""Structural coverage for the Phase III guidance-only treatment."""
import copy
import unittest
from age_runtime.mythos import mythos, projections


class DramaticRenderingContractTests(unittest.TestCase):
    def test_private_read_only_contract_across_registered_settings(self):
        for sid in ("boothbay-integrated", "last-dry-road", "seal-beneath-city"):
            with self.subTest(sid=sid):
                state = mythos.initial(sid, 42)
                before = copy.deepcopy(state)
                full = mythos.gm_context(state, compact=False)
                compact = mythos.gm_context(state, compact=True)
                contract = full["rendering_contract"]
                self.assertEqual(contract, compact["rendering_contract"])
                self.assertEqual(contract["version"], 2)
                for phrase in ("Dramatic Direction", "Paragraph Packing", "plausible inference",
                               "voluntary departure", "fabricate a callback"):
                    self.assertIn(phrase, contract["instruction"])
                self.assertNotIn("rendering_contract", mythos.view(state))
                self.assertNotIn("rendering_contract", full["player_surface"])
                self.assertEqual(state, before)
                mythos.verify(state)

    def test_terminal_does_not_resume_gameplay(self):
        state = mythos.step(mythos.initial("boothbay-integrated", 42), "depart")
        before = copy.deepcopy(state)
        for compact in (True, False):
            contract = mythos.gm_context(state, compact=compact)["rendering_contract"]
            self.assertEqual(contract["purpose"], "terminal_epilogue")
            self.assertEqual(contract["version"], 2)
            for phrase in ("one-to-three-sentence", "player-known history", "never post-death play",
                           "no invented aftermath", "No further gameplay"):
                self.assertIn(phrase, contract["instruction"])
        self.assertEqual(state, before)
        mythos.verify(state)

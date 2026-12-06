import copy
import unittest
from unittest.mock import patch

from age_runtime.mythos import creative_exchange as creative, semantic_primes as primes


class SemanticPrimeTests(unittest.TestCase):
    def test_repeatable_unique_deck_draws(self):
        for family, deck in primes.DECK.items():
            draws = [primes.select(seed=42, family=family, ordinal=i) for i in range(len(deck))]
            self.assertEqual(set(d['text'] for d in draws), set(deck))
            self.assertEqual(draws[0], primes.select(seed=42, family=family, ordinal=0))
            with self.assertRaises(ValueError):
                primes.select(seed=42, family=family, ordinal=len(deck))

    def test_dispatch_only_selected_text_and_retry(self):
        baseline = [{'role': 'system', 'content': 'GM baseline'}, {'role': 'user', 'content': 'Negotiate'}]
        sent = []
        def send(packet):
            sent.append(copy.deepcopy(packet))
            return 'fixture response, not inference'
        address = dict(seed=42, family='negotiation', ordinal=0)
        with patch.object(creative, 'prepare', return_value={'preface': None, 'provocation': None}):
            control = creative.dispatch('fixture', baseline, send)
            first = creative.dispatch('fixture', baseline, send, semantic_prime=address)
            second = creative.dispatch('fixture', baseline, send, semantic_prime=address)
        self.assertEqual(first, second)
        self.assertEqual(sent[0], baseline)
        self.assertNotIn('semantic_prime', control)
        receipt = first['semantic_prime']
        self.assertEqual(sent[1], [baseline[0], {'role': 'system', 'content': primes.contribution(receipt)}, baseline[1]])
        self.assertEqual(sent[1], sent[2])
        for other in primes.DECK['negotiation']:
            if other != receipt['text']:
                self.assertNotIn(other, repr(sent[1]))
        self.assertEqual(len(baseline), 2)

    def test_invalid_before_offer_and_terminal(self):
        baseline = [{'role': 'user', 'content': 'Continue'}]
        with patch.object(creative, 'prepare', return_value=None) as prepare:
            for address in ({}, {'seed': True, 'family': 'negotiation', 'ordinal': 0},
                            {'seed': 1, 'family': 'unknown', 'ordinal': 0}):
                with self.assertRaises(ValueError):
                    creative.dispatch('fixture', baseline, lambda _: None, semantic_prime=address)
            prepare.assert_not_called()
            self.assertIsNone(creative.dispatch('fixture', baseline, lambda _: self.fail('terminal sent'),
                semantic_prime={'seed': 1, 'family': 'negotiation', 'ordinal': 0}))

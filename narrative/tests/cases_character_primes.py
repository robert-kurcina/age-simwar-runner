import copy
import json
import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import character_primes as primes, creative_exchange as creative, mythos, drama_awards
from tests.test_ad_hoc_hooks import opening, fact, request


class CharacterPrimeTests(unittest.TestCase):
    def test_native_directional_demeanor(self):
        s = mythos.initial('boothbay-integrated-s36-dxd-npc-morale', 42)
        _, r = mythos.load(s['scenario'])
        address = dict(seed=42, axis='demeanor', actor='vane', target='pc', ordinal=0)
        self.assertEqual(primes.select(s, r, **address)['value'], s['relationships']['vane'])
        for changes in ({'actor':'pc'}, {'actor':'eleanor'}, {'target':'eleanor'}, {'value':3}, {'ordinal':2}):
            with self.assertRaises(ValueError):
                primes.select(s, r, **(address | changes))
        s = opening()
        _, r = mythos.load(s['scenario'])
        with self.assertRaises(ValueError):
            primes.select(s, r, **(address | {'actor':'guild'}))

    def test_reviewed_values_and_private_scope(self):
        s = opening()
        _, r = mythos.load(s['scenario'])
        before = copy.deepcopy(s)
        for axis in ('desire', 'secret_lure'):
            for value in primes.DECK[axis]:
                address = dict(seed=42, axis=axis, actor='guild', value=value, source_ref='private-record:1')
                one = primes.select(s,r,ordinal=0,**address)
                two = primes.select(s,r,ordinal=1,**address)
                self.assertNotEqual(one['text'],two['text'])
                self.assertEqual(one,primes.select(s,r,ordinal=0,**address))
                self.assertNotIn('private-record:1',primes.contribution(one))
                self.assertIn('guild',primes.contribution(one))
                with self.assertRaises(ValueError):
                    primes.select(s,r,ordinal=0,**(address | {'source_ref':None}))
        self.assertEqual(s,before)

    def test_actual_dispatch_and_earned_hook_awards(self):
        s = fact(opening(), 'claim-one')
        baseline = [{'role':'system','content':'GM baseline'},{'role':'user','content':'Negotiate'}]
        address = dict(seed=42, axis='hook', actor='pc', value='professional_accountability', ordinal=0)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'checkpoint.json'
            path.write_text(json.dumps(s))
            before = path.read_bytes()
            control = creative.dispatch(path, baseline, lambda m: m)
            prime = creative.dispatch(path, baseline, lambda m: m, character_prime=address)
            combined = creative.dispatch(path, baseline, lambda m: m, character_prime=address, hook_review=True)
            self.assertEqual(control['response'],baseline)
            self.assertEqual(prime['response'][0],baseline[0])
            self.assertEqual(prime['response'][-1],baseline[-1])
            self.assertNotIn('professional_accountability',repr(combined['response']))
            self.assertIn(primes.HOOK_REVIEW,combined['response'][1]['content'])
            self.assertEqual(prime['character_prime']['text'], combined['character_prime']['text'])
            self.assertEqual(before,path.read_bytes())
            self.assertEqual(s['dxd'].get('xp',0),0)
            with self.assertRaises(ValueError):
                creative.dispatch(path, baseline, lambda m: m, character_prime=address, semantic_prime=dict(seed=42,family='negotiation',ordinal=0))
            with self.assertRaises(ValueError):
                creative.dispatch(path, baseline, lambda m: m, hook_review=True)
        cue = mythos.narrative_step(s,request('claim-one','cue'))
        emph = mythos.narrative_step(s,request('claim-one','emphasis'))
        self.assertEqual(cue['dxd'].get('xp',0),0)
        self.assertEqual(emph['dxd']['xp'],5)
        self.assertTrue(drama_awards.candidates(emph))
        emph = mythos.narrative_step(emph,{'kind':'drama_award','test':len(emph['dxd']['tests'])-1,'affordance':'character_hook'})
        self.assertEqual(emph['dxd']['drama']['available'],1)
        mythos.verify(emph)
        mythos.verify(cue)

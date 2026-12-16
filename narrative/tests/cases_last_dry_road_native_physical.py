"""Prospective PC-only physical activation following L3c's blocked fall."""
import copy
import unittest

from age_runtime.core import dxd_hitpoints, dxd_injury
from age_runtime.mythos import mythos

LEGACY = 'last-dry-road-s24'
CURRENT = 'last-dry-road-s24-dxd-cumulative'
FALL = {'height_index': 0, 'attentive': True,
        'unarmored_hard_ground': True, 'stun_alert_v1': True}


def local_fact(sid, seed):
    state = mythos.initial(sid, seed)
    return mythos.establish_step(state, {'gm_fact': {
        'id': 'fact:fall', 'description': 'A local crossing above dry concrete.',
        'basis': 'Controlled physical authority regression, not live play.',
        'location': state['location'], 'known_by': ['pc']}})


def crossing():
    return {'kind': 'native_adjudication', 'fact': 'fact:fall',
            'basis': 'Accepted exposed crossing', 'stakes': 'Fall on failure',
            'seconds': 60, 'resolution': 'test',
            'test': {'attribute': 'REF', 'tn': 7, 'significance': 'important', 'decision': True},
            'dice': {'favor': 0, 'drama': 0}, 'on_failure': {'fall': dict(FALL)}}


class LastDryRoadNativePhysicalTests(unittest.TestCase):
    def test_prospective_profile_only(self):
        story, rules = mythos.load(LEGACY)
        new_story, new_rules = mythos.load(CURRENT)
        self.assertEqual(story, new_story)
        for key in ('native_injury', 'native_injury_lifecycle', 'native_hitpoints'):
            self.assertIs(new_rules.pop(key), True)
        self.assertEqual(new_rules.pop('injury_accounting'), 'cumulative_v1')
        self.assertEqual(new_rules['dxd']['body_profiles']['pc'].pop('bodypoint_adjustment'), 0)
        self.assertEqual(rules, new_rules)
        old, new = mythos.initial(LEGACY, 42), mythos.initial(CURRENT, 42)
        self.assertNotEqual(old['source'], new['source'])
        self.assertNotIn('injury', old['dxd'])
        self.assertNotIn('hitpoints', old['dxd'])
        self.assertEqual(new['dxd']['injury']['capacity'], 12)
        self.assertEqual(new['dxd']['hitpoints']['capacity'], 14)
        self.assertFalse(any('injury' in n for n in new['npcs'].values()))
        self.assertEqual(old['dxd']['concerns'], new['dxd']['concerns'])
        mythos.verify(old)
        mythos.verify(new)

    def test_legacy_rejects_before_roll(self):
        state = local_fact(LEGACY, 42)
        before = copy.deepcopy(state)
        with self.assertRaisesRegex(ValueError, 'requires reviewed accounting'):
            mythos.narrative_step(state, crossing())
        self.assertEqual(state, before)
        mythos.verify(state)

    def test_avoidance_and_actual_failure(self):
        outcomes = set()
        for seed in range(1, 25):
            state = local_fact(CURRENT, seed)
            before = copy.deepcopy(state)
            result = mythos.narrative_step(state, crossing())
            self.assertEqual(state, before)
            mythos.verify(result)
            passed = result['last_result']['success']
            outcomes.add(passed)
            self.assertEqual('fall' in result['last_result'], not passed)
            if passed:
                self.assertEqual(result['dxd']['injury']['injury'], 0)
                self.assertEqual(result['dxd']['hitpoints']['current'], 14)
            else:
                receipt = result['last_result']['fall']
                self.assertEqual(result['dxd']['injury']['injury'], receipt['bodypoint_loss'])
                self.assertGreater(receipt['bodypoint_loss'], 0)
                self.assertIn('stun_alert', receipt)
            if len(outcomes) == 2:
                break
        self.assertEqual(outcomes, {True, False})

    def test_certain_impact_and_incapacity(self):
        state = local_fact(CURRENT, 2)
        result = mythos.narrative_step(state, {
            'kind': 'native_adjudication', 'fact': 'fact:fall',
            'basis': 'Controlled ten-foot impact', 'stakes': 'Physical consequence',
            'seconds': 1, 'resolution': 'certain', 'exposure': {'fall': dict(FALL)}})
        receipt = result['last_result']['fall']
        self.assertEqual(receipt['damage'], 16)
        self.assertEqual(receipt['hitpoint_loss'], 7)
        self.assertEqual(receipt['bodypoint_loss'], 9)
        self.assertEqual(dxd_injury.projection(result['dxd']['injury'])['bodypoints'], 3)
        self.assertTrue(dxd_hitpoints.incapacitated(result['dxd']))
        self.assertEqual([a['id'] for a in mythos.view(result)['choices']], ['await_assistance'])
        with self.assertRaises(ValueError):
            mythos.step(result, 'observe')
        mythos.verify(mythos.step(result, 'await_assistance'))

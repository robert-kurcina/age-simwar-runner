"""G2: actual source-pinned physical authority across Narrative profiles."""
import copy
import unittest

from age_runtime.core import dxd_hitpoints, dxd_injury
from age_runtime.mythos import mythos
from tests.test_last_dry_road_native_physical import crossing, local_fact

# Legacy ID, HP capacity, Bodypoint capacity, crossing failure seed,
# failed crossing Bodypoint loss. Controlled fixtures, not live gameplay.
PROFILES = (
    ('ram-island-revised-s24', 14, 12, 5, 9),
    ('castine-revised-s24', 14, 12, 5, 10),
    ('last-dry-road-relief-s24', 17, 11, 5, 7),
    ('seal-beneath-city-s24', 30, 11, 11, 3),
)


def impact(state, loss, fid):
    state = mythos.establish_step(state, {'gm_fact': {
        'id': fid, 'location': state['location'], 'known_by': ['pc'],
        'description': 'An established local impact.', 'basis': 'Controlled regression'}})
    return mythos.narrative_step(state, {'kind': 'native_adjudication', 'fact': fid,
        'basis': 'Resolved Bodypoint loss', 'stakes': 'Injury', 'seconds': 1,
        'resolution': 'certain', 'exposure': {'injury': loss}})


class PortablePhysicalProfilesTests(unittest.TestCase):
    def test_exact_profile_delta_and_pools(self):
        for legacy, hp, bp, _, _ in PROFILES:
            with self.subTest(legacy=legacy):
                current = legacy + '-dxd-cumulative'
                story, rules = mythos.load(legacy)
                new_story, new_rules = mythos.load(current)
                self.assertEqual(story, new_story)
                self.assertEqual(new_rules.pop('injury_accounting'), 'cumulative_v1')
                if not rules.get('native_injury'):
                    for key in ('native_injury', 'native_injury_lifecycle', 'native_hitpoints'):
                        self.assertIs(new_rules.pop(key), True)
                    self.assertEqual(new_rules['dxd']['body_profiles']['pc'].pop('bodypoint_adjustment'), 0)
                self.assertEqual(rules, new_rules)
                old, new = mythos.initial(legacy, 42), mythos.initial(current, 42)
                self.assertNotEqual(old['source'], new['source'])
                self.assertEqual(new['dxd']['hitpoints']['capacity'], hp)
                self.assertEqual(new['dxd']['injury']['capacity'], bp)
                self.assertEqual(new['dxd']['injury']['accounting'], 'cumulative_v1')
                self.assertEqual(old['dxd']['concerns'], new['dxd']['concerns'])
                self.assertEqual(old['npcs'], new['npcs'])
                mythos.verify(old)
                mythos.verify(new)

    def test_crossing_legacy_rejection_and_current_branches(self):
        for legacy, hp, bp, seed, loss in PROFILES:
            with self.subTest(legacy=legacy):
                old = local_fact(legacy, 42)
                before = copy.deepcopy(old)
                with self.assertRaisesRegex(ValueError, 'requires reviewed accounting'):
                    mythos.narrative_step(old, crossing())
                self.assertEqual(old, before)
                mythos.verify(old)
                current = legacy + '-dxd-cumulative'
                good = mythos.narrative_step(local_fact(current, 42), crossing())
                self.assertTrue(good['last_result']['success'])
                self.assertNotIn('fall', good['last_result'])
                self.assertEqual(good['dxd']['hitpoints']['current'], hp)
                self.assertEqual(good['dxd']['injury']['injury'], 0)
                mythos.verify(good)
                state = local_fact(current, seed)
                before = copy.deepcopy(state)
                failed = mythos.narrative_step(state, crossing())
                self.assertEqual(state, before)
                self.assertFalse(failed['last_result']['success'])
                receipt = failed['last_result']['fall']
                self.assertEqual(receipt['bodypoint_loss'], loss)
                self.assertEqual(dxd_injury.projection(failed['dxd']['injury'])['bodypoints'], bp - loss)
                self.assertEqual(failed['dxd']['hitpoints']['current'], hp - receipt['hitpoint_loss'])
                self.assertEqual(dxd_hitpoints.incapacitated(failed['dxd']), not receipt['stun_alert']['passed'])
                if dxd_hitpoints.incapacitated(failed['dxd']):
                    self.assertEqual([a['id'] for a in mythos.view(failed)['choices']], ['await_assistance'])
                    mythos.verify(mythos.step(failed, 'await_assistance'))
                mythos.verify(failed)

    def test_cumulative_loss_and_separate_hp(self):
        for legacy, hp, bp, _, _ in PROFILES:
            with self.subTest(legacy=legacy):
                state = mythos.initial(legacy + '-dxd-cumulative', 42)
                for n, loss in enumerate((2, 3)):
                    state = impact(state, loss, f'fact:impact_{n}')
                    mythos.verify(state)
                self.assertEqual(dxd_injury.projection(state['dxd']['injury'])['bodypoints'], bp - 5)
                self.assertEqual(state['dxd']['hitpoints']['current'], hp)

    def test_seal_actual_float_preserves_magic(self):
        outputs = []
        for sid in ('seal-beneath-city-s24', 'seal-beneath-city-s24-dxd-cumulative'):
            state = mythos.initial(sid, 42)
            state = mythos.step(state, 'survey_gallery_crossing')
            state = mythos.narrative_step(state, {'kind': 'float_crossing', 'route': 'gallery_crossing'})
            mythos.verify(state)
            self.assertEqual(state['location'], 'Gallery')
            self.assertEqual(state['dxd']['magic']['living']['current'], 13)
            self.assertEqual(state['dxd']['injury']['capacity'], 11)
            outputs.append(state['dxd']['magic'])
        self.assertEqual(*outputs)

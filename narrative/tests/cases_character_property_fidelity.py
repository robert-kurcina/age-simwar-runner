"""Bounded actual-profile fidelity: assignments, scoped access and composed coverage."""
import unittest

from age_runtime.mythos import (crucible, mythos, prime_composition, prime_host,
    prime_pilot, prime_sarnalen, prime_semantic_library)


class CharacterPropertyFidelityTests(unittest.TestCase):
    def exercise(self, profile, records):
        state = mythos.initial(profile, 42)
        _, rules = mythos.load(profile)
        before = mythos.digest(state)
        sources = prime_host._sources(state, rules)
        full = mythos.gm_context(state)
        compact = mythos.gm_context(state, compact=True)
        native = full['referee']['native_character_context']
        self.assertEqual(native, compact['referee']['native_character_context'])
        self.assertEqual(native['pc']['definition'], state['character_profiles']['pc'])
        for owner, rows in sources.items():
            cards = prime_composition.semantic(records, rows, seed=42, owner=owner)
            self.assertGreaterEqual(len(cards), 100)
            self.assertEqual({b for c in cards for b in c['bindings']}, {r['id'] for r in rows})
            live = state['dxd'] if owner == 'pc' else state['npcs'][owner]
            for row in rows:
                if row['family'] in ('skill', 'trait'):
                    field = 'skills' if row['family'] == 'skill' else ('traits' if owner == 'pc' else 'dxd_traits')
                    value = live[field][row['value']['name']]
                    self.assertEqual(row['value']['level'], value['level'] if isinstance(value, dict) else value)
            if owner == 'pc':
                continue
            packet = crucible.packets(state, [owner])[owner]
            own = packet['self']
            for row in rows:
                if row['family'] == 'desire':
                    self.assertIn(row['value'], own['opening_drives']['desires'])
                elif row['family'] in ('secret', 'lure'):
                    self.assertIn(row['value'], own['opening_drives']['assignments'])
                elif row['family'] == 'story_secret':
                    self.assertEqual(row['value'], own['secret'])
                elif row['family'] == 'story_motivation':
                    self.assertEqual(row['value'], own['motivation'])
                elif row['family'] == 'demeanor':
                    self.assertEqual(row['target'], 'pc')
                    self.assertEqual(row['value'], packet['relationship']['demeanor'])
            for other, other_rows in sources.items():
                if other == owner:
                    continue
                for row in other_rows:
                    if row['family'] in ('secret', 'lure'):
                        self.assertNotIn(row['value']['id'], [a['id'] for a in own.get('opening_drives', {}).get('assignments', [])])
        self.assertEqual(mythos.digest(state), before)
        mythos.verify(state)
        return sources, rules

    def test_second_whistle_actual_assignments(self):
        sources, rules = self.exercise(prime_pilot.PROFILE, prime_semantic_library.records())
        # Sparse profile is not an absence of native Character Hooks: Skills,
        # Heritage and profession are Hooks even without a dedicated rules entry.
        self.assertFalse(any(r['family'] in ('trait', 'desire', 'secret', 'lure') for r in sources['pc']))
        self.assertTrue(any(r['family'] == 'heritage' for r in sources['pc']))
        self.assertFalse(rules.get('pc_leverage'))

    def test_seal_actual_assignments(self):
        sources, rules = self.exercise(prime_sarnalen.PROFILE, prime_sarnalen.roster_records())
        pc = {r['id']: r for r in sources['pc']}
        self.assertEqual(len(pc), 52)
        self.assertEqual(pc['hook:professional_accountability']['value'], rules['character_hooks']['professional_accountability']['fact'])
        self.assertEqual({pc[f'{k}:{k}']['value'] for k in ('environ', 'society', 'culture')}, {'Coastal', 'Cityfolk', 'Crafting'})
        self.assertFalse(rules.get('pc_leverage'))
        self.assertTrue(all(any(r['family'] == 'story_secret' for r in rows) and not any(r['family'] == 'secret' for r in rows) for a, rows in sources.items() if a != 'pc'))

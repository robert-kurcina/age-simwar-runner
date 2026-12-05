"""Shared imports use original rows, explicit allowlists and private provenance."""
import hashlib
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from age_runtime.mythos import dramatic_control as control, dramatic_hooks as hooks, dramatic_pools as pools


def table(prefixes):
    return '\n'.join(f'| {prefix}{i:02d} | source | scope {i} | danger | Event {prefix}{i:02d}. |'
                     for prefix in prefixes for i in range(1, 81))


SOURCES = {'a.md': table('UW'), 'b.md': table('TB')}
PROFILE = 'ram-island-revised-s24-dxd-responsive'


class SharedPoolTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.db = self.root / 'private.sqlite'
        self.manifest = pools.manifest_for(PROFILE)
        self.ids = sorted(i for ids in self.manifest['layers'].values() for i in ids)

    def init(self, manifest=None, sources=None):
        hooks.initialize_mixed(self.db, 'session', 41,
                               SOURCES if sources is None else sources,
                               self.manifest if manifest is None else manifest)

    def test_selected_only_and_scope(self):
        self.init()
        with sqlite3.connect(self.db) as db:
            self.assertEqual([r[0] for r in db.execute('SELECT id FROM seeds ORDER BY id')], self.ids)
            desc = json.loads(db.execute('SELECT descriptor FROM import_manifest').fetchone()[0])
            self.assertEqual(desc['manifest'], self.manifest)
            self.assertEqual(desc['sources'], {k: hashlib.sha256(v.encode()).hexdigest() for k, v in SOURCES.items()})
        with self.assertRaises(ValueError):
            hooks.sync(self.db, 'session', 'r1', 4, {'pc': {'role': 'pivoton', 'eligible': ['U80']}})
        self.assertEqual(hooks.sync(self.db, 'session', 'r1', 4, {
            'pc': {'role': 'pivoton', 'eligible': self.ids},
            'npc': {'role': 'major', 'eligible': self.ids}}), {})
        chosen = hooks.offer(self.db, 'session', 'r1')
        self.assertIn(chosen['event'], [f'Event {i}.' for i in self.ids])
        self.assertEqual(set(chosen), {'offer_id', 'actor', 'event', 'scope'})
        self.assertEqual(chosen, hooks.offer(self.db, 'session', 'r1'))

    def test_duplicate_and_missing_ids_fail_before_creation(self):
        for layers in ({'universal': ['U01'], 'genre': ['U01']},
                       {'genre': ['U99']}, {'universal': []}, {'unknown': ['U01']}):
            with self.assertRaises(ValueError):
                self.init(self.manifest | {'layers': layers})
            self.assertFalse(self.db.exists())
        with self.assertRaises(ValueError):
            self.init(sources=SOURCES | {'duplicate.md': SOURCES['a.md']})
        self.assertFalse(self.db.exists())

    def test_identity_and_existing_database(self):
        self.init()
        original = self.db.read_bytes()
        with self.assertRaises(FileExistsError):
            self.init(self.manifest | {'version': 'different'})
        self.assertEqual(self.db.read_bytes(), original)
        other = self.root / 'other.sqlite'
        hooks.initialize_mixed(other, 'session', 41, dict(reversed(list(SOURCES.items()))), self.manifest)
        with sqlite3.connect(self.db) as first, sqlite3.connect(other) as second:
            self.assertEqual(first.execute('SELECT source FROM meta').fetchone(), second.execute('SELECT source FROM meta').fetchone())
        third = self.root / 'third.sqlite'
        hooks.initialize_mixed(third, 'session', 41, SOURCES, self.manifest | {'version': 'different'})
        with sqlite3.connect(self.db) as first, sqlite3.connect(third) as changed:
            self.assertNotEqual(first.execute('SELECT source FROM meta').fetchone(), changed.execute('SELECT source FROM meta').fetchone())

    def test_pinned_source_bytes(self):
        pins = {}
        for name, text in SOURCES.items():
            raw = text.encode()
            (self.root / name).write_bytes(raw)
            pins[name] = hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()
        with patch.object(pools, 'SOURCE_PINS', pins):
            self.assertEqual(pools.load_sources(self.root), SOURCES)
            (self.root / 'a.md').write_text('changed')
            with self.assertRaises(ValueError):
                pools.load_sources(self.root)

    def test_manifest_counts_and_exact_profiles(self):
        expected = {'ram-island': 32, 'castine': 35, 'last-dry-road': 45}
        for profile, family in pools.PROFILES.items():
            manifest = pools.manifest_for(profile)
            ids = [i for group in manifest['layers'].values() for i in group]
            self.assertEqual(len(set(ids)), expected[family])
            self.assertEqual(len(ids), expected[family])
            self.assertEqual({i[0] for i in ids}, set('UWTB') if family != 'last-dry-road' else set('UWB'))
        with self.assertRaises(ValueError):
            pools.manifest_for('unknown')

    def test_native_older_roster_and_mixed_bridge(self):
        ids = self.ids
        roster = pools.major_ids(PROFILE)
        self.assertEqual(roster, {'matteo', 'keeper', 'clerk'})
        state = {'scenario': PROFILE, 'source': 'source', 'seed': 41,
                 'history': [], 'dxd': {'memory_edits': []}, 'ending': None,
                 'pacing': {'spotlights': []}, 'npcs': {a: {} for a in roster}}
        checkpoint = self.root / 'session.json'
        review = {a: ids for a in roster | {'pc'}}
        with patch.object(control, '_snapshot', return_value=(state, {}, 'r1')), \
                patch.object(pools, 'load_sources', return_value=SOURCES):
            self.assertEqual(control.provision(checkpoint, self.db, review), {})
            with sqlite3.connect(self.db) as db:
                self.assertEqual(dict(db.execute('SELECT actor,count(*) FROM hooks GROUP BY actor')),
                                 {'pc': 3, **{a: 1 for a in roster}})
            selected = control.gm_offer(checkpoint, self.db, 'request', actor='keeper')
            self.assertEqual(selected['actor'], 'keeper')
            self.assertEqual(set(selected), {'offer_id', 'actor', 'event', 'scope'})
            self.assertEqual(control.gm_offer(checkpoint, self.db, 'request'), selected)


if __name__ == '__main__':
    unittest.main()

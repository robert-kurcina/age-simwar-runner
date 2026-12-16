import sqlite3
import tempfile
import unittest
from pathlib import Path
from age_runtime.mythos import dramatic_hooks as hooks


TABLE = '\n'.join(f'| {pool}{i:02d} | H01.01 | local scope | danger | Event {pool}{i:02d}. |'
                  for pool in ('U', 'W') for i in range(1, 31))
POOL = [f'U{i:02d}' for i in range(1, 31)]


class DramaticHooksTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'private.sqlite'
        hooks.initialize(self.path, 'session', 41, TABLE, 'U')
        self.actors = {'pc': {'role': 'pivoton', 'eligible': POOL},
                       **{f'npc{i}': {'role': 'major', 'eligible': POOL} for i in range(8)}}

    def sync(self, rev='r1', completed=0, actors=None, ended=False):
        return hooks.sync(self.path, 'session', rev, completed,
                          self.actors if actors is None else actors, ended=ended)

    def offer(self, rev='r1', trigger='request', actor=None):
        return hooks.offer(self.path, 'session', rev, trigger, actor=actor)

    def counts(self):
        with sqlite3.connect(self.path) as db:
            return dict(db.execute("SELECT actor,count(*) FROM hooks WHERE status IN "
                                   "('reserve','offered','deferred','realized') GROUP BY actor"))

    def test_import_and_minimum(self):
        self.assertEqual(len(hooks.contextual_seeds(TABLE, 'U')), 30)
        self.assertEqual(self.sync(), {})
        self.assertEqual(self.counts(), {'pc': 3, **{f'npc{i}': 1 for i in range(8)}})
        self.assertEqual(self.sync(), {})
        with self.assertRaises(ValueError):
            hooks.contextual_seeds(TABLE + '\n' + TABLE, 'U')

    def test_periodic_trigger_and_retry(self):
        self.sync()
        self.assertIsNone(self.offer(trigger='periodic'))
        self.sync('r2', 4)
        result = self.offer('r2', 'periodic')
        self.assertEqual(set(result), {'offer_id', 'actor', 'event', 'scope'})
        self.assertEqual(result, self.offer('r2'))
        other = next(a for a in self.actors if a != result['actor'])
        self.assertIsNone(self.offer('r2', actor=other))
        self.sync('r3', 4)
        self.assertEqual(result, self.offer('r3'))
        with self.assertRaises(ValueError):
            self.offer('r2')

    def test_seeded_repeatability(self):
        self.sync()
        expected = self.offer()
        second = Path(self.tmp.name) / 'second.sqlite'
        hooks.initialize(second, 'session', 41, TABLE, 'U')
        hooks.sync(second, 'session', 'r1', 0, dict(reversed(list(self.actors.items()))))
        self.assertEqual(expected, hooks.offer(second, 'session', 'r1', 'request'))

    def test_realization_and_refill(self):
        self.sync()
        result = self.offer(actor='pc')
        token = result['offer_id']
        self.assertEqual(hooks.settle(self.path, 'session', 'r1', token, 'realized', 'fact:a'), {})
        self.assertEqual(hooks.settle(self.path, 'session', 'r1', token, 'realized', 'fact:a'), {})
        self.assertIsNone(self.offer())
        self.assertEqual(self.counts()['pc'], 3)
        self.assertEqual(hooks.resolve(self.path, 'session', 'r1', token, 'fact:b'), {})
        self.assertEqual(hooks.resolve(self.path, 'session', 'r1', token, 'fact:b'), {})
        self.assertEqual(self.counts()['pc'], 3)
        self.sync('r2', 1)
        self.assertNotEqual(self.offer('r2', actor='pc')['event'], result['event'])

    def test_defer_has_distinct_delivery_token(self):
        self.sync()
        one = self.offer(actor='pc')
        hooks.settle(self.path, 'session', 'r1', one['offer_id'], 'deferred', 'active scene')
        self.sync('r2', 1)
        two = self.offer('r2', actor='pc')
        self.assertEqual(one['event'], two['event'])
        self.assertNotEqual(one['offer_id'], two['offer_id'])
        with self.assertRaises(ValueError):
            hooks.settle(self.path, 'session', 'r2', one['offer_id'], 'realized', 'fact:wrong')
        hooks.settle(self.path, 'session', 'r2', two['offer_id'], 'realized', 'fact:right')
        self.assertIsNone(self.offer('r2'))

    def test_pending_and_departure(self):
        self.sync()
        first = self.offer(actor='npc0')
        active = {a: v for a, v in self.actors.items() if a != 'npc0'}
        self.sync('r2', 1, active)
        self.assertIsNone(self.offer('r2'))
        hooks.settle(self.path, 'session', 'r2', first['offer_id'], 'retired', 'actor departed')
        self.assertIsNotNone(self.offer('r2', actor='pc'))

    def test_scope_deficit_and_closed_session(self):
        actors = {'pc': {'role': 'pivoton', 'eligible': ['U01']},
                  'npc': {'role': 'major', 'eligible': []}}
        self.assertEqual(self.sync(actors=actors), {'pc': 2, 'npc': 1})
        self.assertEqual(self.offer()['event'], 'Event U01.')
        self.sync('r2', 1, actors, ended=True)
        self.assertIsNone(self.offer('r2'))
        with self.assertRaises(ValueError):
            self.sync('r3', 1, actors)

    def test_refill_reassigns_unoffered_reservations_for_scarce_scope(self):
        actors = {'pc': {'role': 'pivoton', 'eligible': POOL[:4]}}
        self.assertEqual(self.sync(actors=actors), {})
        with sqlite3.connect(self.path) as db:
            scarce = db.execute("SELECT seed FROM hooks WHERE status='reserve' ORDER BY seed").fetchone()[0]
        actors['npc'] = {'role': 'major', 'eligible': [scarce]}
        self.assertEqual(self.sync('r2', 1, actors), {})
        self.assertEqual(self.counts(), {'pc': 3, 'npc': 1})
        self.assertEqual(self.offer('r2', actor='npc')['event'], f'Event {scarce}.')

    def test_bad_inputs_and_stale_snapshots(self):
        self.sync()
        for actors in ({'pc': {'role': 'pivoton', 'eligible': ['W01']}},
                       {'pc': {'role': 'minor', 'eligible': []}}):
            with self.assertRaises(ValueError):
                self.sync('r2', 1, actors)
        self.sync('r2', 1)
        with self.assertRaises(ValueError):
            self.sync('r1', 1)
        with self.assertRaises(ValueError):
            self.sync('r2', 2)
        with self.assertRaises(ValueError):
            self.sync('r3', 0)
        with self.assertRaises(ValueError):
            hooks.offer(self.path, 'wrong', 'r2', 'request')
        with self.assertRaises(ValueError):
            hooks.offer(self.path, 'session', None, 'request')
        missing = self.path.with_name('missing.sqlite')
        with self.assertRaises(sqlite3.OperationalError):
            hooks.offer(missing, 'session', 'r2', 'request')
        self.assertFalse(missing.exists())

    def test_no_overwrite_and_restore(self):
        self.sync()
        original = self.offer()
        with self.assertRaises(FileExistsError):
            hooks.initialize(self.path, 'session', 41, TABLE, 'U')
        restored = self.path.with_name('restore.sqlite')
        with sqlite3.connect(self.path) as source, sqlite3.connect(restored) as destination:
            source.backup(destination)
        self.assertEqual(hooks.offer(restored, 'session', 'r1', 'request'), original)


if __name__ == '__main__':
    unittest.main()

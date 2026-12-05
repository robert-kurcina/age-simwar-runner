"""SQLite bridge tests: mock only the verified native snapshot boundary."""
import copy
import sqlite3
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

from age_runtime.mythos import dramatic_control as control, mythos

TABLE = '\n'.join(f'| {pool}{i:02d} | H01.01 | local scope | danger | Event {pool}{i:02d}. |'
                  for pool in ('U', 'W') for i in range(1, 31))
POOL = [f'U{i:02d}' for i in range(1, 31)]


class DramaticControlTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        contexts = ExitStack()
        self.addCleanup(contexts.close)
        root = Path(self.tmp.name)
        self.checkpoint = root / 'session.json'
        self.sidecar = root / 'private.sqlite'
        table = root / 'table.md'
        table.write_text(TABLE, encoding='utf-8')
        contexts.enter_context(patch.object(control, 'TABLE', table))
        self.state = {'scenario': 'the-unflooded-dxd-trial', 'source': 'source', 'seed': 19,
                      'history': [], 'dxd': {'memory_edits': []}, 'ending': None,
                      'pacing': {'spotlights': []}, 'npcs': {'a': {}, 'b': {}}}
        self.rules = {'crucible_drives': {'a': {}, 'b': {}}}
        self.reviewed = {a: POOL for a in ('pc', 'a', 'b')}
        contexts.enter_context(patch.object(control, '_snapshot', side_effect=self.snapshot))

    def snapshot(self, _path):
        state = copy.deepcopy(self.state)
        return state, self.rules, mythos.digest(state)

    def provision(self):
        return control.provision(self.checkpoint, self.sidecar, self.reviewed)

    def sync(self, **kwargs):
        return control.synchronize(self.checkpoint, self.sidecar, self.reviewed, **kwargs)

    def offer(self, trigger='request', **kwargs):
        return control.gm_offer(self.checkpoint, self.sidecar, trigger, **kwargs)

    def fact(self, identity):
        self.state.setdefault('gm_facts', []).append({'id': identity})
        self.state['history'].append({'establish': {'gm_fact': {'id': identity}}})

    def complete(self, n=1):
        for _ in range(n):
            self.state['pacing']['spotlights'].append({'status': 'completed'})
            self.state['history'].append({'narrative': {'kind': 'complete'}})

    def ack(self, token, outcome, basis):
        return control.acknowledge(self.checkpoint, self.sidecar, token, outcome, basis)

    def test_provision_roles_and_scope(self):
        self.assertEqual(self.provision(), {})
        with sqlite3.connect(self.sidecar) as db:
            self.assertEqual(dict(db.execute("SELECT actor,count(*) FROM hooks GROUP BY actor")),
                             {'pc': 3, 'a': 1, 'b': 1})
            self.assertEqual(db.execute('SELECT count(*) FROM seeds').fetchone()[0], 30)
        self.assertIsNone(self.offer('periodic'))
        result = self.offer(actor='pc')
        self.assertEqual(set(result), {'actor', 'offer_id', 'event', 'scope'})
        self.assertEqual(result['actor'], 'pc')
        self.assertEqual(result, self.offer())
        self.assertIsNone(self.offer(actor='a'))

    def test_pending_recoverable_across_native_boundary(self):
        self.provision()
        first = self.offer()
        self.complete(4)
        with self.assertRaises(ValueError):
            self.offer('periodic')
        self.sync()
        self.assertEqual(first, self.offer('periodic'))
        self.ack(first['offer_id'], 'deferred', 'ongoing scene')
        self.assertEqual(self.offer('periodic')['event'], first['event'])

    def test_new_evidence_and_resolution(self):
        self.fact('fact:old')
        self.provision()
        token = self.offer()['offer_id']
        with self.assertRaises(ValueError):
            self.ack(token, 'realized', 'fact:old')
        with self.assertRaises(ValueError):
            self.ack(token, 'realized', 'fact:fake')
        self.fact('fact:realized')
        with self.assertRaises(ValueError):
            self.ack(token, 'realized', 'fact:realized')
        self.sync()
        self.assertEqual(self.ack(token, 'realized', 'fact:realized'), {})
        self.assertEqual(self.ack(token, 'realized', 'fact:realized'), {})
        with self.assertRaises(ValueError):
            control.close_hook(self.checkpoint, self.sidecar, token, 'fact:realized')
        self.fact('fact:resolved')
        self.sync()
        self.assertEqual(control.close_hook(self.checkpoint, self.sidecar, token, 'fact:resolved'), {})
        self.assertEqual(control.close_hook(self.checkpoint, self.sidecar, token, 'fact:resolved'), {})
        self.complete()
        self.sync()
        second = self.offer()['offer_id']
        with self.assertRaises(ValueError):
            self.ack(second, 'realized', 'fact:realized')

    def test_divergent_history_and_wrong_checkpoint(self):
        self.fact('fact:original')
        self.provision()
        self.state['history'][0] = {'establish': {'gm_fact': {'id': 'fact:different'}}}
        with self.assertRaisesRegex(ValueError, 'diverged'):
            self.sync()
        self.state['history'][0] = {'establish': {'gm_fact': {'id': 'fact:original'}}}
        with self.assertRaises(ValueError):
            control.synchronize(self.checkpoint.with_name('other.json'), self.sidecar, self.reviewed)
        self.assertIsNotNone(self.offer())

    def test_memory_edit_divergence(self):
        self.state['dxd']['memory_edits'] = [{'memory': 'original'}]
        self.provision()
        self.state['dxd']['memory_edits'] = [{'memory': 'changed'}]
        with self.assertRaisesRegex(ValueError, 'diverged'):
            self.sync()

    def test_incomplete_scope_and_terminal(self):
        self.reviewed.pop('b')
        with self.assertRaises(ValueError):
            self.provision()
        self.assertFalse(self.sidecar.exists())
        self.assertEqual(control.provision(self.checkpoint, self.sidecar, self.reviewed,
                                           inactive={'b': 'departed'}), {})
        self.assertIsNone(self.offer(actor='b'))
        self.state['ending'] = {'reason': 'departure'}
        self.state['history'].append({'action': 'depart'})
        self.reviewed = {}
        self.sync()
        self.assertIsNone(self.offer())

    def test_atomic_rollback_of_rejected_lifecycle(self):
        self.provision()
        token = self.offer()['offer_id']
        self.ack(token, 'deferred', 'scene remains active')
        self.fact('fact:late')
        self.sync()
        with self.assertRaises(ValueError):
            self.ack(token, 'realized', 'fact:late')
        with sqlite3.connect(self.sidecar) as db:
            self.assertIsNone(db.execute('SELECT realized_fact FROM native_offers WHERE id=?',
                                         (token,)).fetchone()[0])

    def test_restore_corresponding_pair(self):
        self.provision()
        first = self.offer()
        backup = self.sidecar.with_name('backup.sqlite')
        with sqlite3.connect(self.sidecar) as src, sqlite3.connect(backup) as dst:
            src.backup(dst)
        original = copy.deepcopy(self.state)
        self.complete()
        self.sync()
        self.state = original
        with self.assertRaises(ValueError):
            self.offer()
        backup.replace(self.sidecar)
        self.assertEqual(first, self.offer())


if __name__ == '__main__':
    unittest.main()

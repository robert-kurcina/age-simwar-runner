"""Delivery scheduling and actual message transport with mocked native snapshot."""
import copy
import sqlite3
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

from age_runtime.mythos import creative_exchange as creative, dramatic_control as control, dramatic_hooks as hooks, mythos

TABLE = '\n'.join(f'| U{i:02d} | source | local scope | danger | Event U{i:02d}. |' for i in range(1, 31))
IDS = [f'U{i:02d}' for i in range(1, 31)]


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        contexts = ExitStack()
        self.addCleanup(contexts.close)
        root = Path(self.tmp.name)
        self.path = root / 'session.json'
        self.db = root / 'private.sqlite'
        table = root / 'table.md'
        table.write_text(TABLE, encoding='utf-8')
        contexts.enter_context(patch.object(control, 'TABLE', table))
        self.state = {'scenario': 'the-unflooded-dxd-private-pacing', 'source': 'source', 'seed': 41,
                      'history': [], 'dxd': {'memory_edits': []}, 'ending': None,
                      'pacing': {'private': True, 'spotlights': []}, 'npcs': {'a': {}}}
        self.rules = {'crucible_drives': {'a': {}}}
        self.review = {'pc': IDS, 'a': IDS}
        contexts.enter_context(patch.object(control, '_snapshot', side_effect=self.snapshot))
        self.messages = [{'role': 'system', 'content': 'GM baseline'}, {'role': 'user', 'content': 'Continue'}]
        self.sent = []

    def snapshot(self, _path):
        state = copy.deepcopy(self.state)
        return state, self.rules, mythos.digest(state)

    def provision(self):
        control.provision(self.path, self.db, self.review)

    def advance(self, count):
        for _ in range(count):
            self.state['pacing']['spotlights'].append({'status': 'completed'})
            self.state['history'].append({'kind': 'complete'})
        control.synchronize(self.path, self.db, self.review)

    def offer(self, trigger='periodic', actor=None):
        return control.gm_offer(self.path, self.db, trigger, actor=actor)

    def retire(self, event):
        control.acknowledge(self.path, self.db, event['offer_id'], 'retired', 'fixture reason')

    def send(self, messages):
        self.sent.append(copy.deepcopy(messages))
        return 'fixture GM response'

    def dispatch(self, **kwargs):
        return creative.dispatch(self.path, self.messages, self.send, **kwargs)

    def test_missed_boundaries_coalesce(self):
        self.provision()
        self.advance(11)
        first = self.offer()
        self.assertIsNotNone(first)
        self.retire(first)
        self.assertIsNone(self.offer())
        self.advance(1)
        second = self.offer()
        self.assertNotEqual(first['offer_id'], second['offer_id'])
        self.retire(second)
        self.advance(3)
        self.assertIsNone(self.offer())
        with sqlite3.connect(self.db) as db:
            self.assertEqual(db.execute('SELECT boundary FROM offers ORDER BY boundary').fetchall(), [(11,), (12,)])

    def test_on_demand_serves_interval_not_next_interval(self):
        self.provision()
        self.advance(3)
        self.retire(self.offer('request'))
        self.advance(1)
        self.assertIsNotNone(self.offer())
        self.retire(self.offer())
        self.advance(2)
        self.retire(self.offer('request'))
        self.advance(1)
        self.assertIsNone(self.offer())
        self.advance(1)
        self.assertIsNotNone(self.offer())

    def test_focused_miss_and_legacy_null_slot(self):
        self.provision()
        self.advance(5)
        self.assertIsNone(self.offer('request', actor='absent'))
        with sqlite3.connect(self.db) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM offers').fetchone()[0], 0)
            db.execute("INSERT INTO offers(boundary,id,trigger) VALUES (5,'old-null','request')")
        actual = self.offer()
        self.assertEqual(actual['offer_id'], 'old-null')
        self.assertEqual(actual, self.offer('request'))
        self.retire(actual)
        self.assertIsNone(self.offer())

    def test_empty_pool_due_recovers_when_eligibility_returns(self):
        self.review = {'pc': [], 'a': []}
        self.provision()
        self.advance(4)
        self.assertIsNone(self.offer())
        self.review = {'pc': IDS, 'a': IDS}
        self.advance(1)
        self.assertIsNotNone(self.offer())

    def test_dispatch_inserts_selected_only_and_keeps_baseline(self):
        self.provision()
        self.advance(5)
        before = copy.deepcopy(self.messages)
        result = self.dispatch(policy='combined', sidecar=self.db)
        self.assertEqual(result['response'], 'fixture GM response')
        self.assertEqual(self.messages, before)
        self.assertEqual(len(self.sent[0]), 3)
        self.assertEqual(self.sent[0][0], before[0])
        self.assertEqual(self.sent[0][2], before[1])
        event = self.offer('request')
        content = self.sent[0][1]['content']
        self.assertIn(creative.GENERATE_BEFORE_FIT, content)
        self.assertIn(event['event'], content)
        self.assertNotIn(result['offer_id'], content)
        self.assertNotIn(str(self.db), content)
        self.assertEqual(sum(f'Event {i}.' in content for i in IDS), 1)
        self.assertEqual(result['offer_id'], event['offer_id'])
        self.assertEqual(result, self.dispatch(policy='combined', sidecar=self.db))
        self.assertEqual(self.sent[0], self.sent[1])
        self.retire(event)
        self.advance(1)
        self.assertIsNone(self.dispatch(policy='combined', sidecar=self.db)['offer_id'])
        self.assertNotIn(event['event'], self.sent[-1][1]['content'])

    def test_transport_failure_retry_and_terminal(self):
        self.provision()
        self.advance(4)
        def fail(messages):
            self.sent.append(copy.deepcopy(messages))
            raise OSError('fixture transport unavailable')
        with self.assertRaises(OSError):
            creative.dispatch(self.path, self.messages, fail, sidecar=self.db)
        result = self.dispatch(sidecar=self.db)
        self.assertEqual(self.sent[0], self.sent[1])
        self.assertEqual(result['offer_id'], self.offer()['offer_id'])
        self.state['ending'] = {'reason': 'departure'}
        self.assertIsNone(self.dispatch(sidecar=self.db))
        self.assertEqual(len(self.sent), 2)

    def test_ineligible_pending_blocks_dispatch_until_review(self):
        self.provision()
        event = self.offer("request", actor="a")
        self.review = {"pc": IDS, "a": []}
        self.advance(4)
        with self.assertRaisesRegex(ValueError, "pending dramatic offer"):
            self.dispatch(sidecar=self.db)
        self.assertEqual(self.sent, [])
        self.retire(event)
        self.assertIsNotNone(self.dispatch(sidecar=self.db)["offer_id"])

    def test_ordinary_and_missing_sidecar(self):
        result = self.dispatch()
        self.assertIsNone(result['offer_id'])
        self.assertEqual(self.sent, [self.messages])
        self.assertFalse(self.db.exists())
        with self.assertRaises(sqlite3.OperationalError):
            self.dispatch(sidecar=self.db)
        self.assertEqual(len(self.sent), 1)


if __name__ == '__main__':
    unittest.main()

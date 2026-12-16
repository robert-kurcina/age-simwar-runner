"""Creative contribution composition with real SQLite and mock native snapshot."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

from age_runtime.mythos import creative_exchange as creative, dramatic_control as control, mythos

TABLE = '\n'.join(f'| U{i:02d} | H01.01 | local scope | danger | Event U{i:02d}. |'
                  for i in range(1, 31))
POOL = [f'U{i:02d}' for i in range(1, 31)]


class CreativeExchangeTests(unittest.TestCase):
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
        self.state = {'scenario': 'the-unflooded-dxd-private-pacing', 'source': 'source', 'seed': 31,
                      'history': [], 'dxd': {'memory_edits': []}, 'ending': None,
                      'pacing': {'private': True, 'spotlights': []}, 'npcs': {'a': {}}}
        self.rules = {'crucible_drives': {'a': {}}}
        self.review = {'pc': POOL, 'a': POOL}
        self.snapshot_mock = contexts.enter_context(patch.object(control, '_snapshot', side_effect=self.snapshot))

    def snapshot(self, _path):
        state = copy.deepcopy(self.state)
        return state, self.rules, mythos.digest(state)

    def prepare(self, **kwargs):
        return creative.prepare(self.path, **kwargs)

    def provision(self):
        self.assertEqual(control.provision(self.path, self.db, self.review), {})

    def advance(self, count):
        for _ in range(count):
            self.state['pacing']['spotlights'].append({'status': 'completed'})
            self.state['history'].append({'narrative': {'kind': 'complete'}})
        control.synchronize(self.path, self.db, self.review)

    def test_cli_exposes_existing_imperative_policy(self):
        mythos.start("boothbay-expanded", self.path, 43)
        before = self.path.read_bytes()
        proc = subprocess.run([sys.executable, "-m", "age_runtime.mythos.game", "creative-exchange",
                               str(self.path), "--policy", "imperative"], capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(proc.stdout), {"preface": creative.IMPERATIVE, "provocation": None})
        self.assertEqual(self.path.read_bytes(), before)

    def test_independent_treatments_and_frozen_control(self):
        self.assertEqual(self.prepare(), {'preface': None, 'provocation': None})
        audacity = self.prepare(policy='audacity')
        self.assertEqual(audacity['preface'], creative._audacity())
        self.assertNotIn(creative.GENERATE_BEFORE_FIT, audacity['preface'])
        fit = self.prepare(policy='generate-before-fit')
        self.assertEqual(fit, {'preface': creative.GENERATE_BEFORE_FIT, 'provocation': None})
        both = self.prepare(policy='combined')
        self.assertEqual(both['preface'], creative._audacity() + '\n\n' + creative.GENERATE_BEFORE_FIT)
        self.assertEqual(both, self.prepare(policy='combined'))
        self.assertFalse(self.db.exists())

    def test_direct_imperative_replaces_other_prefaces(self):
        expected = {'preface': creative.IMPERATIVE, 'provocation': None}
        self.assertEqual(self.prepare(policy='imperative'), expected)
        self.assertEqual(self.prepare(policy='imperative'), expected)
        self.assertNotIn(creative.GENERATE_BEFORE_FIT, creative.IMPERATIVE)
        self.assertNotIn(creative._audacity(), creative.IMPERATIVE)
        self.assertIn("actual physical harm, potentially lethal jeopardy", creative.IMPERATIVE)
        self.assertIn("Social or financial loss does not fulfill physical or lethal objectives", creative.IMPERATIVE)
        self.assertFalse(self.db.exists())
        self.state['ending'] = {'reason': 'departure'}
        self.assertIsNone(self.prepare(policy='imperative'))

    def test_periodic_delivery_and_retry_single_verified_snapshot(self):
        self.provision()
        self.assertIsNone(self.prepare(sidecar=self.db)['provocation'])
        self.advance(4)
        self.snapshot_mock.reset_mock()
        event = self.prepare(sidecar=self.db, policy='generate-before-fit')
        self.assertEqual(self.snapshot_mock.call_count, 1)
        self.assertEqual(event['preface'], creative.GENERATE_BEFORE_FIT + '\n\n' + creative.EVENT_DIRECTION)
        self.assertEqual(set(event['provocation']), {'actor', 'offer_id', 'event', 'scope'})
        self.assertEqual(event, self.prepare(sidecar=self.db, policy='generate-before-fit'))
        self.advance(1)
        self.assertEqual(event, self.prepare(sidecar=self.db, policy='generate-before-fit'))

    def test_event_only_and_settlement(self):
        self.provision()
        result = self.prepare(sidecar=self.db, trigger='actor-relevant', actor='a')
        self.assertEqual(result['preface'], creative.EVENT_DIRECTION)
        self.assertEqual(result['provocation']['actor'], 'a')
        token = result['provocation']['offer_id']
        control.acknowledge(self.path, self.db, token, 'retired', 'fixture incompatibility')
        self.assertEqual(self.prepare(sidecar=self.db, trigger='request'),
                         {'preface': None, 'provocation': None})

    def test_stale_and_terminal(self):
        self.provision()
        self.state['history'].append({'narrative': {'kind': 'complete'}})
        with self.assertRaises(ValueError):
            self.prepare(sidecar=self.db, trigger='request')
        self.state['ending'] = {'reason': 'departure'}
        self.assertIsNone(self.prepare(sidecar=self.db, policy='combined', trigger='request'))

    def test_invalid_inputs_do_not_draw(self):
        self.provision()
        for kwargs in ({'policy': 'unknown'}, {'trigger': 'unknown'}, {'actor': 'pc'}):
            with self.assertRaises(ValueError):
                self.prepare(**kwargs)
        original = creative.DIRECTIVE
        with patch.object(creative, 'DIRECTIVE', self.path):
            with self.assertRaises(OSError):
                self.prepare(sidecar=self.db, policy='audacity', trigger='request')
        self.assertEqual(creative.DIRECTIVE, original)
        self.assertIsNotNone(self.prepare(sidecar=self.db, trigger='request')['provocation'])


if __name__ == '__main__':
    unittest.main()

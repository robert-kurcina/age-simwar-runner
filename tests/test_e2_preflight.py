import argparse
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from io import BytesIO

spec = importlib.util.spec_from_file_location('run_e2', Path(__file__).resolve().parents[1] / 'tools' / 'run_e2.py')
e2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(e2)


class E2PreflightTests(unittest.TestCase):
    def setUp(self):
        self.model = 'local-model'
        self.base = 'http://127.0.0.1:1234/v1'
        self.instance = {'id': self.model, 'engine': 'llama.cpp',
                         'config': {'context_length': 32768, 'parallel': 1}}
        self.native = {'models': [{'type': 'llm', 'key': self.model,
                       'max_context_length': 262144, 'loaded_instances': [self.instance]}]}
        self.compatible = {'data': [{'id': self.model}]}

    def test_real_loaded_capacity_not_catalog(self):
        self.instance['config']['context_length'] = 8192
        with patch.object(e2, 'get_json', return_value=self.native):
            with self.assertRaisesRegex(ValueError, 'below required 32768'):
                e2.preflight(None, self.base, self.model, 4096, 30)

    def test_missing_and_ambiguous_loaded_model(self):
        for instances in ([], [self.instance, self.instance]):
            self.native['models'][0]['loaded_instances'] = instances
            with patch.object(e2, 'get_json', return_value=self.native):
                with self.assertRaisesRegex(ValueError, 'exactly one loaded'):
                    e2.preflight(None, self.base, self.model, 4096, 30)

    def test_success_and_additional_output_budget(self):
        with patch.object(e2, 'get_json', side_effect=[self.native, self.compatible]):
            state = e2.preflight(None, self.base, self.model, 4096, 30)
        self.assertEqual(state['config']['context_length'], 32768)
        with patch.object(e2, 'get_json', return_value=self.native):
            with self.assertRaisesRegex(ValueError, 'below required 36864'):
                e2.preflight(None, self.base, self.model, 8192, 30)

    def test_response_checks(self):
        raw = {'model': self.model, 'choices': [{'finish_reason': 'stop',
               'message': {'content': 'A creative proposal.'}}],
               'usage': {'prompt_tokens': 12000, 'completion_tokens': 1000, 'total_tokens': 13000}}
        self.assertEqual(e2.validate_response(raw, self.model, 32768, 4096), 'A creative proposal.')
        raw['choices'][0]['finish_reason'] = 'length'
        with self.assertRaisesRegex(ValueError, 'incomplete'):
            e2.validate_response(raw, self.model, 32768, 4096)
        raw['choices'][0]['finish_reason'] = 'stop'
        raw['usage'] = {'prompt_tokens': 30000, 'completion_tokens': 2768, 'total_tokens': 32768}
        with self.assertRaisesRegex(ValueError, 'capacity'):
            e2.validate_response(raw, self.model, 32768, 4096)

    def test_run_refuses_before_output_or_post(self):
        with tempfile.TemporaryDirectory() as d:
            args = argparse.Namespace(base_url=self.base, model=self.model, input_dir=d,
                output=str(Path(d) / 'result'), temperature=.7, max_tokens=4096,
                timeout=30, seed=None, context_note='')
            messages = [{'role': role, 'content': 'test'} for role in ('system', 'system', 'system', 'user')]
            with patch.object(e2, 'load_jobs', return_value=[{'id': 'a'*12, 'messages': messages}]), \
                 patch.object(e2, 'build_opener') as opener, \
                 patch.object(e2, 'preflight', side_effect=ValueError('insufficient context')):
                with self.assertRaisesRegex(ValueError, 'insufficient context'):
                    e2.run(args)
                opener.return_value.open.assert_not_called()
            self.assertFalse(Path(args.output).exists())

    def test_http_error_recorded_and_batch_stops(self):
        with tempfile.TemporaryDirectory() as d:
            args = argparse.Namespace(base_url=self.base, model=self.model, input_dir=d,
                output=str(Path(d) / 'result'), temperature=.7, max_tokens=4096,
                timeout=30, seed=None, context_note='')
            messages = [{'role': role, 'content': 'test'} for role in ('system', 'system', 'system', 'user')]
            jobs = [{'id': k*12, 'messages': messages} for k in ('a', 'b')]
            loaded = {'config': {'context_length': 32768, 'parallel': 1}}
            with patch.object(e2, 'load_jobs', return_value=jobs), \
                 patch.object(e2, 'build_opener') as opener, \
                 patch.object(e2, 'preflight', return_value=loaded):
                opener.return_value.open.side_effect = HTTPError(self.base, 400, 'Bad Request', {}, BytesIO(b'context error'))
                self.assertEqual(e2.run(args), 1)
                self.assertEqual(opener.return_value.open.call_count, 1)
            out = Path(args.output)
            self.assertEqual(json.loads((out / ('a'*12 + '.json')).read_text())['http_error_body'], 'context error')
            self.assertFalse(json.loads((out / 'summary.json').read_text())['complete'])

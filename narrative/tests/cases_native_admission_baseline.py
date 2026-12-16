"""G3: prospective native readiness, pinned admission and legacy isolation."""
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from age_runtime.mythos import admission, mythos, pattern_admission
from tests.test_last_dry_road_native_physical import crossing, local_fact
from tests.test_portable_physical_profiles import PROFILES

ROOT = Path(__file__).resolve().parents[2]
BASE = 'ram-island-revised-s24-dxd-cumulative'


class NativeAdmissionBaselineTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / 'admitted'
        env = patch.dict(os.environ, {'AGE_ADMITTED_SCENARIOS': str(self.root)})
        env.start()
        self.addCleanup(env.stop)
        self.candidate = {'version': 2, 'base': BASE,
                          'opening': 'The keeper hears water beating against the landing.'}

    def generated(self):
        result = json.loads((ROOT / 'narrative/candidates/phase-iii-cargo-platform.json').read_text())
        result.update(version=2, base=BASE)
        return result

    def test_each_current_adventure_pins_native_rules(self):
        bases = [('boothbay-integrated-s36-dxd-fear', 14, 12),
                 ('last-dry-road-s24-dxd-cumulative', 14, 12)]
        bases.extend((legacy + '-dxd-cumulative', hp, bp) for legacy, hp, bp, _, _ in PROFILES)
        for base, hp, bp in bases:
            with self.subTest(base=base):
                candidate = dict(self.candidate, base=base)
                sid = admission.admit(candidate)
                self.assertEqual(sid, admission.admit(candidate))
                package = json.loads(admission.path_for(sid).read_text())
                self.assertEqual(package['capability_contract'], admission.NATIVE_CONTRACT)
                self.assertEqual(package['version'], 2)
                story, rules = mythos._load_catalog(base)
                self.assertEqual(package['base_source'], mythos.digest([story, rules]))
                rules['opening'] = candidate['opening']
                self.assertEqual(admission.load(sid), (story, rules))
                with patch.object(mythos, '_load_catalog', side_effect=AssertionError('catalog drift')):
                    state = mythos.initial(sid, 42)
                    self.assertEqual(state['dxd']['hitpoints']['capacity'], hp)
                    self.assertEqual(state['dxd']['injury']['capacity'], bp)
                    self.assertEqual(state['dxd']['injury']['accounting'], 'cumulative_v1')
                    mythos.verify(state)
                    result = mythos.narrative_step(local_fact(sid, 42), crossing())
                    self.assertTrue(result['last_result']['success'])
                    self.assertNotIn('fall', result['last_result'])
                    mythos.verify(result)

    def test_legacy_candidate_identity_and_package_read(self):
        candidate = dict(self.candidate, version=1, base='ram-island-revised')
        story, rules = mythos._load_catalog(candidate['base'])
        source = mythos.digest([story, rules])
        rules['opening'] = candidate['opening']
        expected = {'version': 1, 'base': candidate['base'], 'base_source': source,
                    'story': story, 'rules': rules}
        sid = admission.admit(candidate)
        self.assertEqual(sid, admission.identity(expected))
        self.assertEqual(json.loads(admission.path_for(sid).read_text()), expected)
        state = mythos.initial(sid, 42)
        self.assertNotIn('injury', state['dxd'])
        mythos.verify(state)
        generated = dict(self.generated(), version=1, base='ram-island-revised')
        with patch.object(admission, 'engine_source', return_value='historical-fixture-fingerprint'):
            old_id = admission.admit(generated)
        with patch.object(admission, 'engine_source', side_effect=AssertionError('must not rebind')):
            mythos.verify(mythos.initial(old_id, 42))

    def test_invalid_and_unready_candidates_do_not_write(self):
        for base in ('ram-island-revised', 'castine-revised-s24', 'last-dry-road-relief-s24',
                     'boothbay-integrated', 'seal-beneath-city-s24'):
            with self.subTest(base=base), self.assertRaisesRegex(ValueError, 'baseline not ready'):
                admission.admit(dict(self.candidate, base=base))
        for extra in ({'rules': {}}, {'capability_contract': admission.NATIVE_CONTRACT},
                      {'bodypoint_adjustment': 0}, {'version': True}, {'version': 3}):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                admission.admit(dict(self.candidate, **extra))
        story, original = mythos._load_catalog(BASE)
        for value in (None, True, '0', 0.5):
            rules = copy.deepcopy(original)
            rules['dxd']['body_profiles']['pc']['bodypoint_adjustment'] = value
            with patch.object(mythos, '_load_catalog', return_value=(story, rules)):
                with self.assertRaisesRegex(ValueError, 'bodypoint_adjustment'):
                    admission.admit(self.candidate)
        rules = copy.deepcopy(original)
        rules['native_injury'] = False
        with patch.object(mythos, '_load_catalog', return_value=(story, rules)):
            with self.assertRaisesRegex(ValueError, 'native_injury'):
                admission.admit(self.candidate)
        self.assertFalse(self.root.exists())

    def test_generated_content_and_native_consequence(self):
        candidate = self.generated()
        sid = admission.admit(candidate)
        package = json.loads(admission.path_for(sid).read_text())
        self.assertEqual(admission.admit(candidate), sid)
        self.assertEqual(package['generation'], candidate['generation'])
        self.assertEqual(package['engine_source'], admission.engine_source())
        with patch.object(mythos, '_load_catalog', side_effect=AssertionError('catalog drift')):
            state = mythos.initial(sid, 42)
            state = mythos.step(state, 'wait:10')
            state = mythos.step(state, 'gen_inspect_platform')
            self.assertIn('gen_strain_seen', state['flags'])
            state = mythos.establish_step(state, {'gm_fact': {
                'id': 'fact:local_impact', 'location': state['location'], 'known_by': ['pc'],
                'description': 'A local impact.', 'basis': 'Controlled admission regression'}})
            state = mythos.narrative_step(state, {'kind': 'native_adjudication',
                'fact': 'fact:local_impact', 'basis': 'Controlled fall', 'stakes': 'Physical consequence',
                'seconds': 1, 'resolution': 'certain', 'exposure': {'fall': crossing()['on_failure']['fall']}})
            self.assertGreater(state['last_result']['fall']['bodypoint_loss'], 0)
            self.assertGreater(state['dxd']['injury']['injury'], 0)
            mythos.verify(state)
        code = ("import sys; from age_runtime.mythos import mythos; "
                "mythos._load_catalog=lambda *a: (_ for _ in ()).throw(AssertionError('catalog drift')); "
                "mythos.verify(mythos.initial(sys.argv[1],42))")
        subprocess.run([sys.executable, '-c', code, sid], cwd=ROOT, check=True)

    def test_post_compilation_gate(self):
        compiler = pattern_admission.compile_generation
        def stripped(base, generation):
            rules = compiler(base, generation)
            rules.pop('injury_accounting')
            return rules
        with patch.object(pattern_admission, 'compile_generation', side_effect=stripped):
            with self.assertRaisesRegex(ValueError, 'cumulative_v1'):
                admission.admit(self.generated())
        self.assertFalse(self.root.exists())

    def test_readiness_and_package_identity(self):
        report = {item['base']: item for item in admission.ready_bases()}
        self.assertTrue(report[BASE]['ready'])
        self.assertTrue(report[BASE]['bounded_generation'])
        self.assertFalse(report['ram-island-revised']['ready'])
        self.assertIn('bodypoint_adjustment', report['ram-island-revised']['reason'])
        self.assertFalse(report['seal-beneath-city-s24-dxd-cumulative']['bounded_generation'])
        self.assertFalse(self.root.exists())
        sid = admission.admit(self.candidate)
        package = json.loads(admission.path_for(sid).read_text())
        for field, value in (('capability_contract', 'unknown'), ('version', True)):
            invalid = dict(package, **{field: value})
            invalid_id = admission.identity(invalid)
            admission.path_for(invalid_id).write_bytes(admission.canonical(invalid))
            with self.assertRaisesRegex(ValueError, 'identity mismatch'):
                admission.load(invalid_id)

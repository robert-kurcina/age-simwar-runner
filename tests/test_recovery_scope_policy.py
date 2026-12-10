"""Prospective clarification changes only the nonterminal Narrative GM constraint."""
import copy
import tempfile
import unittest
from unittest.mock import patch

from age_runtime.core import opportunity_latitude as latitude
from age_runtime.mythos import admission, mythos, projections


class RecoveryScopeTests(unittest.TestCase):
    def test_admission_and_projection(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict('os.environ', {'AGE_ADMITTED_SCENARIOS': directory}):
            base = 'those-we-trust-dxd-trial'
            candidate = {'version': 2, 'base': base, 'opening': 'A fresh Adventure.'}
            old = mythos.initial(admission.admit(candidate), 11)
            new = mythos.initial(admission.admit(dict(candidate, recovery_scope_policy='independent_encounters_v1')), 11)
            for state in (old, new):
                mythos.verify(state)
            self.assertNotEqual(old['source'], new['source'])
            _, rules = mythos.effective_source(new)
            before = copy.deepcopy(new)
            for compact in (False, True):
                original = mythos.gm_context(old, compact=compact)['referee']['opportunity_policy']
                revised = mythos.gm_context(new, compact=compact)['referee']['opportunity_policy']
                self.assertEqual(original, projections.narrative_opportunity_policy(new))
                self.assertEqual(original['constraints'][:-1], revised['constraints'][:-1])
                self.assertIn('introduce new independent encounters', revised['constraints'][-1])
                restored = copy.deepcopy(revised)
                restored['constraints'][-1] = original['constraints'][-1]
                self.assertEqual(restored, original)
            self.assertEqual(new, before)
            self.assertEqual(mythos.view(old)['choices'], mythos.view(new)['choices'])
            self.assertNotIn('opportunity_policy', mythos.view(new))
            ended = dict(new, ending={'reason': 'limit'})
            self.assertEqual(projections.narrative_opportunity_policy(ended, rules),
                             projections.narrative_opportunity_policy(ended))
            self.assertNotIn('introduce new independent encounters', str(latitude.policy()))
            for value in (True, None, 'unknown'):
                with self.assertRaisesRegex(ValueError, 'invalid reviewed recovery scope activation'):
                    admission.admit(dict(candidate, recovery_scope_policy=value))
            with self.assertRaisesRegex(ValueError, 'invalid reviewed recovery scope activation'):
                admission.admit(dict(candidate, version=1, recovery_scope_policy='independent_encounters_v1'))
            story, rules = mythos.effective_source(new)
            with self.assertRaisesRegex(ValueError, 'invalid reviewed recovery scope policy'):
                mythos._initial(new['scenario'], 11, story, dict(rules, recovery_scope_policy='unknown'))

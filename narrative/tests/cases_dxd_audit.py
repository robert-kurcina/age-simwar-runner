import tempfile
import unittest
from pathlib import Path
from age_runtime.mythos import dxd_audit as audit

PINS = {'core': 'a' * 40, 'scenario': 'b' * 40}


def plan(identity='t1', mode='test'):
    return dict(kind='plan', case_id=identity, exchange='S1', actors=['pc'],
                source='core', anchor='Book II: Tests', family='test', procedure='Engineer',
                mode=mode, inputs={'base_dice': 2, 'attribute_dm': 2, 'skill_dm': 2,
                                   'tn': 13, 'effective_tn': 13}, stakes='Reach shelter')


def result(identity='t1'):
    return dict(kind='result', case_id=identity, status='resolved', dice=[2, 3],
                result={'score': 9, 'margin': -4}, state_delta={}, evidence='dice:1')


def opportunity(identity, **changes):
    return dict(id=identity, family='test', stratum='opening', source='core', anchor='Book II: Tests',
                evidence=['transcript:S1'], basis='Reviewer judgment', applicability='required',
                invocation='correct', execution='correct', continuity='correct') | changes


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'journal.jsonl'
        audit.initialize(self.path, session='trial', sources=PINS, options={})

    def test_append_only_and_pending(self):
        audit.append(self.path, plan())
        self.assertEqual(audit.journal_status(self.path), {'planned': 1, 'recorded': 0, 'pending': ['t1']})
        prefix = self.path.read_bytes()
        audit.append(self.path, result())
        self.assertTrue(self.path.read_bytes().startswith(prefix))
        self.assertEqual(audit.journal_status(self.path)['pending'], [])
        for row in (plan(), result(), result('missing')):
            with self.assertRaises(ValueError):
                audit.append(self.path, row)
        with self.assertRaises(FileExistsError):
            audit.initialize(self.path, session='trial', sources=PINS, options={})

    def test_pinned_source_and_dice(self):
        with self.assertRaises(ValueError):
            audit.append(self.path, plan() | {'source': 'unreviewed'})
        audit.append(self.path, plan())
        incomplete = result()
        incomplete.pop('dice')
        with self.assertRaises(ValueError):
            audit.append(self.path, incomplete)
        audit.append(self.path, incomplete | {'status': 'interrupted', 'result': {'reason': 'scene ended'}})
        audit.append(self.path, plan('c', 'certain'))
        with self.assertRaises(ValueError):
            audit.append(self.path, result('c'))
        audit.append(self.path, {**incomplete, 'case_id': 'c', 'status': 'resolved'})

    def test_incomplete_tail_rejected(self):
        with self.path.open('a') as out:
            out.write('{"kind": "plan"')
        before = self.path.read_bytes()
        with self.assertRaises(ValueError):
            audit.append(self.path, plan())
        self.assertEqual(self.path.read_bytes(), before)

    def test_metrics_include_omissions_and_unresolved(self):
        rows = [opportunity('a'), opportunity('b', correction='caught before commitment'),
                opportunity('c', invocation='omitted', execution='not_applicable', continuity='error'),
                opportunity('d', execution='error'),
                opportunity('e', invocation='unsupported', execution='not_applicable', continuity='unknown'),
                opportunity('f', invocation='unknown', execution='unknown', continuity='unknown'),
                opportunity('g', applicability='unknown', invocation='unknown', execution='unknown'),
                opportunity('h', applicability='discretionary', invocation='not_applicable', execution='not_applicable'),
                opportunity('i', invocation='wrong', family='physical', stratum='late', cascade_of='c')]
        r = audit.report(sources=PINS, opportunities=rows)
        m = r['overall']
        self.assertEqual(m['invocation_coverage'], [3, 7])
        self.assertEqual(m['execution_fidelity'], [3, 4])
        self.assertEqual(m['end_to_end_fidelity'], [2, 7])
        self.assertEqual(m['corrected'], ['b'])
        self.assertEqual(m['escaped_errors'], ['c', 'd', 'i'])
        self.assertEqual(m['unsupported'], ['e'])
        self.assertEqual(m['unresolved_required'], ['f'])
        self.assertEqual(m['unknown_applicability'], ['g'])
        self.assertEqual(r['by_family']['physical']['end_to_end_fidelity'], [0, 1])
        self.assertEqual(r['by_stratum']['late']['execution_fidelity'], [1, 1])

    def test_no_opportunities_and_invalid_assessments(self):
        self.assertEqual(audit.report(sources=PINS, opportunities=[])['overall']['end_to_end_fidelity'], [0, 0])
        for rows in ([opportunity('x', invocation='omitted')], [opportunity('x', source='unreviewed')],
                     [opportunity('x'), opportunity('x')], [opportunity('x', cascade_of='missing')]):
            with self.assertRaises(ValueError):
                audit.report(sources=PINS, opportunities=rows)
        with self.assertRaises(ValueError):
            audit.report(sources={'core': 'main'}, opportunities=[])


if __name__ == '__main__':
    unittest.main()

import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from age_runtime.mythos import admission, mythos
from datetime import datetime, timedelta


class PlayerInspirationTests(unittest.TestCase):
    BASE = 'those-we-trust-dxd-trial'

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        import os
        env = patch.dict(os.environ, {'AGE_ADMITTED_SCENARIOS': self.temp.name})
        env.start()
        self.addCleanup(env.stop)
        self.sid = self.admit(True)

    def admit(self, prior):
        result = admission.admit({'version': 2, 'base': self.BASE, 'opening': 'A new adventure.',
                                  'player_inspiration': {'created_before_session': prior}})
        return result

    def fact(self, state, name='hazard'):
        return mythos.establish_step(state, {'gm_fact': {'id': 'fact:' + name, 'location': state['location'],
            'description': 'A damaged loading platform threatens collapse.', 'basis': 'Controlled novel hazard fixture', 'known_by': ['pc']}})

    def request(self, name='hazard', tn=16):
        return {'kind': 'native_adjudication', 'fact': 'fact:' + name, 'basis': 'Approved intervention',
            'stakes': 'Failure causes Injury.', 'seconds': 1, 'resolution': 'test',
            'test': {'attribute': 'INT', 'tn': tn, 'significance': 'critical', 'decision': True},
            'dice': {'favor': 1, 'drama': 0}, 'on_failure': {'injury': 2}, 'activity_receipt': 'v1'}

    def decision(self, accept=True):
        return {'kind': 'resolve_inspiration', 'accepted': accept,
                **({'memory': 'My old foreman taught me to relieve the pressure first.', 'basis': 'Relevant mechanical load lesson.'} if accept else {})}

    def find_pending(self, target):
        for seed in range(80):
            initial = self.fact(mythos.initial(self.sid, seed))
            initial = mythos.narrative_step(initial, {"kind": "open", "id": "hazard", "label": "Intervention"})
            pending = mythos.narrative_step(initial, self.request())
            if not pending.get('pending_inspiration'):
                continue
            finished = mythos.narrative_step(pending, self.decision())
            if finished['last_result']['success'] == target:
                return initial, pending, finished
        self.fail('No desired deterministic result')

    def test_pass_fail_decline_replay_and_guards(self):
        for outcome in (True, False):
            with self.subTest(outcome=outcome):
                initial, pending, finished = self.find_pending(outcome)
                before = copy.deepcopy(pending)
                self.assertEqual(pending['dxd']['favor'], initial['dxd']['favor'] - 1)
                self.assertEqual(pending['dxd']['injury'], initial['dxd']['injury'])
                self.assertEqual(pending['dxd']['tests'], initial['dxd']['tests'])
                self.assertEqual(mythos.view(pending)['pending_test']['kind'], 'inspiration')
                self.assertFalse(mythos.view(pending)['choices'])
                self.assertFalse(mythos.view(pending)['drama']['award_candidates'])
                mythos.verify(pending)
                self.assertEqual(finished['time'], pending['time'])
                self.assertEqual(finished['turn'], pending['turn'])
                self.assertEqual(finished['dxd']['favor'], pending['dxd']['favor'])
                self.assertEqual(finished['dxd']['concerns']['weariness'], pending['dxd']['concerns']['weariness'] + 1)
                self.assertEqual(finished['dxd']['injury']['injury'], 0 if outcome else 2)
                self.assertEqual(len(finished['dxd']['tests']), len(initial['dxd']['tests']) + 1)
                receipt = finished['dxd']['tests'][-1]
                self.assertFalse(receipt['initial_result']['passed'])
                self.assertTrue(receipt['inspired'])
                self.assertEqual(receipt['inspiration_retry_inputs']['base'], receipt['inputs'].get('base', 2) + 1)
                self.assertEqual(len(finished['dxd']['inspirations']), 1)
                mythos.verify(finished)
                candidate = mythos.view(finished)['drama']['award_candidates']
                self.assertEqual(candidate[0]['affordances'], ['inspiration'])
                award = {'kind': 'drama_award', 'test': candidate[0]['test'], 'affordance': 'inspiration'}
                awarded = mythos.narrative_step(finished, award)
                self.assertEqual(awarded['dxd']['drama']['available'], 1)
                mythos.verify(awarded)
                with self.assertRaises(ValueError):
                    mythos.narrative_step(awarded, award)
                declined = mythos.narrative_step(pending, self.decision(False))
                self.assertEqual(declined['dxd']['injury']['injury'], 2)
                self.assertEqual(declined['dxd']['inspirations'], [])
                self.assertEqual(declined['dxd']['concerns'], pending['dxd']['concerns'])
                self.assertEqual(declined['dxd']['tests'][-1]['result'], receipt['initial_result'])
                mythos.verify(declined)
                for op in (lambda: mythos.step(pending, 'observe'), lambda: self.fact(pending, 'other'),
                           lambda: mythos.dialogue_step(pending, {}),
                           lambda: mythos.narrative_step(pending, {'kind': 'close_session', 'confirmation': 'end game session'}),
                           lambda: mythos.narrative_step(pending, {'kind': 'resolve_inspiration', 'accepted': True}),
                           lambda: mythos.narrative_step(finished, self.decision())):
                    with self.assertRaises(ValueError):
                        op()
                self.assertEqual(pending, before)

    def test_save_restore_stale_revision_and_later_cue(self):
        _, pending, finished = self.find_pending(True)
        path = Path(self.temp.name) / 'session.json'
        mythos.save(path, pending)
        with self.assertRaisesRegex(ValueError, 'stale session revision'):
            mythos.narrative(path, self.decision(), 'bad')
        result = mythos.narrative(path, self.decision(), mythos.digest(pending))
        self.assertEqual(mythos.read(path), finished)
        self.assertNotIn('pending_test', result)
        state = self.fact(finished, 'later')
        cue = {'id': finished['dxd']['inspirations'][0]['tag'], 'basis': 'Same sort of loaded obstruction.'}
        request = dict(self.request('later', 46), inspiration_cues=[cue])
        later = mythos.narrative_step(state, request)
        self.assertEqual(later['dxd']['tests'][-1]['components']['inspiration'], 1)
        self.assertNotIn('pending_inspiration', later)
        mythos.verify(later)
        request['test']['attribute'] = 'REF'
        with self.assertRaisesRegex(ValueError, 'outside recorded scope'):
            mythos.narrative_step(state, request)
        request['test']['attribute'] = 'INT'
        request['inspiration_cues'] = [cue, cue]
        with self.assertRaises(ValueError):
            mythos.narrative_step(state, request)

    def test_creation_session_and_success(self):
        for sid in (self.sid, self.admit(False)):
            state = self.fact(mythos.initial(sid, 1))
            success = mythos.narrative_step(state, self.request(tn=1))
            self.assertTrue(success['last_result']['success'])
            self.assertNotIn('pending_inspiration', success)
            mythos.verify(success)
            if sid != self.sid:
                failed = mythos.narrative_step(state, self.request(tn=46))
                self.assertNotIn('pending_inspiration', failed)
                self.assertEqual(failed['dxd']['injury']['injury'], 2)
                mythos.verify(failed)

    def test_interruption_and_terminal_resolution(self):
        # A controlled dated event uses actual activity/observation authority.
        story, rules = mythos.load(self.sid)
        rules['events'].append({'id': 'fixture_interrupt',
                                'at': (datetime.fromisoformat(rules['start']) + timedelta(seconds=1)).isoformat(),
                                'observation': 'The platform shifts.', 'interrupt_activity': True})
        with patch.object(mythos, 'load', side_effect=lambda sid: (copy.deepcopy(story), copy.deepcopy(rules))):
            initial = self.fact(mythos.initial(self.sid, 1))
            interrupted = mythos.narrative_step(initial, dict(self.request(tn=46), seconds=2))
            self.assertEqual(interrupted['last_result']['interrupted'], 'event')
            self.assertEqual(interrupted['dxd']['tests'], initial['dxd']['tests'])
            self.assertEqual(interrupted['dxd']['favor'], initial['dxd']['favor'])
            self.assertNotIn('pending_inspiration', interrupted)
            self.assertIn('fixture_interrupt', interrupted['events_seen'])
            mythos.verify(interrupted)
        initial = self.fact(mythos.initial(self.sid, 1))
        pool = initial['dxd']['injury']
        request = dict(self.request(tn=46), on_failure={'injury': pool['capacity'] + 2 * pool['size']})
        pending = mythos.narrative_step(initial, request)
        self.assertIsNone(pending['ending'])
        terminal = mythos.narrative_step(pending, self.decision(False))
        self.assertEqual(terminal['ending']['reason'], 'character_death')
        mythos.verify(terminal)


if __name__ == '__main__':
    unittest.main()

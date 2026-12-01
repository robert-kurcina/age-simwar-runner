import json
from pathlib import Path
import unittest

from age_runtime.core import private_play as play, concern_exchange
from age_runtime.core.draft_rehearsal import start_rehearsal
from age_runtime.core.runner import digest
from age_runtime.interfaces.strategic_trial import paired, run_branch


class StrategicTrialTests(unittest.TestCase):
    def setUp(self):
        inventory = Path(__file__).resolve().parents[1] / "scenarios/qualification/inventory.json"
        self.opening = start_rehearsal(inventory, "disputed-succession-synthetic", "council")
        self.prompts = [{"id": "W-test", "text": "An unexpected civic appeal."}]

    def orchestrate(self, session, prompts, model, base):
        packet = concern_exchange.exchange(session, prompts)
        command = {"stage": {"id": "dsc:appeal", "minute": 20160,
            "participant": "council", "requires": [{"key": "public_confidence", "at_least": 0}],
            "updates": {"provincial_cooperation": 2}, "after": []},
            "description": "Civic appeal encourages provincial dialogue.",
            "basis": "Synthetic independent civic initiative.", "concern": "W-test"}
        response = {"packet_id": packet["packet_id"], "assessment": "Test opportunity.",
                    "development": command}
        return {"exchange": packet, "response": response}

    def resolve(self, session, model, base):
        for actor in play.pending_factions(session):
            packet = play.model_packet(session, actor)
            session = play.model_choice(session, actor, {"packet_id": packet["packet_id"], "action": None})
        return play.update(session, turns=1)

    def test_paired_and_declined(self):
        before = digest(self.opening)
        kwargs = dict(model="scripted", max_turns=1, choose_player=lambda *a: None,
                      orchestrate=self.orchestrate, resolve=self.resolve)
        result = paired(self.opening, prompts=self.prompts, approve_concern=lambda r: True, **kwargs)
        self.assertEqual(result["control"]["opening_digest"], before)
        self.assertEqual(result["adaptive"]["opening_digest"], before)
        self.assertEqual(result["control"]["final_checkpoint"]["state"]["values"]["provincial_cooperation"], 3)
        self.assertEqual(result["adaptive"]["final_checkpoint"]["state"]["values"]["provincial_cooperation"], 5)
        self.assertTrue(result["adaptive"]["turns"][0]["concern"]["admitted"])
        declined = run_branch(self.opening, prompts=self.prompts, approve_concern=lambda r: False, **kwargs)
        self.assertFalse(declined["turns"][0]["concern"]["admitted"])
        self.assertEqual(declined["final_checkpoint"], result["control"]["final_checkpoint"])
        self.assertEqual(digest(self.opening), before)
        play.verify(json.loads(json.dumps(result["adaptive"]["final_checkpoint"])))

    def test_explicit_review_and_failure(self):
        before = digest(self.opening)
        with self.assertRaises(ValueError):
            run_branch(self.opening, model="scripted", prompts=self.prompts, max_turns=1)
        with self.assertRaises(ValueError):
            run_branch(self.opening, model="scripted", max_turns=1,
                       choose_player=lambda *a: None, resolve=lambda s, *a: s)
        self.assertEqual(digest(self.opening), before)

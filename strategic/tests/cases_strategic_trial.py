import json
from pathlib import Path
import unittest

from age_runtime.core import private_play as play, concern_exchange
from age_runtime.core.draft_rehearsal import start_rehearsal
from age_runtime.core.runner import digest
from age_runtime.interfaces.strategic_trial import paired, run_branch


class StrategicTrialTests(unittest.TestCase):
    def setUp(self):
        inventory = Path(__file__).resolve().parents[2] / "strategic/scenarios/qualification/inventory.json"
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

    def test_player_diplomacy_and_combined_consent(self):
        from age_runtime.core import referee_exchange
        command = {"kind": "propose", "id": "trial-conference",
                   "recipient": "assembly", "permission": "conference_access",
                   "due_minute": 100800}
        decision = {"intent": "Prepare the conference", "negotiation": command}
        before = digest(self.opening)

        def choose(session, model, base):
            return decision

        def interpret(session, intent, model, base):
            packet = referee_exchange.exchange(session, intent)
            self.assertEqual(packet["briefing"]["negotiation"]["proposals"][0]["id"],
                             "trial-conference")
            response = {"packet_id": packet["packet_id"], "assessment": "Reserve conference staff.",
                        "risks": ["Independent permission is not assured."],
                        "orders": ["prepare_conference"]}
            return {"exchange": packet, "response": response}

        def resolve(session, model, base):
            for actor in play.pending_factions(session):
                packet = play.model_packet(session, actor)
                proposals = packet["observation"]["negotiation"]["proposals"]
                action = None
                if actor == "assembly" and proposals:
                    action = {"kind": "accept", "id": "trial-conference"}
                session = play.model_choice(session, actor, {
                    "packet_id": packet["packet_id"], "action": action})
            return play.update(session, turns=1)

        def consent(session, decision, review, model, base):
            from age_runtime.interfaces.strategic_trial import player_packet
            packet = player_packet(session)
            self.assertNotIn("assembly_available", packet["reports"])
            self.assertEqual(review["orders"], ["prepare_conference"])
            return {"approved": True, "reason": "Matches the requested staff commitment."}

        options = dict(model="scripted", max_turns=1, choose_player=choose,
                       interpret=interpret, resolve=resolve)
        accepted = run_branch(self.opening, consent=consent, **options)
        result = accepted["final_checkpoint"]["state"]
        self.assertEqual(result["values"]["council_conference"], 3)
        self.assertEqual(result["negotiations"]["trial-conference"]["status"], "active")
        self.assertTrue(accepted["turns"][0]["negotiation_committed"])
        declined = run_branch(self.opening, consent=lambda *a: {
            "approved": False, "reason": "Do not commit staff yet."}, **options)
        self.assertEqual(declined["final_checkpoint"]["state"]["negotiations"], {})
        self.assertEqual(declined["final_checkpoint"]["state"]["values"]["council_conference"], 0)
        self.assertFalse(declined["turns"][0]["negotiation_committed"])
        self.assertEqual(digest(self.opening), before)
        with self.assertRaises(ValueError):
            run_branch(self.opening, consent=lambda *a: {"approved": "yes", "reason": "invalid"}, **options)
        diplomacy = run_branch(self.opening, model="scripted", max_turns=1,
            choose_player=lambda *a: {"intent": None, "negotiation": command}, resolve=resolve)
        self.assertEqual(diplomacy["final_checkpoint"]["state"]["negotiations"]["trial-conference"]["status"], "active")
        self.assertEqual(diplomacy["final_checkpoint"]["state"]["values"]["council_conference"], 0)

    def test_unresolved_combined_intent_and_invalid_authority(self):
        from age_runtime.core import referee_exchange
        command = {"kind": "propose", "id": "trial-conference", "recipient": "assembly",
                   "permission": "conference_access", "due_minute": 100800}
        decision = {"intent": "Do something unsupported", "negotiation": command}
        def unresolved(session, intent, model, base):
            packet = referee_exchange.exchange(session, intent)
            return {"exchange": packet, "response": {"packet_id": packet["packet_id"],
                     "assessment": "Unsupported intent.", "risks": [], "orders": []}}
        result = run_branch(self.opening, model="scripted", max_turns=1,
            choose_player=lambda *a: decision, interpret=unresolved, resolve=self.resolve)
        self.assertFalse(result["turns"][0]["negotiation_committed"])
        self.assertEqual(result["final_checkpoint"]["state"]["negotiations"], {})
        with self.assertRaises(ValueError):
            run_branch(self.opening, model="scripted", max_turns=1,
                choose_player=lambda *a: {"intent": None, "negotiation": {
                    **command, "recipient": "claimant"}}, resolve=self.resolve)

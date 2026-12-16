import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from age_runtime.core import private_play as play, concern_exchange as concerns
from age_runtime.core import referee_exchange as referee
from age_runtime.core.draft_rehearsal import start_rehearsal
from age_runtime.core.runner import digest
from age_runtime.interfaces.local_model import resolve_matrix_local, propose_concern


class ConcernExchangeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        s = json.loads((Path(__file__).resolve().parents[1] /
                        "strategic/scenarios/quarterly-matrix-synthetic.json").read_text())
        self.t = s["turn_minutes"]
        s.update(dynamic_developments=True, dynamic_negotiation=True,
                 strategic_establishment=True)
        s["permission_terms"] = {"access": {"issuer": "patron_b", "grantee": "patron_a",
            "description": "Consult shared corridor records.", "max_due_minute": 5*self.t}}
        (root / "spec.json").write_text(json.dumps({"version": 1,
            "effective_date": "-1524-01-01", "scenario": s, "initial_refs": {}}))
        inventory = root / "inventory.json"
        inventory.write_text(json.dumps({"version": 1, "id": "test-concerns", "title": "Test",
            "groups": [{"id": "opening", "title": "Opening", "status": "provisional",
                "scenarios": [{"id": s["id"], "title": "Synthetic matrix",
                    "status": "draft-unreviewed", "spec": "spec.json",
                    "player_factions": ["patron_a"]}]}]}))
        self.session = start_rehearsal(inventory, s["id"], "patron_a")
        self.prompts = [{"id": "W-034", "text": "Earthquake reveals forgotten infrastructure"}]

    def resolve(self, session, choice=None):
        def infer(current, actor, model, base):
            packet = play.model_inference(current, actor)
            self.assertNotIn("patron_a_free", packet["observation"]["reports"])
            return {"packet_id": packet["packet_id"],
                    "action": choice if actor == "patron_b" else None}
        return resolve_matrix_local(session, "scripted", infer=infer)

    def test_integrated_review_and_later_development(self):
        # A novel initiative uses the existing route capability rather than the
        # exact authored action. Consent to records is a separate exchange.
        packet = referee.exchange(self.session, "Fund a limited access improvement")
        response = {"packet_id": packet["packet_id"], "assessment": "Limited scope.",
            "risks": [], "orders": [{"intervention": {
                "id": "limited-access", "intent": "Limited access improvement",
                "rationale": "Existing route expenditure capability",
                "funding": {"kind": "reserve", "account": "patron_a", "amount": 3},
                "effects": {"transit_access": 1}, "requirements": {}}}]}
        reviewed = referee.review(self.session, packet, response)
        ordered = referee.confirm(self.session, packet, response, reviewed["approval_digest"])
        proposed = play.negotiate(ordered, digest(ordered), {"kind": "propose",
            "id": "records", "recipient": "patron_b", "permission": "access",
            "due_minute": 4*self.t})
        first = self.resolve(proposed, {"kind": "accept", "id": "records"})
        self.assertEqual(first["state"]["values"]["transit_access"], 6)
        self.assertEqual(first["state"]["negotiations"]["records"]["status"], "active")
        first = play.verify(json.loads(json.dumps(first)))
        recalled = referee.exchange(first, "Revisit the earlier improvement", [0])
        self.assertTrue(any("ruling" in r for r in recalled["recalled_orders"]["0"]))
        cp = concerns.exchange(first, self.prompts)
        self.assertIn("patron_b_free", cp["values"])
        command = {"stage": {"id": "dsc:records", "minute": 2*self.t,
            "participant": "patron_a", "requires": [{"key": "transit_access", "at_least": 6}],
            "updates": {"local_autonomy": 2}, "after": []},
            "description": "Newly accessible infrastructure records clarify jurisdiction.",
            "basis": "Existing access enables a synthetic discovery; not a new permission.",
            "concern": "W-034"}
        answer = {"packet_id": cp["packet_id"], "assessment": "Conditional opportunity.",
                  "development": command}
        before = digest(first)
        with patch("age_runtime.interfaces.local_model.complete_json", return_value=answer):
            reviewed = propose_concern(first, self.prompts, "scripted")["review"]
        self.assertEqual(digest(first), before)
        staged = concerns.confirm(first, cp, answer, reviewed["approval_digest"])
        self.assertEqual(staged["state"]["values"], first["state"]["values"])
        self.assertEqual(play.model_packet(first, "patron_b"), play.model_packet(staged, "patron_b"))
        quiet = self.resolve(first)
        result = self.resolve(staged)
        self.assertEqual(quiet["state"]["values"]["local_autonomy"], 5)
        self.assertEqual(result["state"]["values"]["local_autonomy"], 7)
        self.assertEqual(result["state"]["values"]["transit_access"], 6)
        self.assertEqual(result["state"]["values"]["patron_a_free"], quiet["state"]["values"]["patron_a_free"])
        play.verify(json.loads(json.dumps(result)))
        with self.assertRaises(ValueError):
            concerns.confirm(result, cp, answer, reviewed["approval_digest"])

    def test_quiet_invalid_and_sequential_failure_atomicity(self):
        session = self.session
        cp = concerns.exchange(session, self.prompts)
        quiet = {"packet_id": cp["packet_id"], "assessment": "No credible development.",
                 "development": None}
        reviewed = concerns.review(session, cp, quiet)
        self.assertEqual(reviewed["status"], "quiet")
        with self.assertRaises(ValueError):
            concerns.confirm(session, cp, quiet, reviewed["approval_digest"])
        with self.assertRaises(ValueError):
            concerns.review(session, cp, {**quiet, "development": {"concern": "unknown"}})
        before = digest(session)
        seen = []
        def infer(current, actor, model, base):
            seen.append(actor)
            if len(seen) > 1:
                raise ValueError("inference failure")
            p = play.model_packet(current, actor)
            return {"packet_id": p["packet_id"], "action": None}
        with self.assertRaises(ValueError):
            resolve_matrix_local(session, "scripted", infer=infer)
        self.assertGreater(len(seen), 1)
        self.assertEqual(digest(session), before)

    def test_contextual_direction_delivery_and_revision_binding(self):
        before = digest(self.session)
        original = concerns.exchange(self.session, self.prompts)
        cp = concerns.exchange(self.session, self.prompts, contextual_direction=True)
        self.assertNotIn("contextual_direction", original)
        self.assertNotEqual(original["packet_id"], cp["packet_id"])
        self.assertEqual(cp["contextual_direction"]["revision"], digest(self.session["state"]))
        answer = {"packet_id": cp["packet_id"], "assessment": "Quiet is appropriate.",
                  "development": None}
        with patch("age_runtime.interfaces.local_model.complete_json", return_value=answer) as infer:
            result = propose_concern(self.session, self.prompts, "scripted",
                                     contextual_direction=True)
        self.assertIn("contextual_direction", infer.call_args.args[0])
        self.assertIn("Use these private evidence-linked reminders", infer.call_args.args[0])
        self.assertEqual(result["review"]["status"], "quiet")
        self.assertEqual(digest(self.session), before)
        altered = json.loads(json.dumps(cp))
        altered["contextual_direction"]["minute"] += 1
        with self.assertRaises(ValueError):
            concerns.review(self.session, altered, answer)
        self.assertNotIn("contextual_direction", play.model_packet(self.session, "patron_b"))

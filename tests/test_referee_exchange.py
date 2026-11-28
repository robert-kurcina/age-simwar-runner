"""Exercise the referee exchange through real private matrix sessions."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from age_runtime.core import private_play as play, referee_exchange as ref
from age_runtime.core.draft_rehearsal import start_rehearsal
from age_runtime.core.runner import digest, save
from age_runtime.interfaces.local_model import propose_referee


class RefereeExchangeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        scenario = json.loads((Path(__file__).resolve().parents[1] /
                                "scenarios/quarterly-matrix-synthetic.json").read_text())
        (root / "spec.json").write_text(json.dumps({"version": 1,
            "effective_date": "-1524-01-01", "scenario": scenario, "initial_refs": {}}))
        inventory = root / "inventory.json"
        inventory.write_text(json.dumps({"version": 1, "id": "test-matrix", "title": "Test matrix",
            "groups": [{"id": "opening", "title": "Opening", "status": "provisional",
                        "scenarios": [{"id": scenario["id"], "title": "Synthetic matrix",
                            "status": "draft-unreviewed", "spec": "spec.json",
                            "player_factions": ["patron_a"]}]}]}))
        self.session = start_rehearsal(inventory, scenario["id"], "patron_a")
        self.file = root / "session.json"
        self.packet = ref.exchange(self.session, "Improve routes and institutional cohesion")
        self.response = {"packet_id": self.packet["packet_id"], "assessment": "Two separate efforts.",
            "risks": ["Opposition may negate the contribution."],
            "orders": ["patron_a_cohesion", {"intervention": {
                "id": "limited-route", "intent": "Improve routes with limited disruption",
                "rationale": "Use the existing route capability.", "funding": {
                    "kind": "reserve", "account": "patron_a", "amount": 3},
                "effects": {"transit_access": 1}, "requirements": {}}}]}

    def test_review_confirm_resolve_resume(self):
        before = digest(self.session)
        reviewed = ref.review(self.session, self.packet, self.response)
        self.assertEqual(reviewed["costs"]["reserve:patron_a"]["additional_pending"], 6)
        self.assertEqual(digest(self.session), before)
        self.assertNotIn("patron_b_free", self.packet["briefing"]["reports"])
        rival = play.model_packet(self.session, "patron_b")
        staged = ref.confirm(self.session, self.packet, self.response, reviewed["approval_digest"])
        self.assertEqual(staged["state"]["values"], self.session["state"]["values"])
        self.assertEqual(play.model_packet(staged, "patron_b"), rival)
        records = staged["state"]["requests"]
        self.assertEqual(records[0]["ruling"]["assessment"], self.response["assessment"])
        self.assertEqual(records[0]["ruling"]["intent"], self.packet["instruction"])
        self.assertEqual(records[0]["ruling_id"], records[1]["ruling_id"])
        choices = {}
        for actor in play.pending_factions(staged):
            packet = play.model_packet(staged, actor)
            choices[actor] = {"packet_id": packet["packet_id"],
                              "action": "patron_b_routes" if actor == "patron_b" else None}
        final = play.resolve_turn(staged, digest(staged), choices)
        self.assertEqual(final["state"]["values"]["patron_a_free"], 2)
        self.assertEqual(final["state"]["values"]["transit_access"], 4)
        self.assertEqual([r["fulfillment"] for r in final["state"]["requests"][:2]], ["spent", "spent"])
        save(self.file, final)
        self.assertEqual(play.verify(play.read(self.file)), final)
        with self.assertRaises(ValueError):
            ref.confirm(final, self.packet, self.response, reviewed["approval_digest"])

    def test_no_confirmation_for_unresolved_or_altered(self):
        before = digest(self.session)
        unresolved = {**self.response, "orders": []}
        reviewed = ref.review(self.session, self.packet, unresolved)
        self.assertEqual(reviewed["status"], "unresolved")
        with self.assertRaises(ValueError):
            ref.confirm(self.session, self.packet, unresolved, reviewed["approval_digest"])
        reviewed = ref.review(self.session, self.packet, self.response)
        with self.assertRaises(ValueError):
            ref.confirm(self.session, self.packet, {**self.response, "assessment": "Different"},
                        reviewed["approval_digest"])
        for orders in (["patron_b_routes"], ["patron_a_routes", "patron_a_routes"],
                       ["patron_a_routes", "invalid"], [None]):
            with self.assertRaises(ValueError):
                ref.review(self.session, self.packet, {**self.response, "orders": orders})
        self.assertEqual(digest(self.session), before)

    def test_local_model_is_read_only(self):
        before = digest(self.session)
        with patch("age_runtime.interfaces.local_model.complete_json", return_value=self.response):
            result = propose_referee(self.session, self.packet["instruction"], "test-model")
        self.assertEqual(result["review"]["status"], "requires_confirmation")
        self.assertEqual(digest(self.session), before)

    def test_ruling_replay_detects_partial_or_altered_records(self):
        reviewed = ref.review(self.session, self.packet, self.response)
        staged = ref.confirm(self.session, self.packet, self.response, reviewed["approval_digest"])
        altered = copy.deepcopy(staged)
        altered["state"]["requests"][1]["intent"] = "Changed"
        with self.assertRaises(ValueError):
            play.verify(altered)
        altered = copy.deepcopy(staged)
        altered["state"]["requests"].pop()
        with self.assertRaises(ValueError):
            play.verify(altered)

"""Generated synthetic candidate: native regression, not independent model play."""
import json
from pathlib import Path
import unittest

from strategic.runtime import private_play as play, concern_exchange as concerns
from strategic.runtime.draft_rehearsal import start_rehearsal
from strategic.runtime.runner import digest
from strategic.runtime.strategic_configuration_review import audit


class DisputedSuccessionTests(unittest.TestCase):
    def setUp(self):
        inventory = Path(__file__).resolve().parents[2] / "strategic/scenarios/qualification/inventory.json"
        self.session = start_rehearsal(inventory, "disputed-succession-synthetic", "council")
        self.s = self.session["header"]["compiled"]["scenario"]
        self.t = self.s["turn_minutes"]

    def step(self, session, orders=(), choices=None):
        choices = choices or {}
        for action in orders:
            session = play.update(session, request=action)
        for actor in play.pending_factions(session):
            packet = play.model_packet(session, actor)
            session = play.model_choice(session, actor, {
                "packet_id": packet["packet_id"], "action": choices.get(actor)})
        result = play.update(session, turns=1)
        v = result["state"]["values"]
        for account in self.s["reserve_accounts"].values():
            self.assertEqual(sum(v[k] for k in [account["available"],
                account["depleted"], *account["commitments"].values()]), account["capacity"])
        play.verify(json.loads(json.dumps(result)))
        return result

    def opening(self, response):
        session = play.establish_context(self.session, digest(self.session), {"details": [{
            "id": "inc:family_ties", "kind": "setting_detail", "label": "Family ties",
            "description": "Two delegates are cousins who disagree over provincial obligations.",
            "audience": ["council", "assembly"], "basis": "Synthetic contextual relationship."}]})
        session = play.negotiate(session, digest(session), {"kind": "propose", "id": "conference",
            "recipient": "assembly", "permission": "conference_access", "due_minute": 5*self.t})
        return self.step(session, ["prepare_conference", "provincial_liaison"],
            {"assembly": {"kind": response, "id": "conference"}, "treasury": "fund_services"})

    def test_settlement_and_interrupted_commitment(self):
        a = self.opening("accept")
        r = self.opening("reject")
        self.assertEqual(a["state"]["values"]["council_conference"], 3)
        self.assertEqual(a["state"]["values"]["provincial_cooperation"], 5)
        self.assertEqual(a["state"]["values"]["continuity"], 6)
        self.assertEqual(a["state"]["values"]["treasury_funds"], 7)
        self.assertNotIn("inc:family_ties", play.model_packet(a, "claimant")["observation"]["established_context"])
        success = self.step(a, ["complete_conference"], {"claimant": "claimant_compromise"})
        blocked = self.step(r, ["complete_conference"], {"claimant": "claimant_compromise"})
        revoked = self.step(a, ["complete_conference"],
            {"assembly": {"kind": "revoke", "id": "conference"}, "claimant": "claimant_compromise"})
        self.assertEqual(success["state"]["values"]["recognition"], 5)
        self.assertEqual(success["state"]["values"]["provincial_cooperation"], 9)
        self.assertEqual(success["state"]["values"]["council_conference"], 0)
        for branch in (blocked, revoked):
            self.assertEqual(branch["state"]["values"]["recognition"], 2)
            self.assertEqual(branch["state"]["values"]["council_conference"], 3)
            self.assertEqual(play.briefing(branch)["own_requests"][-1]["fulfillment"], "matrix_permission_unmet")
            cancelled = self.step(branch, ["cancel_conference"])
            self.assertEqual(cancelled["state"]["values"]["council_conference"], 0)

    def test_alternative_strategy_and_quiet_vs_wildcard(self):
        # Identical opening resources; no obligatory conference or crisis.
        quiet = self.step(self.session, ["maintain_services", "public_hearings"],
            {"treasury": "fund_services", "claimant": "claimant_petition"})
        v = quiet["state"]["values"]
        self.assertEqual(v["continuity"], 8)
        self.assertEqual(v["recognition"], 2)
        self.assertEqual(v["public_confidence"], 6)
        self.assertEqual(v["council_available"], 2)
        prompts = [{"id": "W-001", "text": "Unexpected reconciliation between rival leaders"}]
        packet = concerns.exchange(quiet, prompts)
        command = {"stage": {"id": "dsc:reconciliation", "minute": 2*self.t,
            "participant": "council", "requires": [{"key": "public_confidence", "at_least": 6}],
            "updates": {"provincial_cooperation": 2}, "after": []},
            "description": "A joint civic appeal opens a new provincial dialogue.",
            "basis": "Synthetic independent initiative encouraged by public confidence; not recognition or consent.",
            "concern": "W-001"}
        response = {"packet_id": packet["packet_id"], "assessment": "A conditional opportunity.",
            "development": command}
        review = concerns.review(quiet, packet, response)
        staged = concerns.confirm(quiet, packet, response, review["approval_digest"])
        result = self.step(staged)
        control = self.step(quiet)
        self.assertEqual(result["state"]["values"]["provincial_cooperation"], 5)
        self.assertEqual(control["state"]["values"]["provincial_cooperation"], 3)
        self.assertEqual(result["state"]["values"]["continuity"], 8)
        self.assertEqual(result["state"]["values"]["treasury_funds"], 7)
        self.assertEqual(result["state"]["negotiations"], {})
        while not play.briefing(result)["complete"]:
            result = self.step(result)
        self.assertEqual(result["state"]["turn"], 6)
        self.assertEqual(result["state"]["values"]["continuity"], 8)
        with self.assertRaises(ValueError):
            concerns.exchange(result, prompts)

    def test_communications_alongside_orders_and_scope(self):
        session = play.communicate(self.session, "council", digest(self.session),
            {"id": "opening-invitation", "recipients": ["assembly"],
             "claim": "Will you convey a private invitation without endorsing either claimant?"})
        packet = play.model_packet(session, "assembly")
        self.assertEqual(packet["observation"]["communications"][0]["id"], "opening-invitation")
        self.assertEqual(play.model_packet(session, "civic")["observation"]["communications"], [])
        response = {"packet_id": packet["packet_id"], "action": "assembly_consultation",
            "communications": [
                {"id": "assembly-answer", "recipients": ["council"],
                 "claim": "We will convey the invitation; no endorsement is offered."},
                {"id": "assembly-invitation", "recipients": ["claimant"],
                 "claim": "The council seeks an unofficial exchange."}]}
        original = digest(session)
        invalid = {**response, "action": "not_an_available_action"}
        with self.assertRaises(ValueError):
            play.model_choice(session, "assembly", invalid)
        self.assertEqual(digest(session), original)
        with self.assertRaises(ValueError):
            play.model_choice(session, "assembly", {**response, "packet_id": "stale"})
        staged = play.model_choice(session, "assembly", response)
        self.assertEqual(staged["state"]["values"], session["state"]["values"])
        self.assertEqual(staged["state"]["negotiations"], {})
        self.assertNotIn("assembly", play.pending_factions(staged))
        self.assertEqual([m["id"] for m in play.model_packet(staged, "claimant")["observation"]["communications"]],
                         ["assembly-invitation"])
        self.assertEqual(play.model_packet(staged, "civic")["observation"]["communications"], [])
        result = self.step(staged)
        restored = play.verify(json.loads(json.dumps(result)))
        self.assertEqual(restored["state"]["values"]["provincial_cooperation"], 5)
        self.assertEqual(restored["state"]["negotiations"], {})
        self.assertEqual([m["id"] for m in play.briefing(restored)["communications"]],
                         ["opening-invitation", "assembly-answer"])
        self.assertEqual(play.model_packet(restored, "civic")["observation"]["communications"], [])

    def test_configuration_review(self):
        review = audit(self.s)
        self.assertEqual(review["actors"], 5)
        self.assertEqual(review["turns"], 6)
        self.assertEqual(review["properties"], 5)
        self.assertEqual(review["actions"], 14)
        self.assertFalse({"goal_outside_bounds", "permission_no_execution_window",
                          "report_beyond_horizon"} & {r["code"] for r in review["findings"]})

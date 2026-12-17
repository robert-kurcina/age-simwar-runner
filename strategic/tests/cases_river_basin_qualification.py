"""Contrasting synthetic scenario; scripted regression, not independent play."""
import json
from pathlib import Path
import unittest

from strategic.runtime import private_play as play, concern_exchange as concerns
from strategic.runtime.draft_rehearsal import start_rehearsal
from strategic.runtime.runner import digest


class RiverBasinQualificationTests(unittest.TestCase):
    def setUp(self):
        inventory = Path(__file__).resolve().parents[2] / "strategic/scenarios/qualification/inventory.json"
        self.session = start_rehearsal(inventory, "river-basin-relief-synthetic", "water_board")
        self.t = self.session["header"]["compiled"]["scenario"]["turn_minutes"]

    def step(self, session, orders=(), clinic=None, cooperative=None):
        for action in orders:
            session = play.update(session, request=action)
        for actor in play.pending_factions(session):
            packet = play.model_packet(session, actor)
            session = play.model_choice(session, actor, {"packet_id": packet["packet_id"],
                "action": clinic if actor == "clinic" else cooperative})
        return play.update(session, turns=1)

    def propose(self, session):
        return play.negotiate(session, digest(session), {"kind": "propose",
            "id": "depot", "recipient": "cooperative", "permission": "transport_access",
            "due_minute": 5*self.t})

    def test_stock_permission_delayed_report_and_compound_pressure(self):
        proposed = self.propose(self.session)
        accepted = self.step(proposed, cooperative={"kind": "accept", "id": "depot"})
        refused = self.step(proposed, cooperative={"kind": "reject", "id": "depot"})
        repaired = self.step(accepted, ["repair"], clinic="treat")
        blocked = self.step(refused, ["repair"], clinic="treat")
        self.assertEqual(repaired["state"]["values"]["water_service"], 7)
        self.assertEqual(blocked["state"]["values"]["water_service"], 4)
        self.assertEqual(repaired["state"]["values"]["repair_supply"], 5)
        self.assertEqual(blocked["state"]["values"]["repair_supply"], 8)
        report = play.model_packet(repaired, "clinic")["observation"]["reports"]["water_service"]
        self.assertEqual(report["status"], "stale")
        self.assertNotIn("repair_supply", play.model_packet(repaired, "clinic")["observation"]["reports"])
        shortlist = [{"id": "qualification-storm", "text": "Independent storm disrupts distribution"}]
        packet = concerns.exchange(repaired, shortlist)
        response = {"packet_id": packet["packet_id"], "assessment": "Independent disruption, conditional exposure.",
            "development": {"stage": {"id": "dsc:distribution", "minute": 3*self.t,
                "participant": "water_board", "requires": [{"key": "public_confidence", "at_most": 5}],
                "updates": {"clinic_readiness": -2}, "after": []},
                "description": "Distribution disruption overloads clinics.",
                "basis": "Synthetic conditional burden after independent storm.",
                "concern": "qualification-storm"}}
        review = concerns.review(repaired, packet, response)
        staged = concerns.confirm(repaired, packet, response, review["approval_digest"])
        exposed = self.step(staged)
        mitigated = self.step(staged, ["public_notice"])
        quiet = self.step(repaired)
        self.assertEqual(exposed["state"]["values"]["clinic_readiness"], 3)
        self.assertEqual(mitigated["state"]["values"]["clinic_readiness"], 5)
        self.assertEqual(quiet["state"]["values"]["clinic_readiness"], 5)
        for branch in (exposed, mitigated, quiet):
            self.assertEqual(branch["state"]["values"]["water_service"], 7)
            play.verify(json.loads(json.dumps(branch)))

    def test_transfer_conserves_materials_and_cannot_fund_same_boundary(self):
        first = self.step(self.session, ["clinic_support"], clinic="treat", cooperative="donate")
        self.assertEqual(first["state"]["values"]["repair_supply"], 8)
        self.assertEqual(first["state"]["values"]["clinic_supply"], 6)
        self.assertEqual(first["state"]["values"]["cooperative_supply"], 3)
        # Two legal orders, evaluated against opening stock, not incoming donation.
        state = self.step(first, ["clinic_support", "public_notice"], cooperative="donate")
        self.assertEqual(state["state"]["values"]["repair_supply"], 7)
        self.assertEqual(state["state"]["values"]["clinic_supply"], 8)
        self.assertEqual(state["state"]["values"]["cooperative_supply"], 1)
        play.verify(state)
        # Opening supply 1 cannot finance a debit of 2 despite incoming 2.
        scenario = self.session["header"]["compiled"]["scenario"]
        self.assertEqual(scenario["stock_actions"]["clinic_support"]["amount"], 2)
        reduced = self.step(self.step(self.propose(self.session), cooperative={"kind": "accept", "id": "depot"}), ["repair", "public_notice"])
        reduced = self.step(reduced, ["repair"])
        self.assertEqual(reduced["state"]["values"]["repair_supply"], 1)
        funded_later = self.step(reduced, ["clinic_support"], cooperative="donate")
        self.assertEqual(funded_later["state"]["values"]["repair_supply"], 3)
        self.assertEqual(funded_later["state"]["values"]["clinic_supply"], 6)

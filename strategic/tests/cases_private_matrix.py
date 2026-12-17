"""Accounted quarterly matrix through the existing private session API and CLI."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from strategic.runtime import private_play as play
from strategic.runtime.draft_rehearsal import start_rehearsal
from strategic.runtime.campaign_discovery import discover
from strategic.runtime.runner import digest, save
from strategic.runtime.player_requests import packet, confirm

ROOT = Path(__file__).resolve().parents[2]


class PrivateMatrixTests(unittest.TestCase):
    def test_complete_matrix_session(self):
        s = json.loads((ROOT / "strategic/scenarios/quarterly-matrix-synthetic.json").read_text())
        s["dependent_events"] = [{"id": "route-pressure", "minute": s["turn_minutes"],
                                  "participant": "patron_a",
                                  "requires": [{"key": "transit_access", "at_least": 7}],
                                  "updates": {"regional_security": -1}}]
        sid = s["id"]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            spec = {"version": 1, "effective_date": "-1524-01-01",
                    "scenario": s, "initial_refs": {}}
            entry = {"id": sid, "title": "Synthetic quarterly matrix",
                     "status": "draft-unreviewed", "spec": "spec.json",
                     "player_factions": ["patron_a", "patron_b"]}
            catalog = {"version": 1, "id": "test-matrix", "title": "Test matrix",
                       "groups": [{"id": "opening", "title": "Opening", "status": "provisional",
                                   "scenarios": [entry]}]}
            (root / "spec.json").write_text(json.dumps(spec))
            inventory = root / "inventory.json"
            inventory.write_text(json.dumps(catalog))
            episode = discover(inventory)["groups"][0]["episodes"][0]
            self.assertEqual(episode["availability"], "available")
            self.assertEqual(episode["turns"], 8)
            self.assertEqual([p["id"] for p in episode["perspectives"]], ["patron_a", "patron_b"])
            with self.assertRaises(ValueError):
                start_rehearsal(inventory, sid, "institution_a")
            alternate = start_rehearsal(inventory, sid, "patron_b")
            self.assertIn("patron_a", play.pending_factions(alternate))
            self.assertNotIn("patron_b", play.pending_factions(alternate))
            results = []
            for active in (False, True):
                session = start_rehearsal(inventory, sid, "patron_a")
                file = root / ("active.json" if active else "restraint.json")
                save(file, session)
                for turn in range(8):
                    session = play.verify(play.read(file))
                    info = play.briefing(session)
                    self.assertEqual(info["matrix"]["remaining_turns"], 8 - turn)
                    self.assertNotIn("campaign_evidence", info)
                    self.assertEqual(info["qualification"], "unreviewed-rehearsal")
                    self.assertNotIn("patron_b_free", info["reports"])
                    self.assertNotIn("patron_b", info["reserve_accounts"])
                    self.assertFalse(info["stock_accounts"])
                    if turn == 1:
                        self.assertEqual(info["matrix"]["recent_developments"][0]["id"], "route-pressure")
                    if turn == 0:
                        exchange = packet(session, "Support routes")
                        response = {"packet_id": exchange["packet_id"], "action": "patron_a_routes"}
                        session = confirm(session, exchange, response, "patron_a_routes")
                    else:
                        session = play.record_decision(session, digest(session), "q" + str(turn),
                                                       "Preserve reserves")
                    before = digest(session)
                    responses = {}
                    for actor in play.pending_factions(session):
                        model = play.model_decision_brief(session, actor)
                        obs = model["packet"]["observation"]
                        self.assertNotIn("patron_a_free", obs["values"])
                        action = next(iter(obs["available_requests"])) if active else None
                        responses[actor] = {"packet_id": model["packet"]["packet_id"], "action": action}
                    with self.assertRaises(ValueError):
                        play.resolve_turn(session, before, {})
                    self.assertEqual(digest(session), before)
                    session = play.resolve_turn(session, before, responses)
                    save(file, session)
                session = play.verify(play.read(file))
                final = play.briefing(session)
                self.assertTrue(final["complete"])
                evidence = final["campaign_evidence"]
                self.assertEqual(evidence["observed_campaign_changes"]["transit_access"]["opening"],
                                 s["initial"]["transit_access"])
                self.assertEqual(evidence["observed_campaign_changes"]["transit_access"]["final"],
                                 session["state"]["values"]["transit_access"])
                self.assertEqual(evidence["resource_accounting"]["reserve_accounts"]["patron_a"]["directly_spent"], 3)
                self.assertEqual(set(evidence["resource_accounting"]["reserve_accounts"]), {"patron_a"})
                self.assertEqual(evidence["resource_accounting"]["stock_accounts"], {})
                self.assertEqual(evidence["own_accounted_contributions"], s["matrix_effects"]["patron_a_routes"])
                self.assertEqual(len(evidence["own_reviewed_orders"]), 1)
                self.assertNotIn("patron_b_free", evidence["observed_campaign_changes"])
                from strategic.runtime.staff_briefing import staff_brief
                debrief = staff_brief(final)
                self.assertEqual(debrief["terminal"]["campaign_evidence"], evidence)
                self.assertFalse(debrief["interventions"]["custom_order"]["accepted_as_intent"])
                self.assertEqual(final["turn"], 8)
                self.assertEqual(final["matrix"]["remaining_turns"], 0)
                self.assertFalse(final["available_requests"])
                self.assertFalse(final["consequential_choices"]["alternatives"])
                self.assertTrue(all(r["terminal"] for r in final["objective_outcomes"].values()))
                self.assertFalse(play.pending_factions(session))
                with self.assertRaises(ValueError):
                    play.resolve_turn(session, digest(session), {})
                cli = subprocess.check_output([sys.executable, str(ROOT / "play.py"), "private",
                                               "briefing", str(file)], cwd=ROOT, text=True)
                self.assertEqual(json.loads(cli), final)
                results.append(session["state"]["values"])
            self.assertNotEqual(*results)

    def test_matrix_adapter_does_not_relax_accounting(self):
        s = json.loads((ROOT / "strategic/scenarios/quarterly-matrix-synthetic.json").read_text())
        s["initial"]["patron_a_free"] += 1
        with self.assertRaises(ValueError):
            play.supported(s)

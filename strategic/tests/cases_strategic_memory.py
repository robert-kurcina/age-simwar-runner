"""CP.1a: scoped recall over committed, synthetic native state."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from strategic.runtime import runner
from strategic.runtime.inference_context import project
from strategic.runtime.observations import observe
from strategic.runtime.strategic_memory import MemoryBook

ROOT = Path(__file__).resolve().parents[2]


class StrategicMemoryTests(unittest.TestCase):
    def setUp(self):
        root = ROOT / "strategic/scenarios/qualification"
        self.scenario = json.loads((root / "strait-compact-s5a.json").read_text())
        self.opening = json.loads((root / "strait-compact-s5a-opening.json").read_text())
        self.state = runner.initialize(self.scenario)
        self.state = runner.establish_context(self.scenario, self.state,
                                              runner.digest(self.state), self.opening)

    def communicate(self, actor, identity, recipients, claim, **fields):
        self.state = runner.communicate(
            self.scenario, self.state, actor, runner.digest(self.state),
            {"id": identity, "recipients": recipients, "claim": claim, **fields})

    def test_three_scopes_and_no_hidden_correction(self):
        self.communicate("league", "offer", ["maris", "ridge"],
                         "Initial proposal is nonexclusive.", speaker_intent="sincere")
        before = deepcopy(self.state)
        self.communicate("league", "revision", ["ridge"], "Private revised proposal.",
                         corrects="offer")
        with MemoryBook(self.scenario, before, "maris") as old:
            with self.assertRaises(ValueError):
                old.search(self.scenario, self.state, "maris", identity="offer")
        for actor in ("maris", "ridge", "guild", "league"):
            with MemoryBook(self.scenario, self.state, actor) as book:
                def find(**kwargs):
                    return book.search(self.scenario, self.state, actor, **kwargs)
                offer = find(kind="communication", identity="offer")
                revised = find(kind="communication", identity="revision")
                self.assertEqual(bool(offer), actor != "guild")
                self.assertEqual(bool(revised), actor in ("ridge", "league"))
                if offer and actor != "league":
                    self.assertNotIn("speaker_intent", offer[0]["record"])
                if actor == "maris":
                    self.assertEqual(find(kind="communication", counterpart="league"), offer)
                    self.assertNotIn("revision", json.dumps(offer))
                    self.assertFalse(find(kind="establishment", identity="inc:league"))
                    with self.assertRaises(ValueError):
                        book.search(self.scenario, self.state, "ridge", identity="offer")
        runner.verify_checkpoint(self.scenario, self.state)

    def test_old_establishment_history_rebuilt_from_checkpoint(self):
        actor = "maris"
        identity = "inc:commerce"
        previous = observe(self.scenario, self.state, actor)["established_context"][identity]["description"]
        for number in range(7):
            self.state = runner.advance(self.scenario, self.state)
            after = f"Recorded commercial circumstance {number}."
            self.state = runner.establish_context(
                self.scenario, self.state, runner.digest(self.state),
                {"changes": [{"id": identity, "before": previous, "after": after,
                              "basis": "Private synthetic referee rationale."}]})
            previous = after
        obs = observe(self.scenario, self.state, actor)
        routine = project(obs)
        self.assertEqual(len(routine["established_context"][identity]["history"]), 5)
        before = runner.digest(self.state)
        with MemoryBook(self.scenario, self.state, actor) as first:
            results = first.search(self.scenario, self.state, actor,
                                   kind="establishment", identity=identity)
            self.assertEqual(results[0]["record"], obs["established_context"][identity])
            self.assertEqual(len(results[0]["record"]["history"]), 7)
            self.assertNotIn("Private synthetic referee rationale", json.dumps(results))
            results[0]["record"]["history"].clear()
            fresh = first.search(self.scenario, self.state, actor, identity=identity)
        # Reconstruct from serialized native checkpoint: no transcript, SQL
        # sidecar or past model context is needed for this same-scope evidence.
        detached = json.loads(json.dumps(self.state))
        with MemoryBook(self.scenario, detached, actor) as second:
            self.assertEqual(fresh, second.search(self.scenario, detached, actor, identity=identity))
            self.assertEqual(len(fresh[0]["record"]["history"]), 7)
        self.assertEqual(before, runner.digest(self.state))

    def test_delayed_message_and_proposition(self):
        # In-memory derivative only; does not mutate the frozen fixture on disk.
        self.scenario["communication_delay_minutes"] = {"league": {"maris": 43200}}
        self.state = runner.initialize(self.scenario)
        self.communicate("league", "signal", ["maris"], "Inspection may be needed.",
                         proposition="inc:inspection", asserts=True,
                         introduce_proposition={"id": "inc:inspection", "text": "Inspection is needed."})
        with MemoryBook(self.scenario, self.state, "maris") as book:
            self.assertEqual(book.search(self.scenario, self.state, "maris", identity="signal"), [])
            self.assertEqual(book.search(self.scenario, self.state, "maris",
                                         identity="inc:inspection"), [])
        self.state = runner.advance(self.scenario, self.state)
        with MemoryBook(self.scenario, self.state, "maris") as book:
            result = book.search(self.scenario, self.state, "maris", identity="signal")[0]
            self.assertEqual(result["record"]["delivery_minute"], 43200)
            self.assertEqual(result["minute"], 0)
            proposition = book.search(self.scenario, self.state, "maris",
                                      kind="proposition", counterpart="league")[0]
            self.assertEqual(proposition["id"], "inc:inspection")
            self.assertEqual(proposition["record"]["latest_stance"], "unstated")

    def test_bounded_search_rejections_and_corrupt_checkpoint(self):
        with MemoryBook(self.scenario, self.state, "maris") as book:
            for filters in ({"limit": 0}, {"limit": 33}, {"limit": True},
                            {"at_or_after": -1}, {"identity": []},
                            {"counterpart": "maris"}):
                with self.assertRaises(ValueError):
                    book.search(self.scenario, self.state, "maris", **filters)
            self.assertEqual(len(book.search(self.scenario, self.state, "maris", limit=2)), 2)
            self.assertEqual(book.search(self.scenario, self.state, "maris",
                                         identity="' OR 1=1 --"), [])
            self.assertEqual(book.search(self.scenario, self.state, "maris", at_or_after=1), [])
            self.assertEqual(book.search(self.scenario, self.state, "maris"),
                             book.search(self.scenario, self.state, "maris"))
        damaged = deepcopy(self.state)
        damaged["minute"] += 1
        with self.assertRaises(ValueError):
            MemoryBook(self.scenario, damaged, "maris")

    def test_report_is_scoped_estimate_not_actual_hidden_value(self):
        scenario = json.loads((ROOT / "scenarios/independent-funding-rehearsal.json").read_text())
        scenario["actors"]["central"]["report_delay_minutes"] = {"east_progress": 10080}
        state = runner.initialize(scenario)
        with MemoryBook(scenario, state, "central") as book:
            report = book.search(scenario, state, "central", kind="report",
                                 identity="east_progress")[0]
            self.assertEqual(report["record"], {"status": "unknown"})
            self.assertIsNone(report["minute"])
            self.assertEqual(book.search(scenario, state, "central",
                                         kind="report", identity="foundation_reserve"), [])
        for actor in scenario["model_factions"]:
            packet = runner.faction_packet(scenario, state, actor)
            state = runner.accept_faction_choice(scenario, state, actor, packet,
                                                  {"packet_id": packet["packet_id"], "action": None})
        state = runner.advance(scenario, state)
        with MemoryBook(scenario, state, "central") as book:
            report = book.search(scenario, state, "central", kind="report",
                                 identity="east_progress")[0]
            self.assertEqual(report["record"]["status"], "stale")
            self.assertEqual(report["minute"], 0)
            self.assertEqual(report["record"], observe(scenario, state, "central")["reports"]["east_progress"])

    def test_proposal_and_own_decision_remain_distinct(self):
        scenario = json.loads((ROOT / "scenarios/independent-funding-rehearsal.json").read_text())
        state = runner.initialize(scenario)
        state = runner.negotiate(scenario, state, "central", runner.digest(state),
                                 {"kind": "propose", "id": "support", "recipient": "east",
                                  "transfers": ["central_support_east"], "due_minute": 10080})
        state = runner.commit_decision(scenario, state, "central", runner.digest(state),
                                       "defer", "Defer pending independent inspection.")
        with MemoryBook(scenario, state, "central") as book:
            proposal = book.search(scenario, state, "central", kind="proposal",
                                   counterpart="east")[0]
            self.assertEqual(proposal["record"]["status"], "proposed")
            self.assertEqual(proposal["record"]["due_minute"], 10080)
            self.assertIsNone(proposal["minute"])
            decision = book.search(scenario, state, "central", kind="decision", identity="defer")[0]
            self.assertEqual(decision["record"]["decision_id"], "defer")
        with MemoryBook(scenario, state, "east") as book:
            self.assertEqual(book.search(scenario, state, "east", kind="proposal",
                                         identity="support")[0]["record"], proposal["record"])
            self.assertEqual(book.search(scenario, state, "east", kind="decision"), [])
        with MemoryBook(scenario, state, "west") as book:
            self.assertEqual(book.search(scenario, state, "west", kind="proposal"), [])

    def test_agreement_scope_does_not_imply_consent(self):
        scenario = json.loads((ROOT / "scenarios/institutional-consent-rehearsal.json").read_text())
        scenario["diplomatic_history"] = True
        scenario["material_communications"] = True
        state = runner.initialize(scenario)
        with MemoryBook(scenario, state, "council") as book:
            agreements = book.search(scenario, state, "council", kind="agreement",
                                     counterpart="relief")
            self.assertEqual([row["id"] for row in agreements], ["protection"])
            self.assertEqual(agreements[0]["record"]["consenting"], [])
            self.assertEqual(agreements[0]["record"]["status"], "awaiting_consent")
        with MemoryBook(scenario, state, "relief") as book:
            self.assertEqual(book.search(scenario, state, "relief", identity="settlement"), [])

    def test_private_diplomatic_history_stays_actor_local(self):
        self.scenario["diplomatic_history"] = True
        self.state = runner.initialize(self.scenario)
        self.communicate("ridge", "inspection", ["maris"], "Please review the joint inspection.")
        self.state = runner.record_diplomacy(
            self.scenario, self.state, "maris", runner.digest(self.state),
            {"kind": "intention", "id": "our_intent", "counterpart": "ridge",
             "topic": "inspection", "text": "Private negotiation limit.",
             "status": "active", "revises": None})
        self.state = runner.record_diplomacy(
            self.scenario, self.state, "maris", runner.digest(self.state),
            {"kind": "assessment", "id": "our_assessment", "counterpart": "ridge",
             "topic": "inspection", "text": "Ridge requested a review.", "revises": None,
             "basis": [{"kind": "communications", "id": "inspection"}]})
        with MemoryBook(self.scenario, self.state, "maris") as book:
            self.assertEqual(book.search(self.scenario, self.state, "maris", kind="intention",
                                         counterpart="ridge")[0]["id"], "our_intent")
            self.assertEqual(book.search(self.scenario, self.state, "maris", kind="assessment",
                                         identity="our_assessment")[0]["record"]["text"],
                             "Ridge requested a review.")
        with MemoryBook(self.scenario, self.state, "ridge") as book:
            self.assertEqual(book.search(self.scenario, self.state, "ridge", identity="our_intent"), [])
            self.assertEqual(book.search(self.scenario, self.state, "ridge", identity="our_assessment"), [])

    def test_development_is_indexed_only_after_earned_report(self):
        scenario = json.loads((ROOT / "scenarios/independent-funding-rehearsal.json").read_text())
        scenario["initial"]["inspection_completed"] = 0
        for actor in ("central", "foundation"):
            scenario["actors"][actor]["visible_keys"].append("inspection_completed")
        scenario["actors"]["central"]["report_delay_minutes"] = {"inspection_completed": 10080}
        scenario["permission_terms"] = {
            "visit": {"issuer": "central", "grantee": "foundation",
                      "description": "Inspect the local service office.", "max_due_minute": 40320}}
        scenario["event_templates"] = {
            "inspection": {"description": "The authorized visit was completed.",
                           "participant": "foundation", "audience": ["central", "foundation"],
                           "requires": {"foundation_reserve": 1}, "permission": "visit",
                           "outcome": "inspection_completed"}}
        state = runner.initialize(scenario)
        state = runner.negotiate(scenario, state, "central", runner.digest(state),
                                 {"kind": "propose", "id": "permit", "recipient": "foundation",
                                  "permission": "visit", "due_minute": 40320})
        packet = runner.faction_packet(scenario, state, "foundation")
        state = runner.accept_faction_choice(
            scenario, state, "foundation", packet,
            {"packet_id": packet["packet_id"], "action": {"kind": "accept", "id": "permit"}})
        state = runner.schedule_development(scenario, state, runner.digest(state),
                                              {"template": "inspection", "due_minute": 10080,
                                               "permission_id": "permit", "rationale": "Private basis."})
        with MemoryBook(scenario, state, "foundation") as book:
            self.assertFalse(book.search(scenario, state, "foundation", kind="development"))
        for actor in ("east", "west"):
            packet = runner.faction_packet(scenario, state, actor)
            state = runner.accept_faction_choice(scenario, state, actor, packet,
                                                  {"packet_id": packet["packet_id"], "action": None})
        state = runner.advance(scenario, state)
        with MemoryBook(scenario, state, "foundation") as book:
            result = book.search(scenario, state, "foundation", kind="development")[0]
            self.assertEqual(result["id"], "inspection")
            self.assertNotIn("Private basis", json.dumps(result))
        for actor in ("central", "west"):
            with MemoryBook(scenario, state, actor) as book:
                self.assertFalse(book.search(scenario, state, actor, kind="development"))
        for actor in scenario["model_factions"]:
            packet = runner.faction_packet(scenario, state, actor)
            state = runner.accept_faction_choice(scenario, state, actor, packet,
                                                  {"packet_id": packet["packet_id"], "action": None})
        state = runner.advance(scenario, state)
        with MemoryBook(scenario, state, "central") as book:
            self.assertEqual(book.search(scenario, state, "central", kind="development")[0]["id"],
                             "inspection")

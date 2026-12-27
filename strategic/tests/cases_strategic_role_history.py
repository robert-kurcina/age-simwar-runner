"""Durable exact delivery and native recovery using the synthetic V4 cycle."""
import json
from pathlib import Path
import tempfile
import unittest

from strategic.runtime import runner, strategic_cycle as cycle
from strategic.runtime import strategic_settlement as settlement
from strategic.runtime.role_history import RoleHistory
from strategic.runtime.strategic_memory import MemoryBook, RefereeMemoryBook

ROOT = Path(__file__).resolve().parents[2]


class StrategicRoleHistoryTests(unittest.TestCase):
    def setUp(self):
        root = ROOT / "strategic/scenarios/qualification"
        self.s = json.loads((root / "strait-compact-s5a.json").read_text())
        initial = json.loads((root / "strait-compact-s5a-opening.json").read_text())
        self.opening = runner.initialize(self.s)
        self.opening = runner.establish_context(self.s, self.opening,
                                                runner.digest(self.opening), initial)
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)
        self.checkpoint = self.path / "checkpoint.json"
        self.database = self.path / "roles.sqlite"
        runner.save(self.checkpoint, self.opening)
        self.history = self.reopen()
        self.history.create()

    def reopen(self):
        return RoleHistory(self.s, self.checkpoint, self.database,
                           source_revision="pinned-test", session_id="test-session",
                           player_actor="maris")

    def state(self):
        return json.loads(self.checkpoint.read_text())

    @staticmethod
    def packet(prompt):
        return json.loads(prompt.splitlines()[-1])

    def choice(self, prompt, intents, messages):
        packet = self.packet(prompt)
        actor = packet["actor"]
        # No other choices or referee evidence delivered to faction workers.
        self.assertNotIn("evidence_index", packet)
        self.assertNotIn("revision", packet)
        return {"packet_id": packet["packet_id"], "intent": intents.get(actor),
                "limits": [], "messages": messages.get(actor, [])}

    def review(self, prompt, settlement_parties=None):
        packet = self.packet(prompt)
        proposal = {"exchange_id": packet["exchange_id"], "actors": {}, "interactions": []}
        for actor, choice in packet["choices"].items():
            active = choice["intent"] is not None
            proposal["actors"][actor] = {
                "disposition": "proposed" if active else
                ("communication_only" if choice["messages"] else "restraint"),
                "assessment": "Consider actual means." if active else "No new action.",
                "proposed_terms": "Authorize own initiative." if active else None,
                "evidence": ["intent:" + actor]}
        if settlement_parties:
            proposal["interactions"] = [{
                "actors": settlement_parties, "assessment": "Possible cooperation.",
                "possible_consequence": "Discussion only.",
                "evidence": ["intent:" + settlement_parties[0]]}]
        return proposal

    def consent(self, prompt, approve=True):
        packet = self.packet(prompt)
        return {"packet_id": packet["packet_id"], "approved": approve,
                "reason": "Exact terms reviewed."}

    def prepare_round(self, round_id, actors, *, intents=None, messages=None,
                      actions=None, offer=None, approve=True):
        intents, messages, actions = intents or {}, messages or {}, actions or {}
        handles = self.history.open_round(round_id, actors)
        for actor, handle in handles.items():
            if actor == "maris":
                self.assertEqual(handle["role"], "player")
                # Explicit player handoff, never a substituted decision.
                prompt = self.history.dispatch(handle["id"], handle["digest"])
                self.history.acknowledge_delivery(handle["id"], handle["digest"])
                self.history.accept(handle["id"], handle["digest"],
                                    self.choice(prompt, intents, messages))
            else:
                self.assertEqual(handle["role"], "faction")
                self.history.request(handle, lambda p: self.choice(p, intents, messages))
        gm = self.history.prepare_referee(round_id)
        self.history.request(gm, lambda p: self.review(p, offer["parties"] if offer else None))
        inputs = self.history.round_inputs(round_id)
        args = (self.s, self.state(), *inputs)
        if offer:
            release = settlement.prepare(*args, offer)
            kind, review = "settlement", settlement.review_consent
        else:
            release = cycle.prepare(*args, actions)
            kind, review = "unilateral", cycle.review_round
        authorizations = self.history.prepare_authorizations(
            round_id, kind, release, release["release_id"])
        responses = {a: self.history.request(h, lambda p: self.consent(p, approve))
                     for a, h in authorizations.items()}
        receipt = review(*args, release, release["release_id"], responses)
        return handles, receipt

    def multiwrite(self):
        effects = [{"id": "inc:service", "kind": "administrative_detail",
                    "label": "Service", "description": "Independent Eastern service announced.",
                    "audience": ["league", "maris"], "basis": "Synthetic reviewed announcement."}]
        return self.prepare_round("r1", ["maris", "league", "ridge"],
                                  intents={"league": "Develop an independent service."},
                                  messages={"league": [{"recipients": ["ridge"],
                                                        "claim": "Private survey discussion."}]},
                                  actions={"league": {"terms": "Announce service; no borrowing.",
                                                      "effects": effects}})

    def test_recover_before_and_after_native_multiwrite_and_advance(self):
        handles, receipt = self.multiwrite()
        before = runner.digest(self.state())
        with self.assertRaises(ValueError):
            self.history.stage_round("r1", "wrong approval")
        prepared = self.history.stage_round("r1", receipt["confirmation_id"])
        self.assertEqual(len(prepared["new_requests"]), 3)
        self.assertEqual(before, runner.digest(self.state()))
        self.history = self.reopen()
        self.assertEqual(self.history.reconcile(), "pending")
        candidate = self.history.pending_candidate()
        self.assertEqual(runner.digest(candidate), prepared["after"])
        # Crash after exact checkpoint write, before journal settlement.
        runner.save(self.checkpoint, candidate)
        self.history = self.reopen()
        self.assertEqual(self.history.reconcile(), "admitted")
        self.assertEqual(self.history.reconcile(), "settled")
        self.assertEqual(self.history.commit_pending(), "settled")
        self.assertEqual(runner.digest(self.state()), prepared["after"])
        handle = handles["league"]
        self.assertEqual(self.history.receipt(handle["id"], handle["digest"])["disposition"], "admitted")
        with self.assertRaises(ValueError):
            self.history.dispatch(handle["id"], handle["digest"])
        with self.assertRaises(ValueError):
            self.history.review_advance(self.opening, required_actors=["maris", "league", "ridge"],
                                        response_windows=[], basis="Reviewed actual windows.")
        _, response = self.prepare_round("r2", ["maris", "ridge"])
        self.history.stage_round("r2", response["confirmation_id"])
        self.assertEqual(self.history.reconcile(), "pending")  # no-op round, explicit settlement
        self.assertEqual(self.history.commit_pending(), "admitted")
        args = {"required_actors": ["maris", "league", "ridge"],
                "response_windows": [], "basis": "Reviewed actual windows."}
        preview = self.history.review_advance(self.opening, **args)
        with self.assertRaises(ValueError):
            self.history.stage_advance(self.opening, **args, advance_id="wrong")
        self.history.stage_advance(self.opening, **args, advance_id=preview["advance_id"])
        self.assertEqual(self.reopen().commit_pending(), "admitted")
        self.assertEqual(self.state()["minute"], self.s["turn_minutes"])
        self.assertEqual(self.reopen().commit_pending(), "settled")
        self.assertEqual(self.state()["minute"], self.s["turn_minutes"])
        runner.verify_checkpoint(self.s, self.state())

    def test_scoped_delivery_duplicate_and_interruption(self):
        handles = self.history.open_round("uncertain", ["maris", "league", "ridge"])
        self.assertEqual(handles, self.history.open_round("uncertain", ["ridge", "league", "maris"]))
        league = handles["league"]
        with self.assertRaises(ValueError):
            self.history.accept(league["id"], league["digest"], self.choice(league["prompt"], {}, {}))
        calls = []

        def timeout(prompt):
            calls.append(prompt)
            raise TimeoutError("synthetic interrupted transport")

        with self.assertRaises(TimeoutError):
            self.history.request(league, timeout)
        self.history = self.reopen()
        self.assertEqual(self.history.receipt(league["id"], league["digest"])["status"], "dispatching")
        with self.assertRaises(ValueError):
            self.history.request(league, timeout)
        self.assertEqual(calls, [league["prompt"]])
        with self.assertRaises(ValueError):
            self.history.prepare_referee("uncertain")
        self.history.reject_round("uncertain", "Transport outcome unknown.")
        self.assertEqual(self.history.receipt(league["id"], league["digest"])["disposition"], "rejected")
        handles2, _ = self.prepare_round("fresh", ["maris", "league", "ridge"],
                                        intents={"maris": "PLAYER_PRIVATE",
                                                 "league": "LEAGUE_PRIVATE"})
        player = handles2["maris"]
        league = handles2["league"]
        changed = self.choice(league["prompt"], {"league": "changed"}, {})
        with self.assertRaises(ValueError):
            self.history.accept(league["id"], league["digest"], changed)
        with self.assertRaises(ValueError):
            self.history.receipt(league["id"], player["digest"])
        self.assertNotIn("PLAYER_PRIVATE", json.dumps(self.history.history("faction", "league")))
        self.assertNotIn("LEAGUE_PRIVATE", json.dumps(self.history.history("player", "maris")))
        self.assertIn("LEAGUE_PRIVATE", json.dumps(self.history.history("referee")))
        with self.assertRaises(ValueError):
            self.history.history("player", "league")
        with self.assertRaises(ValueError):
            self.history.history("faction", "maris")
        self.assertEqual(runner.digest(self.state()), runner.digest(self.opening))

    def test_choice_prose_accepted_exactly_and_diagnostic_does_not_allow_retry(self):
        import sqlite3
        handles = self.history.open_round("private-prose", ["ridge", "league"])
        ridge = handles["ridge"]
        original = self.choice(ridge["prompt"], {"ridge": "Explore negotiated access."}, {})
        original["limits"] = ["R" * 384]
        self.assertEqual(self.history.request(ridge, lambda _: original), original)
        self.assertEqual(self.history.receipt(ridge["id"], ridge["digest"])["response"], original)
        league = handles["league"]
        bad = self.choice(league["prompt"], {"league": "Consider an offer."}, {})
        bad["messages"] = [{"recipients": ["ridge"], "claim": "PRIVATE-SENTINEL" + "x" * 385}]
        with self.assertRaisesRegex(ValueError, r"invalid delivered response; reject round before retry: messages\[0\]\.claim: 401 characters exceeds 400") as caught:
            self.history.request(league, lambda _: bad)
        self.assertNotIn("PRIVATE-SENTINEL", str(caught.exception))
        self.assertEqual(self.history.receipt(league["id"], league["digest"])["status"], "invalid_response")
        with self.assertRaises(ValueError):
            self.history.request(league, lambda _: self.choice(league["prompt"], {}, {}))
        with self.assertRaises(ValueError):
            self.history.prepare_referee("private-prose")
        with sqlite3.connect(self.database) as db:
            raw, norm = db.execute("SELECT raw_response, normalized FROM exchanges WHERE id=?", (ridge["id"],)).fetchone()
            self.assertEqual(json.loads(raw), original)
            self.assertEqual(json.loads(norm), original)
            self.assertEqual(db.execute("SELECT raw_response, normalized FROM exchanges WHERE id=?", (league["id"],)).fetchone(), (None, None))
        self.assertEqual(runner.digest(self.state()), runner.digest(self.opening))

    def test_gm_host_choice_bindings_auditable_and_no_authority_granted(self):
        import sqlite3
        from strategic.runtime import strategic_interaction as gm
        handles = self.history.open_round("gm-choice-bindings", ["league", "ridge"])
        for handle in handles.values():
            self.history.request(handle, lambda p: self.choice(p, {"league": "Explore independent service."}, {}))
        handle = self.history.prepare_referee("gm-choice-bindings")
        raw = self.review(handle["prompt"], ["league", "ridge"])
        raw["actors"]["league"]["evidence"] = ["detail:inc:league"]
        raw["interactions"][0]["evidence"] = ["detail:inc:league", "detail:inc:ridge"]
        normalized = self.history.request(handle, lambda _: raw)
        self.assertEqual(normalized["host_choice_bindings"], {
            "actors": {"league": ["intent:league"]},
            "interactions": {"0": ["intent:league", "intent:ridge"]}})
        self.assertEqual(self.history.receipt(handle["id"], handle["digest"])["response"], raw)
        with sqlite3.connect(self.database) as db:
            record = db.execute("SELECT raw_response, normalized FROM exchanges WHERE id=?", (handle["id"],)).fetchone()
            self.assertEqual(json.loads(record[0]), raw)
            self.assertEqual(json.loads(record[1]), normalized)
        window, choices, packet, proposal = self.history.round_inputs("gm-choice-bindings")
        self.assertEqual(proposal, raw)
        self.assertEqual(gm.review(self.s, self.state(), window, choices, packet, proposal), normalized)
        self.assertEqual(runner.digest(self.state()), runner.digest(self.opening))
        args = (self.s, self.state(), window, choices, packet, proposal)
        release = cycle.prepare(*args, {"league": {"terms": "Explore independent service.", "effects": []}})
        packets = cycle.authorization_packets(*args, release, release["release_id"])
        self.assertNotIn("host_choice_bindings", json.dumps(packets))
        self.assertNotIn("intent:ridge", json.dumps(packets))
        # Review/provenance do not admit a native round without actual consent.
        with self.assertRaises(ValueError):
            self.history.stage_round("gm-choice-bindings", "not-approved")
        self.assertEqual(runner.digest(self.state()), runner.digest(self.opening))

    def test_gm_bad_explicit_reference_retains_specific_failure(self):
        handles = self.history.open_round("gm-wrong-intent", ["league", "ridge"])
        for handle in handles.values():
            self.history.request(handle, lambda p: self.choice(p, {"league": "Explore independent service."}, {}))
        handle = self.history.prepare_referee("gm-wrong-intent")
        raw = self.review(handle["prompt"])
        raw["actors"]["league"]["evidence"] = ["intent:ridge"]
        with self.assertRaisesRegex(ValueError, r"invalid delivered response; reject round before retry: actors\.league\.evidence: explicit intent references"):
            self.history.request(handle, lambda _: raw)
        self.assertEqual(self.history.receipt(handle["id"], handle["digest"])["status"], "invalid_response")
        with self.assertRaises(ValueError):
            self.history.request(handle, lambda _: self.review(handle["prompt"]))
        self.assertEqual(runner.digest(self.state()), runner.digest(self.opening))

    def test_refusal_is_not_native_admission(self):
        _, receipt = self.prepare_round(
            "decline", ["league"], intents={"league": "Consider independent service."},
            actions={"league": {"terms": "Announce service.", "effects": []}}, approve=False)
        self.assertEqual(receipt["status"], "declined")
        with self.assertRaises(ValueError):
            self.history.stage_round("decline", receipt["confirmation_id"])
        self.assertEqual(self.history.reconcile(), "settled")
        self.history.reject_round("decline", "Actor refused exact proposal.")
        rows = self.history.history("faction", "league")
        self.assertFalse(rows[-1]["response"]["approved"])
        self.assertEqual(rows[-1]["disposition"], "rejected")
        self.assertEqual(runner.digest(self.state()), runner.digest(self.opening))

    def test_unstaged_native_change_and_wrong_session_fail_closed(self):
        wrong = RoleHistory(self.s, self.checkpoint, self.database,
                            source_revision="other-revision", session_id="test-session",
                            player_actor="maris")
        with self.assertRaises(ValueError):
            wrong.reconcile()
        altered = runner.advance(self.s, self.opening)
        runner.save(self.checkpoint, altered)
        with self.assertRaises(ValueError):
            self.history.reconcile()
        with self.assertRaises(ValueError):
            self.history.open_round("unrelated", ["maris"])

    def test_backup_and_fork(self):
        handles, receipt = self.multiwrite()
        with self.assertRaises(ValueError):
            self.history.backup(self.path / "unsettled")
        self.history.stage_round("r1", receipt["confirmation_id"])
        self.history.commit_pending()
        before = self.state()
        backup = self.history.backup(self.path / "backup")
        fork = self.history.fork(backup, self.path / "fork.json", self.path / "fork.sqlite",
                                 session_id="fork-session")
        self.assertEqual(fork.history("faction", "league"), self.history.history("faction", "league"))
        self.assertEqual(fork.reconcile(), "settled")
        handle = handles["league"]
        self.assertEqual(fork.receipt(handle["id"], handle["digest"])["disposition"], "admitted")
        fork_handles = fork.open_round("fork-r2", ["maris"])
        original_handles = self.history.open_round("fork-r2", ["maris"])
        self.assertNotEqual(fork_handles["maris"]["id"], original_handles["maris"]["id"])
        self.assertEqual(self.state(), before)
        with self.assertRaises(ValueError):
            self.history.fork(backup, self.path / "bad.json", self.path / "bad.sqlite",
                              session_id="test-session")
        # An independently valid but different native checkpoint is not a pair.
        runner.save(backup / "checkpoint.json", self.opening)
        with self.assertRaises(ValueError):
            self.history.fork(backup, self.path / "bad.json", self.path / "bad.sqlite",
                              session_id="bad-session")

    def test_referee_retrieval_uses_distinct_native_scope(self):
        handles, receipt = self.multiwrite()
        self.history.stage_round("r1", receipt["confirmation_id"])
        self.history.commit_pending()
        state = self.state()
        with RefereeMemoryBook(self.s, state) as book:
            self.assertIn("inc:league", [r["id"] for r in book.search(
                self.s, state, kind="establishment", counterpart="league", limit=32)])
            claim = book.search(self.s, state, kind="communication", counterpart="ridge")[0]
            self.assertEqual(claim["record"]["claim"], "Private survey discussion.")
            requests = book.search(self.s, state, kind="native_request", limit=32)
            self.assertTrue(any(r["record"].get("origin") == "communication" for r in requests))
            self.assertEqual(book.search(self.s, state, kind="report"), [])
            with self.assertRaises(ValueError):
                book.search(self.s, self.opening, kind="establishment")
        with MemoryBook(self.s, state, "maris") as book:
            self.assertEqual(book.search(self.s, state, "maris", kind="communication"), [])
            self.assertFalse(book.search(self.s, state, "maris", identity="inc:league"))
            self.assertEqual(book.search(self.s, state, "maris", kind="native_request"), [])

    def test_invalid_delivered_response_cannot_be_replaced(self):
        handle = self.history.open_round("invalid", ["league"])["league"]
        with self.assertRaises(ValueError):
            self.history.request(handle, lambda p: {"packet_id": "wrong"})
        self.assertEqual(self.history.receipt(handle["id"], handle["digest"])["status"],
                         "invalid_response")
        with self.assertRaises(ValueError):
            self.history.accept(handle["id"], handle["digest"], self.choice(handle["prompt"], {}, {}))
        self.history.reject_round("invalid", "Invalid packet binding.")
        self.assertEqual(self.history.receipt(handle["id"], handle["digest"])["disposition"],
                         "rejected")
        self.assertEqual(runner.digest(self.state()), runner.digest(self.opening))

    def test_settlement_uses_both_journaled_consent_replies(self):
        _, receipt = self.prepare_round(
            "speech", ["league"], messages={"league": [
                {"recipients": ["ridge"], "claim": "Discuss survey?"}]})
        self.history.stage_round("speech", receipt["confirmation_id"])
        self.history.commit_pending()
        _, consent = self.prepare_round(
            "settlement", ["ridge"], intents={"ridge": "Agree to discuss a survey."},
            offer={"id": "inc:survey_terms", "initiator": "ridge", "parties": ["ridge", "league"],
                   "label": "Survey discussion", "terms": "Discuss survey; no work authorized."})
        self.history.stage_round("settlement", consent["confirmation_id"])
        self.history = self.reopen()
        self.assertEqual(self.history.commit_pending(), "admitted")
        with MemoryBook(self.s, self.state(), "ridge") as book:
            self.assertTrue(book.search(self.s, self.state(), "ridge", identity="inc:survey_terms"))
        with MemoryBook(self.s, self.state(), "maris") as book:
            self.assertFalse(book.search(self.s, self.state(), "maris", identity="inc:survey_terms"))
        for actor in ("ridge", "league"):
            self.assertTrue(self.history.history("faction", actor)[-1]["response"]["approved"])

    def test_pending_candidate_does_not_accept_other_valid_checkpoint(self):
        _, receipt = self.multiwrite()
        self.history.stage_round("r1", receipt["confirmation_id"])
        runner.save(self.checkpoint, runner.advance(self.s, self.opening))
        with self.assertRaises(ValueError):
            self.history.reconcile()
        with self.assertRaises(ValueError):
            self.history.commit_pending()

    def test_referee_accounting_and_actor_project_records(self):
        from strategic.tests import cases_matrix_effects as matrix
        scenario = matrix.scenario()
        scenario["dependent_events"] = [{
            "id": "public_concern", "minute": 10, "participant": "council",
            "requires": [{"key": "support", "at_least": 0}], "updates": {"support": 1}}]
        state = runner.submit_request(scenario, runner.initialize(scenario), "deity",
                                      {"action": "intervene"})
        state = runner.advance(scenario, matrix.model_choice(scenario, state, "resist"))
        with RefereeMemoryBook(scenario, state) as book:
            self.assertEqual(book.search(scenario, state, kind="stock_account",
                                         counterpart="council")[0]["record"]["balance"], 6)
            self.assertEqual(book.search(scenario, state, kind="reserve_account",
                                         counterpart="deity")[0]["record"]["available"], 3)
            self.assertEqual(book.search(scenario, state, kind="world_value",
                                         identity="grain")[0]["record"]["value"], 6)
            self.assertTrue(book.search(scenario, state, kind="native_ledger"))
            self.assertEqual(book.search(scenario, state, kind="matrix_development")[0]["record"]["id"],
                             "public_concern")
        with MemoryBook(scenario, state, "deity") as book:
            self.assertEqual(book.search(scenario, state, "deity", kind="stock_account"), [])
            self.assertEqual(book.search(scenario, state, "deity", kind="matrix_development"), [])
            self.assertEqual(book.search(scenario, state, "deity", kind="world_value", identity="grain"), [])
            self.assertEqual(book.search(scenario, state, "deity",
                                         kind="reserve_account")[0]["record"]["available"], 3)
        with MemoryBook(scenario, state, "council") as book:
            self.assertEqual(book.search(scenario, state, "council",
                                         kind="stock_account")[0]["record"]["balance"], 6)
            self.assertEqual(book.search(scenario, state, "council", kind="reserve_account"), [])
            self.assertEqual(book.search(scenario, state, "council",
                                         kind="matrix_development")[0]["record"]["id"], "public_concern")
        scenario = json.loads((ROOT / "scenarios/independent-funding-rehearsal.json").read_text())
        state = runner.initialize(scenario)
        for actor in scenario["model_factions"]:
            packet = runner.faction_packet(scenario, state, actor)
            state = runner.accept_faction_choice(scenario, state, actor, packet,
                                                  {"packet_id": packet["packet_id"], "action": None})
        state = runner.advance(scenario, state)
        with MemoryBook(scenario, state, "central") as book:
            results = book.search(scenario, state, "central", kind="project_result")
            self.assertTrue(results)
            self.assertTrue(all(r["record"]["participant"] == "central" for r in results))
        with RefereeMemoryBook(scenario, state) as book:
            results = book.search(scenario, state, kind="project_result", limit=32)
            self.assertGreater(len({r["record"]["participant"] for r in results}), 1)

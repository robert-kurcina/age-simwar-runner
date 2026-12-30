import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from strategic.runtime import strategic_agent_pilot as pilot
from strategic.runtime import runner


class StrategicAgentPilotTests(unittest.TestCase):
    def test_quiet_complete_fixture_with_separate_role_calls(self):
        roles = []
        def infer(prompt, model, base, timeout, *, max_tokens):
            if prompt.startswith("Return exactly one JSON object with key briefing"):
                roles.append("staff")
                return {"briefing": "No new information warrants an immediate commitment."}
            if prompt.startswith("Act only as the named faction"):
                data = json.loads(prompt.split("\n", 1)[1].split(
                    "\nActor-local staff advice", 1)[0])
                roles.append(data["actor"])
                self.assertNotIn("contextual_direction", data)
                return {"packet_id": data["packet_id"], "intent": None,
                        "limits": [], "messages": []}
            if prompt.startswith("Act as trusted Strategic GM. Draft"):
                roles.append("draft")
                return {"kind": "unilateral", "actions": {}}
            # GM guidance is multiline; the canonical packet is the final line.
            data = json.loads(prompt.rsplit("\n", 1)[1])
            roles.append("gm")
            self.assertIn("contextual_direction", data)
            return {"exchange_id": data["exchange_id"], "interactions": [],
                    "actors": {actor: {"disposition": "restraint", "assessment": "Quiet.",
                                      "proposed_terms": None, "evidence": []}
                               for actor in data["choices"]}}
        answers = iter(["yes", "yes", "yes", "yes", "advance", "[]",
                        "All factions considered; no outstanding material window.", "yes"])
        with TemporaryDirectory() as directory:
            output = Path(directory) / "private"
            with patch.object(pilot, "complete_json", side_effect=infer):
                result = pilot.run("mock", output, months=1, source_revision="test",
                                   input_fn=lambda _: next(answers), display=lambda _: None)
            self.assertEqual(result["completed_months"], 1)
            self.assertEqual(result["status"], "pilot_horizon")
            self.assertFalse(result["campaign_terminal"])
            self.assertEqual(len(roles), 9)
            self.assertEqual(set(roles), {"staff", "bank", "guild", "league",
                                          "maris", "ridge", "towns", "gm", "draft"})
            state = pilot.read_json(output / "month-01.json")
            self.assertEqual(result["last_committed_revision"], runner.digest(state))
            self.assertTrue((output / "private-trace.jsonl").is_file())

    def test_tp1e_does_not_route_an_unattributed_due_window_or_advance(self):
        from strategic.runtime import pilot_support
        for refuse_release in (False, True):
            with self.subTest(refuse_release=refuse_release), TemporaryDirectory() as directory:
                out = Path(directory) / "private"
                calls = []
                def infer(prompt, *args, **kwargs):
                    calls.append(prompt)
                    if prompt.startswith("Return exactly one JSON object with key briefing"):
                        return {"briefing": "Current evidence only."}
                    if prompt.startswith("Act as trusted Strategic GM. Draft"):
                        return {"kind": "unilateral", "actions": {}}
                    data = json.loads(prompt.split(pilot_support.RECALL_MARKER, 1)[0].split(
                        "\nActor-local staff advice", 1)[0].splitlines()[-1])
                    if prompt.startswith("Act only as the named faction"):
                        return {"packet_id": data["packet_id"], "intent": None, "limits": [], "messages": []}
                    return {"exchange_id": data["exchange_id"], "interactions": [],
                            "actors": {actor: {"disposition": "restraint", "assessment": "Quiet.",
                                                "proposed_terms": None, "evidence": []}
                                       for actor in data["choices"]}}
                def answer(label):
                    if label.startswith("Use draft and explicitly release"):
                        return "stop" if refuse_release else "yes"
                    if label.startswith("Outstanding material response windows"):
                        return json.dumps([{"due_minute": 43200, "reason": "Unresolved exact prior obligation."}])
                    if label.startswith("Basis for safe next"):
                        return "A due response window still needs explicit review."
                    self.assertFalse(label.startswith(("Actors needing", "Advance review", "Confirm next native interval")))
                    return "yes"
                with patch.object(pilot, "complete_json", side_effect=infer):
                    result = pilot.run("fixture", out, months=1, source_revision="test",
                        persistence=True, ferry_arm="H5-E", material_speech_review=True,
                        autonomous_progression=True, input_fn=answer, display=lambda _: None)
                self.assertEqual(result["status"], "stopped")
                self.assertEqual(result["completed_months"], 0)
                self.assertEqual(result["targeted_decision_rounds"], 0)
                self.assertEqual(len(calls), 9)
                self.assertFalse((out / "month-01.json").exists())
                trace = [json.loads(line) for line in (out / "private-trace.jsonl").read_text().splitlines()]
                self.assertEqual(sum(r["kind"] == "exact_release_approved" for r in trace),
                                 0 if refuse_release else 1)
                self.assertFalse(any(r["kind"] == "committed_interval" for r in trace))
                self.assertFalse(any(r["kind"] == "targeted_decision_route" for r in trace))
                if not refuse_release:
                    self.assertTrue(any(r["kind"] == "advance_blocked" and "response window" in r["reason"] for r in trace))
                runner.verify_checkpoint(pilot.read_json(out / "scenario.json"),
                                         pilot.read_json(out / "working-checkpoint.json"))

    def test_inference_failure_retains_opening_not_a_false_advance(self):
        with TemporaryDirectory() as directory:
            output = Path(directory) / "private"
            with patch.object(pilot, "complete_json", side_effect=TimeoutError("fixture")):
                with self.assertRaises(TimeoutError):
                    pilot.run("mock", output, months=1, source_revision="test",
                              input_fn=lambda _: "yes", display=lambda _: None)
            result = pilot.read_json(output / "result.json")
            self.assertEqual(result["completed_months"], 0)
            self.assertEqual(result["status"], "failed")
            self.assertFalse((output / "month-01.json").exists())
            self.assertIn("inference_failure", (output / "private-trace.jsonl").read_text())

    def test_chatgpt_relay_exports_only_current_role_and_requires_attestation(self):
        with TemporaryDirectory() as directory:
            output = Path(directory) / "private"
            seen = []
            def answer(label):
                self.assertIn("Attest fresh isolated chat", label)
                prompts = sorted((output / "relay").glob("*-prompt.txt"))
                current = prompts[-1]
                if not seen:
                    self.assertIn("001-faction-bank", current.name)
                    packet = json.loads(current.read_text().rsplit("\n", 1)[1])
                    self.assertEqual(packet["actor"], "bank")
                    self.assertNotIn("inc:league", json.dumps(packet))
                    self.assertNotIn("contextual_direction", packet)
                    response = {"packet_id": packet["packet_id"], "intent": None,
                                "limits": [], "messages": []}
                    current.with_name(current.name.replace("-prompt.txt", "-response.json")).write_text(
                        json.dumps(response))
                    seen.append(current.name)
                    return "yes"
                return "stop"

            with patch.object(pilot, "complete_json") as local, patch.object(pilot, "endpoint") as endpoint:
                result = pilot.run("ChatGPT test label", output, months=1,
                                   source_revision="test", backend="chatgpt-relay",
                                   input_fn=answer, display=lambda _: None)
            local.assert_not_called()
            endpoint.assert_not_called()
            self.assertEqual(result["status"], "stopped")
            self.assertEqual(result["completed_months"], 0)
            self.assertEqual(result["backend"], "chatgpt-relay")
            self.assertEqual(result["requested_calls"], 2)
            trace = [json.loads(line) for line in (output / "private-trace.jsonl").read_text().splitlines()]
            config = trace[0]
            self.assertIsNone(config["temperature"])
            self.assertIsNone(config["timeout_seconds"])
            self.assertTrue(config["elapsed_time_includes_operator_relay"])
            self.assertEqual(len([row for row in trace if row["kind"] == "inference_output"]), 1)
            self.assertFalse((output / "month-01.json").exists())

    def test_tp0_relay_staff_withholding_requires_exact_atomic_reply(self):
        import sqlite3
        from strategic.runtime import pilot_support
        with TemporaryDirectory() as directory:
            output = Path(directory) / "private"
            calls = []
            def answer(label):
                if label.startswith("Approve actor-local"):
                    return "omit"
                if label.startswith("Reason for withholding"):
                    return "Synthetic unverified briefing; withhold."
                self.assertTrue(label.startswith("Attest fresh isolated chat"))
                prompt = sorted((output / "relay").glob("*-prompt.txt"))[-1]
                text = prompt.read_text()
                calls.append(prompt.name)
                if "player_scoped_staff" in prompt.name:
                    response = {"briefing": "STAFF_UNVERIFIED_SENTINEL"}
                else:
                    canonical = text.split(pilot_support.RECALL_MARKER, 1)[0]
                    if "faction-maris" in prompt.name:
                        self.assertNotIn("STAFF_UNVERIFIED_SENTINEL", text)
                        # Stop on uncertain delivery; never insert a replacement choice.
                        return "stop"
                    packet = json.loads(canonical.split("\n", 1)[1])
                    response = {"packet_id": packet["packet_id"], "intent": None,
                                "limits": [], "messages": []}
                target = prompt.with_name(prompt.name.replace("-prompt.txt", "-response.json"))
                temp = target.with_suffix(".tmp")
                temp.write_text(json.dumps(response), encoding="utf-8")
                self.assertFalse(target.exists())
                temp.replace(target)
                return "yes"
            with patch.object(pilot, "complete_json") as local:
                result = pilot.run("relay test", output, months=1, source_revision="test",
                                   backend="chatgpt-relay", persistence=True, ferry_arm="H5-E",
                                   advisory_recovery=True, material_speech_review=True,
                                   input_fn=answer, display=lambda _: None)
                local.assert_not_called()
            self.assertEqual(result["completed_months"], 0)
            self.assertEqual(result["status"], "stopped")
            with sqlite3.connect(output / "roles.sqlite") as db:
                self.assertEqual(db.execute("SELECT COUNT(*) FROM advisory_events WHERE kind='staff_withheld'").fetchone()[0], 1)
                self.assertEqual(db.execute("SELECT status FROM exchanges WHERE phase='choice' AND actor='maris'").fetchone()[0], "dispatching")
            self.assertEqual(len(calls), 5)

    def test_persistence_actual_pilot_path_with_speech_and_native_advance(self):
        import sqlite3
        from strategic.runtime import pilot_support
        from strategic.runtime.role_history import RoleHistory
        from strategic.runtime.observations import observe

        captured = []
        boundary = 0

        def canonical(prompt):
            return prompt.split(pilot_support.RECALL_MARKER, 1)[0].split(
                "\nActor-local staff advice", 1)[0]

        def infer(prompt, model, base, timeout, *, max_tokens):
            self.assertEqual(timeout, 1800)
            captured.append(prompt)
            if prompt.startswith("Return exactly one JSON object with key briefing"):
                return {"briefing": "Review actual means and commitments."}
            if prompt.startswith("Act only as the named faction. Authorize"):
                packet = json.loads(canonical(prompt).rsplit("\n", 1)[1])
                return {"packet_id": packet["packet_id"], "approved": True, "reason": "Reviewed."}
            if prompt.startswith("Act only as the named faction"):
                packet = json.loads(canonical(prompt).split("\n", 1)[1])
                actor = packet["actor"]
                self.assertNotIn("evidence_index", packet)
                if actor == "ridge" and boundary:
                    self.assertIn("Private access discussion.", prompt)
                active = actor == "league" and not boundary
                return {"packet_id": packet["packet_id"], "intent": "Announce own service." if active else None,
                        "limits": [], "messages": [{"recipients": ["ridge"],
                            "claim": "Private access discussion."}] if active else []}
            if prompt.startswith("Act as trusted Strategic GM. Draft"):
                packet = json.loads(canonical(prompt).rsplit("\n", 1)[1])
                if "league" in packet["exchange"]["choices"]:
                    return {"kind": "unilateral", "actions": {"league": {
                        "terms": "Announce own service; no borrowing.", "effects": [{
                            "id": "inc:service", "kind": "administrative_detail", "label": "Service",
                            "description": "Eastern League announced an independent service.",
                            "audience": ["league"], "basis": "Synthetic immediate announcement."}]}}}
                return {"kind": "unilateral", "actions": {}}
            packet = json.loads(canonical(prompt).rsplit("\n", 1)[1])
            return {"exchange_id": packet["exchange_id"], "interactions": [],
                    "actors": {actor: {"disposition": "proposed" if choice["intent"] else "restraint",
                                       "assessment": "Actual means considered.",
                                       "proposed_terms": "Announce own service." if choice["intent"] else None,
                                       "evidence": ["intent:" + actor]}
                               for actor, choice in packet["choices"].items()}}

        def answer(label):
            nonlocal boundary
            if label.startswith("Advance review"):
                boundary += 1
                return "round" if boundary == 1 else "advance"
            if label.startswith("Actors needing"):
                return '["ridge"]'
            if label.startswith("Outstanding material"):
                return "[]"
            if label.startswith("Basis for safe"):
                return "All required decisions and received speech reviewed."
            return "yes"

        with TemporaryDirectory() as directory:
            output = Path(directory) / "private"
            with patch.object(pilot, "complete_json", side_effect=infer):
                result = pilot.run("mock", output, months=1, source_revision="test",
                                   persistence=True, timeout_seconds=1800,
                                   input_fn=answer, display=lambda _: None)
            self.assertEqual(result["completed_months"], 1)
            self.assertEqual(result["working_minute"], 43200)
            self.assertTrue((output / "month-01-pair/roles.sqlite").is_file())
            scenario = pilot.read_json(pilot.ROOT / "strategic/scenarios/qualification" / pilot.SCENARIO)
            state = pilot.read_json(output / "month-01.json")
            runner.verify_checkpoint(scenario, state)
            self.assertEqual(state, pilot.read_json(output / "working-checkpoint.json"))
            self.assertIn("inc:service", observe(scenario, state, "league")["established_context"])
            self.assertNotIn("inc:service", observe(scenario, state, "maris")["established_context"])
            journal = RoleHistory(scenario, output / "working-checkpoint.json", output / "roles.sqlite",
                                  source_revision="test", session_id=result["journal_session"],
                                  player_actor="maris", pilot_support=True)
            self.assertEqual(journal.reconcile(), "settled")
            self.assertNotIn("Private access discussion.", json.dumps(journal.history("player", "maris")))
            self.assertIn("Private access discussion.", json.dumps(journal.history("faction", "ridge")))
            with sqlite3.connect(output / "roles.sqlite") as db:
                rows = db.execute("SELECT prompt,digest,status,phase FROM exchanges").fetchall()
                self.assertCountEqual([r[0] for r in rows], captured)
                self.assertTrue(all(r[1] == runner.digest(r[0]) and r[2] == "accepted" for r in rows))
                self.assertEqual({r[3] for r in rows},
                                 {"staff", "choice", "referee", "draft", "authorization"})
                self.assertEqual(db.execute("SELECT kind FROM transitions ORDER BY seq").fetchall(),
                                 [("round",), ("round",), ("advance",)])
            trace = [json.loads(line) for line in (output / "private-trace.jsonl").read_text().splitlines()]
            self.assertEqual([r["prompt"] for r in trace if r["kind"] == "inference_input"], captured)
            self.assertEqual(len([r for r in trace if r["kind"] == "journal_accepted"]), len(captured))
            self.assertTrue(all(r["prompt_bytes"] == len(r["prompt"].encode("utf-8"))
                                for r in trace if r["kind"] == "inference_input"))

    def test_persistence_interrupted_transport_does_not_advance(self):
        from strategic.runtime.role_history import RoleHistory
        import sqlite3
        with TemporaryDirectory() as directory:
            output = Path(directory) / "private"
            with patch.object(pilot, "complete_json", side_effect=TimeoutError("fixture")) as call:
                with self.assertRaises(TimeoutError):
                    pilot.run("mock", output, months=1, source_revision="test", persistence=True,
                              input_fn=lambda _: "yes", display=lambda _: None)
            self.assertEqual(call.call_count, 1)
            result = pilot.read_json(output / "result.json")
            self.assertEqual(result["completed_months"], 0)
            self.assertEqual(result["working_minute"], 0)
            self.assertFalse((output / "month-01.json").exists())
            with sqlite3.connect(output / "roles.sqlite") as db:
                row = db.execute("SELECT id,digest,status FROM exchanges WHERE status='dispatching'").fetchone()
                self.assertIsNotNone(row)
            scenario = pilot.read_json(pilot.ROOT / "strategic/scenarios/qualification" / pilot.SCENARIO)
            journal = RoleHistory(scenario, output / "working-checkpoint.json", output / "roles.sqlite",
                                  source_revision="test", session_id=result["journal_session"],
                                  player_actor="maris", pilot_support=True)
            self.assertEqual(journal.receipt(row[0], row[1])["status"], "dispatching")
            with self.assertRaises(ValueError):
                journal.dispatch(row[0], row[1])

    def test_fresh_role_delivery_recovers_older_scoped_revision(self):
        from strategic.runtime import pilot_support, faction_deliberation as fd
        from strategic.runtime.role_history import RoleHistory
        from strategic.runtime.observations import observe

        root = pilot.ROOT / "strategic/scenarios/qualification"
        scenario = pilot.read_json(root / pilot.SCENARIO)
        initial = pilot.read_json(root / pilot.OPENING)
        state = runner.initialize(scenario)
        state = runner.establish_context(scenario, state, runner.digest(state), initial)
        for n in range(7):
            state = runner.advance(scenario, state)
            changes = []
            for actor, prefix in (("maris", "MARIS"), ("league", "LEAGUE")):
                identity = "inc:" + actor
                current = observe(scenario, state, actor)["established_context"][identity]["description"]
                changes.append({"id": identity, "before": current, "after":
                                prefix + ("_FIRST_ONLY: Preserve the original inspection commitment."
                                          if n == 0 else "_REVISION_" + str(n)),
                                "basis": "Private synthetic review."})
            state = runner.establish_context(scenario, state, runner.digest(state), {"changes": changes})
        window = fd.open_window(scenario, state, ["maris", "league", "ridge"])
        self.assertNotIn("MARIS_FIRST_ONLY", json.dumps(window["packets"]["maris"]))
        self.assertNotIn("LEAGUE_FIRST_ONLY", json.dumps(window["packets"]["league"]))
        with TemporaryDirectory() as directory:
            root = Path(directory)
            runner.save(root / "checkpoint.json", state)
            journal = RoleHistory(scenario, root / "checkpoint.json", root / "roles.sqlite",
                                  source_revision="test", session_id="older-recall",
                                  player_actor="maris", pilot_support=True)
            journal.create()
            handles = journal.open_round("older", ["maris", "league", "ridge"])
            self.assertNotIn("maris", handles)  # staff approval must precede player-choice dispatch
            staff = journal.prepare_staff("older")
            self.assertIn("MARIS_FIRST_ONLY", staff["prompt"])  # existing full staff observation
            self.assertNotIn("LEAGUE_FIRST_ONLY", staff["prompt"])
            self.assertNotIn(pilot_support.RECALL_MARKER, staff["prompt"])
            brief = journal.request(staff, lambda _: {"briefing": "Review prior commitments."})
            with self.assertRaises(ValueError):
                journal.prepare_player_choice("older", "wrong")
            handles["maris"] = journal.prepare_player_choice("older", runner.digest(brief))
            self.assertIn("Review prior commitments.", handles["maris"]["prompt"])
            for actor, prefix, forbidden in (("maris", "MARIS", "LEAGUE"), ("league", "LEAGUE", "MARIS")):
                def transport(prompt):
                    base, recall = prompt.split(pilot_support.RECALL_MARKER, 1)
                    self.assertNotIn(prefix + "_FIRST_ONLY", base)
                    self.assertIn(prefix + "_FIRST_ONLY", recall)
                    self.assertNotIn(forbidden + "_FIRST_ONLY", prompt)
                    return {"packet_id": window["packets"][actor]["packet_id"],
                            "intent": "Honor " + prefix + "_FIRST_ONLY inspection commitment.",
                            "limits": [], "messages": []}
                response = journal.request(handles[actor], transport)
                self.assertIn(prefix + "_FIRST_ONLY", response["intent"])
                self.assertIn(prefix + "_FIRST_ONLY", json.dumps(journal.history(
                    "player" if actor == "maris" else "faction", actor)))
            self.assertNotIn("FIRST_ONLY", handles["ridge"]["prompt"])
            self.assertEqual(runner.digest(state), runner.digest(pilot.read_json(root / "checkpoint.json")))

    def test_persistence_relay_exports_journaled_prompt_only(self):
        import sqlite3
        with TemporaryDirectory() as directory:
            output = Path(directory) / "private"
            def answer(label):
                self.assertIn("Attest fresh isolated chat", label)
                prompts = list((output / "relay").glob("*-prompt.txt"))
                self.assertEqual(len(prompts), 1)
                self.assertIn("faction-bank", prompts[0].name)
                text = prompts[0].read_text()
                self.assertNotIn("inc:league", text)
                with sqlite3.connect(output / "roles.sqlite") as db:
                    row = db.execute("SELECT prompt,digest FROM exchanges WHERE status='dispatching'").fetchone()
                    self.assertEqual(row, (text, runner.digest(text)))
                return "stop"
            with patch.object(pilot, "complete_json") as local, patch.object(pilot, "endpoint") as endpoint:
                result = pilot.run("mock relay", output, months=1, source_revision="test",
                                   persistence=True, backend="chatgpt-relay",
                                   input_fn=answer, display=lambda _: None)
            local.assert_not_called()
            endpoint.assert_not_called()
            self.assertEqual(result["completed_months"], 0)
            self.assertEqual(result["status"], "stopped")

    def test_persistent_release_edit_requires_actual_recorded_intervention(self):
        from strategic.runtime import strategic_cycle as cycle
        from strategic.runtime.role_history import RoleHistory
        root = pilot.ROOT / "strategic/scenarios/qualification"
        scenario = pilot.read_json(root / pilot.SCENARIO)
        state = runner.initialize(scenario)
        state = runner.establish_context(scenario, state, runner.digest(state),
                                          pilot.read_json(root / pilot.OPENING))
        with TemporaryDirectory() as directory:
            root = Path(directory)
            runner.save(root / "checkpoint.json", state)
            journal = RoleHistory(scenario, root / "checkpoint.json", root / "roles.sqlite",
                                  source_revision="test", session_id="edit",
                                  player_actor="maris", pilot_support=True)
            journal.create()
            handle = journal.open_round("edit", ["league"])["league"]
            packet = json.loads(handle["prompt"].split("\n", 1)[1])
            journal.request(handle, lambda _: {"packet_id": packet["packet_id"],
                                              "intent": "Consider own service.", "limits": [], "messages": []})
            handle = journal.prepare_referee("edit")
            packet = json.loads(handle["prompt"].rsplit("\n", 1)[1])
            journal.request(handle, lambda _: {"exchange_id": packet["exchange_id"], "interactions": [],
                "actors": {"league": {"disposition": "proposed", "assessment": "Review means.",
                                    "proposed_terms": "Own service.", "evidence": ["intent:league"]}}})
            handle = journal.prepare_draft("edit")
            journal.request(handle, lambda _: {"kind": "unilateral", "actions": {}})
            args = (scenario, state, *journal.round_inputs("edit"))
            edited = cycle.prepare(*args, {"league": {"terms": "Own reviewed service.", "effects": []}})
            with self.assertRaises(ValueError):
                journal.prepare_authorizations("edit", "unilateral", edited, edited["release_id"])
            handles = journal.prepare_authorizations("edit", "unilateral", edited,
                                                     edited["release_id"], intervention_reason="Explicit edit.")
            self.assertEqual(set(handles), {"league"})
            with self.assertRaises(ValueError):
                journal.stage_round("edit", "guessed confirmation")
            self.assertEqual(runner.digest(state), runner.digest(pilot.read_json(root / "checkpoint.json")))

    def h51_transport(self, approve=True):
        """Synthetic transport; exercise exact real pilot prompt/receipt path."""
        from strategic.runtime import ferry_process as ferry, pilot_support

        def infer(prompt, model, base, timeout, *, max_tokens):
            canonical = prompt.split(pilot_support.RECALL_MARKER, 1)[0].split(
                "\nActor-local staff advice", 1)[0]
            self.assertNotIn(json.dumps(list(ferry.WEATHER)), prompt)
            if prompt.startswith("Return exactly one JSON object with key briefing"):
                self.assertNotIn("latent_obstruction", prompt)
                return {"briefing": "Consider dated operational reports and independent obligations."}
            if prompt.startswith("Act only as the named faction. Authorize"):
                packet = json.loads(canonical.rsplit("\n", 1)[1])
                self.assertEqual(packet["actor"], "towns")
                self.assertIn("crew_allocation", packet)
                self.assertNotIn("latent_obstruction", prompt)
                return {"packet_id": packet["packet_id"], "approved": approve,
                        "reason": "Independent synthetic consent response."}
            if prompt.startswith("Act only as the named faction"):
                packet = json.loads(canonical.split("\n", 1)[1])
                self.assertNotIn("latent_obstruction", prompt)
                return {"packet_id": packet["packet_id"],
                        "intent": "Allocate our crew to maintenance." if packet["actor"] == "towns" else None,
                        "limits": [], "messages": []}
            if prompt.startswith("Act as trusted Strategic GM. Draft"):
                self.assertIn("\"maintenance\":true", prompt)
                self.assertIn("latent_obstruction", prompt)
                return {"kind": "unilateral", "actions": {"towns": {"terms": "Use our crew; one service slot may be lost.",
                                                                       "effects": [], "maintenance": True}}}
            packet = json.loads(canonical.rsplit("\n", 1)[1])
            self.assertIn("latent_obstruction", packet["evidence_index"]["ferry:current"]["record"])
            return {"exchange_id": packet["exchange_id"], "interactions": [],
                    "actors": {a: {"disposition": "proposed" if a == "towns" else "restraint",
                                   "assessment": "Consider actual service constraints.",
                                   "proposed_terms": "Use own crew." if a == "towns" else None,
                                   "evidence": ["intent:towns"] if a == "towns" else []}
                               for a in packet["choices"]}}
        return infer

    def h51_operator(self):
        manual = iter([{"capacity": 5, "moved": 5, "queue_after": 5, "obstruction_after": 0},
                       {"capacity": 4, "moved": 4, "queue_after": 5, "obstruction_after": 0}])

        def answer(label):
            if label.startswith("Advance review"):
                return "advance"
            if label.startswith("Outstanding material response windows"):
                return "[]"
            if label.startswith("Basis for safe next"):
                return "Synthetic closed response window."
            if label.startswith("Record actual manual"):
                return "Tester hand calculation, synthetic fixture."
            if label.startswith("Independently calculated ferry"):
                return json.dumps(next(manual))
            return "yes"
        return answer

    def test_h51_both_arms_through_journaled_pilot(self):
        import sqlite3
        for arm in ("H5-D", "H5-E"):
            with self.subTest(arm=arm), TemporaryDirectory() as directory:
                output = Path(directory) / "private"
                with patch.object(pilot, "complete_json", side_effect=self.h51_transport()):
                    result = pilot.run("mock", output, months=2, source_revision="test",
                                       persistence=True, ferry_arm=arm,
                                       input_fn=self.h51_operator(), display=lambda _: None)
                self.assertEqual(result["completed_months"], 2)
                self.assertEqual(result["ferry_arm"], arm)
                self.assertEqual(result["requested_calls"], 20)
                self.assertFalse(result["campaign_terminal"])
                scenario = pilot.read_json(output / "scenario.json")
                state = pilot.read_json(output / "month-02.json")
                runner.verify_checkpoint(scenario, state)
                self.assertEqual(state["values"], {"ferry_queue": 5, "latent_obstruction": 0})
                self.assertEqual([r["maintenance"] for r in state["ferry_results"]], [1, 1])
                self.assertEqual(state, pilot.read_json(output / "working-checkpoint.json"))
                self.assertTrue((output / "month-02-pair").is_dir())
                trace = [json.loads(line) for line in (output / "private-trace.jsonl").read_text().splitlines()]
                self.assertEqual(len([r for r in trace if r["kind"] == "ferry_manual_input"]), 2 if arm == "H5-D" else 0)
                with sqlite3.connect(output / "roles.sqlite") as db:
                    rows = db.execute("SELECT prompt,digest FROM exchanges WHERE status='accepted'").fetchall()
                self.assertEqual(len(rows), 20)
                for r in trace:
                    if r["kind"] == "inference_input":
                        self.assertIn((r["prompt"], r["prompt_digest"]), rows)

    def test_tp1_tp2_persistent_both_arms_ordinary_speech_then_elapsed_month(self):
        import sqlite3
        from strategic.runtime import pilot_support
        claim = ("Synthetic discussion only; return to this at a later decision. " * 8)[:427]
        for arm in ("H5-D", "H5-E"):
            with self.subTest(arm=arm), TemporaryDirectory() as directory:
                output = Path(directory) / "private"
                base = self.h51_transport()
                operator = self.h51_operator()
                latest = []
                def infer(prompt, model, endpoint, timeout, *, max_tokens):
                    response = base(prompt, model, endpoint, timeout, max_tokens=max_tokens)
                    if prompt.startswith("Act only as the named faction") and "intent" in response:
                        packet = json.loads(prompt.split("\n", 1)[1].split(pilot_support.RECALL_MARKER, 1)[0].split("\nActor-local staff advice", 1)[0])
                        if packet["actor"] == "league":
                            response["messages"] = [{"recipients": ["ridge"], "claim": claim}]
                    elif "actors" in response and "exchange_id" in response:
                        response["actors"]["league"] = {"disposition": "communication_only",
                            "assessment": "Exploratory discussion.", "proposed_terms": None,
                            "evidence": ["intent:league"]}
                    return response
                def answer(label):
                    if label.startswith("Ordinary unconsidered speech"):
                        view = json.loads(latest[-1])
                        self.assertEqual(len(view["unconsidered_speech"]), 1)
                        item = view["unconsidered_speech"][0]
                        self.assertEqual(item["claim"], claim)
                        return json.dumps([{"id": item["id"], "recipient": item["recipient"],
                                            "reason": "No material commitment or deadline."}])
                    return operator(label)
                with patch.object(pilot, "complete_json", side_effect=infer):
                    result = pilot.run("mock", output, months=1, source_revision="test",
                                       persistence=True, ferry_arm=arm, material_speech_review=True,
                                       input_fn=answer, display=latest.append)
                self.assertEqual(result["completed_months"], 1)
                self.assertEqual(result["requested_calls"], 10)
                with sqlite3.connect(output / "roles.sqlite") as db:
                    self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                    receipt = json.loads(db.execute("SELECT receipt FROM transitions WHERE kind='advance'").fetchone()[0])
                    self.assertEqual(receipt["native_receipt"]["speech_dispositions"][0]["claim"], claim)
                scenario = pilot.read_json(output / "scenario.json")
                state = pilot.read_json(output / "month-01.json")
                runner.verify_checkpoint(scenario, state)
                self.assertEqual(state["minute"], scenario["turn_minutes"])
                self.assertEqual(len(state["ferry_results"]), 1)
                self.assertEqual([r["communication"]["claim"] for r in state["requests"]
                                  if r["origin"] == "communication"], [claim])

    def test_h52_grouped_constraints_pass_full_pilot_in_both_arms(self):
        # No actual private play text in the repository. This synthetic
        # transport reproduces the observed envelope size, not live choices.
        limit = ("Require actual consent; preserve reserves; respect independent access. " * 7)[:383] + "."
        for arm in ("H5-D", "H5-E"):
            with self.subTest(arm=arm), TemporaryDirectory() as directory:
                output = Path(directory) / "private"
                base = self.h51_transport()
                reached = []
                def infer(prompt, model, endpoint, timeout, *, max_tokens):
                    response = base(prompt, model, endpoint, timeout, max_tokens=max_tokens)
                    if prompt.startswith("Act only as the named faction") and "intent" in response:
                        packet = json.loads(prompt.split("\n", 1)[1].split("\nActor-local staff advice", 1)[0])
                        self.assertNotIn(limit, prompt)
                        if packet["actor"] == "ridge":
                            response["intent"] = "Explore negotiated access."
                            response["limits"] = [limit]
                        if packet["actor"] == "towns":
                            reached.append("towns")
                    elif "exchange_id" in response and "actors" in response:
                        packet = json.loads(prompt.rsplit("\n", 1)[1])
                        self.assertEqual(packet["choices"]["ridge"]["limits"], [limit])
                        response["actors"]["ridge"] = {"disposition": "blocked",
                            "assessment": "Requires a voluntary counterpart agreement; no agreement has been submitted.",
                            "proposed_terms": None, "evidence": ["intent:ridge"]}
                        reached.append("gm")
                    return response
                with patch.object(pilot, "complete_json", side_effect=infer):
                    result = pilot.run("mock", output, months=1, source_revision="test",
                                       persistence=True, ferry_arm=arm,
                                       input_fn=self.h51_operator(), display=lambda _: None)
                self.assertEqual(reached, ["towns", "gm"])
                self.assertEqual(result["completed_months"], 1)
                self.assertEqual(result["requested_calls"], 10)
                state = pilot.read_json(output / "month-01.json")
                scenario = pilot.read_json(output / "scenario.json")
                runner.verify_checkpoint(scenario, state)
                self.assertNotIn(limit, json.dumps(state))  # private condition did not become native truth

    def test_h52_factual_gm_citations_reach_draft_and_authorized_native_advance(self):
        for arm in ("H5-D", "H5-E"):
            with self.subTest(arm=arm), TemporaryDirectory() as directory:
                output = Path(directory) / "private"
                base = self.h51_transport()
                def infer(prompt, model, endpoint, timeout, *, max_tokens):
                    response = base(prompt, model, endpoint, timeout, max_tokens=max_tokens)
                    if "exchange_id" in response and "actors" in response:
                        response["actors"]["towns"]["evidence"] = ["detail:inc:ferry_crew"]
                        response["interactions"] = [{"actors": ["towns", "ridge"],
                            "assessment": "Consider a possible shared service interest.",
                            "possible_consequence": "Later discussions, not guaranteed.",
                            "evidence": ["detail:inc:ferry_service"]}]
                    if prompt.startswith("Act as trusted Strategic GM. Draft"):
                        packet = json.loads(prompt.rsplit("\n", 1)[1])
                        self.assertEqual(packet["review"]["host_choice_bindings"], {
                            "actors": {"towns": ["intent:towns"]},
                            "interactions": {"0": ["intent:ridge", "intent:towns"]}})
                        self.assertIn("identity provenance only", prompt)
                    if prompt.startswith("Act only as the named faction. Authorize"):
                        self.assertNotIn("host_choice_bindings", prompt)
                        self.assertNotIn("intent:ridge", prompt)
                    return response
                with patch.object(pilot, "complete_json", side_effect=infer):
                    result = pilot.run("mock", output, months=1, source_revision="test",
                                       persistence=True, ferry_arm=arm,
                                       input_fn=self.h51_operator(), display=lambda _: None)
                self.assertEqual(result["completed_months"], 1)
                self.assertEqual(result["requested_calls"], 10)
                scenario = pilot.read_json(output / "scenario.json")
                state = pilot.read_json(output / "month-01.json")
                runner.verify_checkpoint(scenario, state)
                self.assertEqual(state["ferry_results"][0]["maintenance"], 1)
                trace = [json.loads(line) for line in (output / "private-trace.jsonl").read_text().splitlines()]
                original = next(r["response"] for r in trace if r["kind"] == "inference_output" and r["role"] == "gm_interaction")
                checked = next(r["review"] for r in trace if r["kind"] == "interaction_review")
                self.assertEqual(original["actors"]["towns"]["evidence"], checked["actors"]["towns"]["evidence"])
                self.assertNotIn("host_choice_bindings", original)
                self.assertIn("host_choice_bindings", checked)

    def test_h51_pilot_refusal_does_not_authorize_or_advance(self):
        with TemporaryDirectory() as directory:
            output = Path(directory) / "private"
            with patch.object(pilot, "complete_json", side_effect=self.h51_transport(False)):
                result = pilot.run("mock", output, months=1, source_revision="test",
                                   persistence=True, ferry_arm="H5-E",
                                   input_fn=self.h51_operator(), display=lambda _: None)
            self.assertEqual(result["completed_months"], 0)
            self.assertEqual(result["status"], "stopped")
            state = pilot.read_json(output / "working-checkpoint.json")
            self.assertFalse(state["ferry_results"])
            self.assertFalse(any(r["origin"] == "ferry_maintenance" for r in state["requests"]))

    def test_ic1_actual_independent_occurrence_charter_cost_and_expiry(self):
        """Three real native intervals, synthetic isolated role responses only."""
        import sqlite3
        from strategic.runtime import (ferry_process as ferry, faction_dynamics as afd,
                                       pilot_support as support, strategic_cycle as cycle,
                                       strategic_occurrence as occurrence, role_doctrine as doctrine)
        from strategic.runtime.observations import observe
        report = "The navigation office closed the auxiliary berth for a month-long inspection."
        secret = "Private contractor inquiry and confidential survey findings."
        speech = "The auxiliary berth closure warrants alternative inland routing; discuss access."
        event = {"label": "Auxiliary berth inspection", "truth": secret, "report": report,
                 "audience": ["towns", "maris"], "basis": "Independent navigation office inspection.",
                 "capacity_delta": -3, "charter_offer": True}
        outcomes, final_revisions = {}, {}
        for compact, accept in ((False, True), (False, False), (True, True), (True, False)):
            with self.subTest(accept=accept, compact=compact), TemporaryDirectory() as directory:
                output = Path(directory) / "private"
                occurrence_calls, authorizations, milestones = [], [], []
                current_minute = [0]
                round_actors = []
                staff_count = [0]

                def parse(prompt):
                    return json.loads(prompt.split(support.RECALL_MARKER, 1)[0].split(
                        cycle.REFUSAL_MARKER, 1)[0].split(afd.MARKER, 1)[0].split(
                        "\nActor-local staff advice", 1)[0].splitlines()[-1])

                def infer(prompt, model, base, timeout, *, max_tokens, usage_callback=None):
                    if compact:
                        self.assertIsNotNone(usage_callback)
                        usage_callback({"prompt_tokens": 100, "completion_tokens": 10})
                    else:
                        self.assertIsNone(usage_callback)
                    if prompt.startswith("Act as independent Strategic world GM"):
                        packet = parse(prompt)
                        self.assertIn(doctrine.GM_EXTREME, prompt)
                        self.assertNotIn("choices", packet)
                        self.assertNotIn("weather", packet.get("ferry_process", {}))
                        self.assertNotIn(json.dumps(list(ferry.WEATHER)), prompt)
                        occurrence_calls.append(packet["minute"])
                        if packet["minute"] == 86400:
                            self.assertEqual(packet["prior_occurrences"][0]["truth"], secret)
                        return {"packet_id": packet["packet_id"],
                                "occurrence": event if packet["minute"] == 43200 else None}
                    if prompt.startswith("Return exactly one JSON object with key briefing"):
                        staff_count[0] += 1
                        self.assertNotIn(secret, prompt)
                        self.assertNotIn('"towns_treasury"', prompt)
                        if staff_count[0] == 2:
                            self.assertIn(report, prompt)
                        return {"briefing": "Consider scoped dated reports and independent obligations."}
                    if prompt.startswith("Act only as the named faction. Authorize"):
                        packet = parse(prompt)
                        self.assertEqual(packet["actor"], "towns")
                        self.assertIn("charter_allocation", packet)
                        self.assertIn("10", packet["charter_allocation"]["description"])
                        self.assertIn(doctrine.NPC_RUTHLESS, prompt)
                        self.assertNotIn(secret, prompt)
                        authorizations.append(packet["packet_id"])
                        return {"packet_id": packet["packet_id"], "approved": accept,
                                "reason": "Own credit expenditure reviewed." if accept else "Preserve own reserve."}
                    if prompt.startswith("Act only as the named faction"):
                        packet = parse(prompt)
                        actor, view = packet["actor"], packet["observation"]
                        minute = view["minute"]
                        self.assertNotIn(secret, prompt)
                        self.assertNotIn("evidence_ref", prompt)
                        if actor != "towns":
                            self.assertNotIn('"towns_treasury"', prompt)
                            self.assertNotIn("Spend 10 of the Towns", prompt)
                        response = {"packet_id": packet["packet_id"], "intent": None,
                                    "limits": [], "messages": []}
                        if minute == 43200 and actor == "towns":
                            self.assertIn(report, prompt)
                            self.assertIn(ferry.CHARTER, view["available_requests"])
                            self.assertTrue(view["ferry_service"]["charter_affordable"])
                            response["intent"] = "Purchase the independent charter for 10 own credits this interval."
                        elif minute == 43200 and actor == "maris":
                            self.assertIn(report, prompt)
                            response["messages"] = [{"recipients": ["ridge"], "claim": speech}]
                        elif minute == 86400 and actor == "towns":
                            self.assertNotIn(ferry.CHARTER, view["available_requests"])
                            self.assertIsNone(view["ferry_service"]["charter_offer"])
                            self.assertEqual(view["values"][ferry.TREASURY], 20 if accept else 30)
                        if actor != "maris":
                            response["policy_response"] = {"disposition": "adapt" if response["intent"] else "decline",
                                "reason": "Act on currently observed own means."}
                        return response
                    if prompt.startswith("Act as trusted Strategic GM. Draft"):
                        packet = parse(prompt)["exchange"]
                        if compact:
                            self.assertIn("Runtime-owned establishment records", prompt)
                            self.assertIn("inc:world_occurrence_", prompt)
                            self.assertTrue(all(isinstance(c, str) for c in packet["choices"].values()))
                        if packet["minute"] == 43200 and "towns" in packet["choices"]:
                            self.assertIn('"charter":true', prompt)
                            return {"kind": "unilateral", "actions": {"towns": {
                                "terms": "Spend 10 own credits for up to two additional slots; no guaranteed crossing.",
                                "effects": [], "charter": True}}}
                        return {"kind": "unilateral", "actions": {}}
                    packet = parse(prompt)
                    current_minute[0] = packet["minute"]
                    round_actors.append((packet["minute"], sorted(packet["choices"])))
                    if packet["minute"] == 43200 and "towns" in packet["choices"]:
                        self.assertIn(secret, prompt)
                        self.assertIn("charter_available", prompt)
                    choices = packet["choices"]
                    if compact:
                        self.assertIn("Private compact referee packet", prompt)
                        choices = {a: packet["evidence_index"][ref]["choice"] for a, ref in choices.items()}
                    return {"exchange_id": packet["exchange_id"], "interactions": [],
                            "actors": {a: {"disposition": "proposed" if c["intent"] else
                                           ("communication_only" if c["messages"] else "restraint"),
                                           "assessment": "Review actual means and material exposure.",
                                           "proposed_terms": "Purchase own external charter." if c["intent"] else None,
                                           "evidence": ["intent:" + a] if c["intent"] else []}
                                       for a, c in choices.items()}}

                def operator(label):
                    if label.startswith("Advance review"):
                        if current_minute[0] == 43200 and "towns" in round_actors[-1][1]:
                            return "round"
                        return "advance"
                    if label.startswith("Actors needing a fresh decision"):
                        return '["ridge"]'
                    if label.startswith("Ordinary unconsidered speech"):
                        return "[]"
                    return self.h51_operator()(label)

                with patch.object(pilot, "complete_json", side_effect=infer):
                    result = pilot.run("mock", output, months=3, source_revision="test",
                                       persistence=True, ferry_arm="H5-E", material_speech_review=True,
                                       faction_dynamics=True, high_volatility=True, ruthless_npcs=True,
                                       nonterminal_refusal=True, independent_occurrences=True, compact_context=compact,
                                       input_fn=operator, display=milestones.append)
                self.assertEqual(result["completed_months"], 3)
                from strategic.runtime import strategic_interaction as gm
                self.assertEqual(result.get("context_policy"), gm.COMPACT_POLICY if compact else None)
                trace = [json.loads(line) for line in (output / "private-trace.jsonl").read_text().splitlines()]
                actual_prompts = {row["prompt_digest"]: row["prompt"] for row in trace
                                  if row["kind"] == "inference_input"}
                if compact:
                    self.assertTrue(all(row["provider_usage"] == {"prompt_tokens": 100, "completion_tokens": 10}
                                        for row in trace if row["kind"] == "inference_output"))
                    self.assertTrue(all(row["parsed_response_bytes"] > 0
                                        for row in trace if row["kind"] == "inference_output"))
                self.assertEqual(result["reviewed_occurrence_boundaries"], 2)
                self.assertEqual(result["admitted_occurrences"], 1)
                self.assertEqual(result["resolved_declined_rounds"], int(not accept))
                self.assertEqual(occurrence_calls, [43200, 86400])
                self.assertEqual(len(authorizations), 1)
                s0 = pilot.read_json(output / "scenario.json")
                state = pilot.read_json(output / "month-03.json")
                month2 = pilot.read_json(output / "month-02.json")
                opening = pilot.read_json(output / "month-01.json")
                staged = pilot.read_json(output / "month-02-occurrence-detached.json")
                runner.verify_checkpoint(s0, state)
                self.assertEqual(staged["minute"], opening["minute"])
                self.assertEqual(staged["values"], opening["values"])
                self.assertEqual(staged["ledger"], opening["ledger"])
                self.assertTrue(ferry.charter_available(s0, staged))
                with self.assertRaises(ValueError):
                    runner.submit_request(s0, staged, "towns", {"action": ferry.CHARTER})
                with self.assertRaises(ValueError):
                    ferry.append_charter(s0, staged, "maris", "a" * 64)
                self.assertEqual(month2["ferry_results"][1]["external_capacity_delta"], -3)
                self.assertEqual(month2["ferry_results"][1]["charter"], accept)
                self.assertEqual(month2["ferry_results"][1]["charter_cost"], 10 if accept else 0)
                self.assertEqual(state["ferry_results"][2]["external_capacity_delta"], 0)
                self.assertFalse(state["ferry_results"][2]["charter"])
                self.assertEqual(state["values"][ferry.TREASURY], 20 if accept else 30)
                debits = [r for r in state["ledger"] if r["key"] == ferry.TREASURY]
                self.assertEqual([r["delta"] for r in debits], [-10] if accept else [])
                self.assertEqual(month2["ferry_results"][1]["moved"], 4 if accept else 2)
                self.assertTrue(any(r.get("communication", {}).get("claim") == speech for r in state["requests"]))
                for actor in s0["actors"]:
                    view = observe(s0, staged, actor)
                    self.assertNotIn(secret, json.dumps(view))
                    self.assertEqual(report in json.dumps(view), actor in ("maris", "towns"))
                    self.assertEqual(ferry.TREASURY in view["values"], actor == "towns")
                with sqlite3.connect(output / "roles.sqlite") as db:
                    for phase, packet, prompt, digest in db.execute(
                            "SELECT phase,packet,prompt,digest FROM exchanges WHERE phase IN ('referee','draft')"):
                        self.assertEqual(actual_prompts[digest], prompt)
                        native = json.loads(packet)
                        if phase == "draft":
                            native = native["exchange"]
                        self.assertTrue(all(isinstance(c, dict) for c in native["choices"].values()))
                    identity = json.loads(db.execute("SELECT identity FROM binding").fetchone()[0])
                    self.assertEqual(identity.get("context_policy"), gm.COMPACT_POLICY if compact else None)
                    data = db.execute("SELECT status,row FROM rounds WHERE minute=43200 ORDER BY seq").fetchall()
                    self.assertEqual(data[0][0], "occurrence")
                    self.assertEqual(data[1][0], "admitted" if accept else "declined")
                    rows = [json.loads(row) for _, row in data]
                    self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                if compact:
                    from strategic.runtime.role_history import RoleHistory
                    modes = dict(source_revision="test", session_id=result["journal_session"],
                                 player_actor="maris", pilot_support=True, faction_dynamics=True,
                                 high_volatility=True, ruthless_npcs=True, nonterminal_refusal=True)
                    legacy = RoleHistory(s0, output / "working-checkpoint.json",
                                         output / "roles.sqlite", **modes)
                    with self.assertRaisesRegex(ValueError, "identity/source mismatch"):
                        legacy.reconcile()
                    history = RoleHistory(s0, output / "working-checkpoint.json",
                                          output / "roles.sqlite", compact_context=True, **modes)
                    fork = history.fork(output / "month-03-pair", output / "fork.json",
                                        output / "fork.sqlite", session_id="compact-fork")
                    self.assertEqual(fork.identity["context_policy"], gm.COMPACT_POLICY)
                    self.assertEqual(runner.digest(pilot.read_json(output / "fork.json")), runner.digest(state))
                review = cycle.review_advance(s0, opening, rows, required_actors=sorted(s0["actors"]),
                                              response_windows=[], basis="Reviewed.", deferred_speech=[])
                replay = cycle.confirm_advance(s0, opening, rows, required_actors=sorted(s0["actors"]),
                                                response_windows=[], basis="Reviewed.", deferred_speech=[],
                                                advance_id=review["advance_id"])
                self.assertEqual(replay["checkpoint"], month2)
                for wrong in (rows[1:], [rows[0], *rows], [rows[1], rows[0], *rows[2:]]):
                    with self.assertRaises(ValueError):
                        cycle.review_advance(s0, opening, wrong, required_actors=sorted(s0["actors"]),
                                             response_windows=[], basis="Reviewed.", deferred_speech=[])
                outcomes[compact, accept] = (month2["values"][ferry.Q], month2["values"][ferry.TREASURY])
                final_revisions[compact, accept] = runner.digest(state)
        for compact in (False, True):
            self.assertEqual(outcomes[compact, True], (4, 20))
            self.assertEqual(outcomes[compact, False], (6, 30))
        for accept in (True, False):
            self.assertEqual(final_revisions[False, accept], final_revisions[True, accept])

    def test_afd2_tp3a_actual_pilot_payment_and_timed_inspection(self):
        """Synthetic exact role replies, actual native accounting and journaled advance."""
        import sqlite3
        from strategic.runtime import (ferry_process as ferry, ferry_undertakings as u,
                                       faction_dynamics as afd, pilot_support as support,
                                       strategic_cycle as cycle, strategic_settlement as settlement,
                                       strategic_interaction as gm)
        from strategic.runtime.observations import observe
        event = {"label": "Channel obstruction", "truth": "Private obstruction change.",
                 "report": "Ferry service disrupted; independent charter offered.", "audience": ["towns"],
                 "basis": "Synthetic independent operator report.", "capacity_delta": -3, "charter_offer": True}
        for accept in (True, False):
            with self.subTest(accept=accept), TemporaryDirectory() as directory:
                output = Path(directory) / "private"
                stats = []
                def parse(prompt):
                    return json.loads(prompt.split(support.RECALL_MARKER, 1)[0].split(
                        cycle.REFUSAL_MARKER, 1)[0].split(afd.MARKER, 1)[0].split(
                        "\nActor-local staff advice", 1)[0].splitlines()[-1])

                def infer(prompt, model, base, timeout, *, max_tokens, usage_callback=None):
                    if prompt.startswith("Act as independent Strategic world GM"):
                        data = parse(prompt)
                        return {"packet_id": data["packet_id"],
                                "occurrence": event if data["minute"] == 43200 else None}
                    if prompt.startswith("Return exactly one JSON object with key briefing"):
                        self.assertNotIn('"channel_condition"', prompt)
                        self.assertNotIn('"guild_treasury"', prompt)
                        return {"briefing": "Review the dated scoped information."}
                    if prompt.startswith("Act only as the named faction. Authorize"):
                        data = parse(prompt)
                        self.assertEqual(data["actor"], "towns")
                        if "charter_allocation" in data:
                            self.assertIn("Share the actual paid charter invoice", prompt)
                        else:
                            self.assertIn("crew_allocation", data)
                        return {"packet_id": data["packet_id"], "approved": True, "reason": "Actual own allocation terms."}
                    if prompt.startswith("Act only as the named faction. Decide whether"):
                        data = parse(prompt)
                        contract = data["offer"]["undertaking"]
                        self.assertIn("exact amount", prompt)
                        stats.append((contract["kind"], data["actor"]))
                        return {"packet_id": data["packet_id"], "approved": accept or data["actor"] == "towns",
                                "reason": "Exact terms acceptable." if accept or data["actor"] == "towns"
                                else "Preserve own resources; decline."}
                    if prompt.startswith("Act only as the named faction"):
                        data = parse(prompt)
                        actor, view = data["actor"], data["observation"]
                        month = view["minute"] // 43200 + 1
                        if actor not in ("guild", "towns"):
                            self.assertNotIn('"channel_condition"', prompt)
                        if actor not in ("maris", "towns"):
                            self.assertNotIn('"charter_invoices"', prompt)
                        if actor != "guild":
                            self.assertNotIn('"guild_treasury"', prompt)
                        if actor != "maris":
                            self.assertNotIn('"maris_treasury"', prompt)
                        response = {"packet_id": data["packet_id"], "intent": None, "limits": [], "messages": []}
                        if month == 2 and actor == "towns":
                            response["intent"] = "Buy offered charter from own funds and share the paid invoice."
                        if month == 3 and actor == "towns":
                            self.assertIn({"kind": u.REIMBURSE, "invoice_month": 2},
                                          view["consequential_undertakings"]["available_contracts"])
                            response["intent"] = "Request a voluntary five-credit partial contribution from Maris toward our paid month-two invoice."
                        if month == 4 and actor == "guild":
                            self.assertIn({"kind": u.INSPECT},
                                          view["consequential_undertakings"]["available_contracts"])
                            response["intent"] = "Spend three own credits on the independent channel inspection with Towns permission."
                        if month == 5 and actor == "towns":
                            found = view["consequential_undertakings"]["inspection"]
                            self.assertEqual(bool(found), accept)
                            if accept:
                                self.assertEqual(found[0]["status"], "completed")
                                self.assertEqual(found[0]["finding"]["minute"], 172800)
                                if found[0]["finding"]["channel_condition"] != "clear":
                                    response["intent"] = "Use own routine crew for maintenance in light of the dated inspection."
                        if actor != "maris":
                            response["policy_response"] = {"disposition": "adapt" if response["intent"] else "decline",
                                                           "reason": "Act on known institution-specific evidence."}
                        return response
                    if prompt.startswith("Act as trusted Strategic GM. Draft"):
                        data = parse(prompt)["exchange"]
                        month = data["minute"] // 43200 + 1
                        self.assertIn("native contract generates exact reviewed terms", prompt)
                        if month == 2:
                            return {"kind": "unilateral", "actions": {"towns": {
                                "terms": "Spend 10 own credits, potential two additional slots; report paid invoice to Maris on completion.",
                                "effects": [], "charter": True}}}
                        if month == 3:
                            return {"kind": "settlement", "offer": {"id": "inc:voluntary_recovery", "initiator": "towns",
                                     "parties": ["maris", "towns"], "undertaking": {"kind": u.REIMBURSE, "invoice_month": 2}}}
                        if month == 4:
                            return {"kind": "settlement", "offer": {"id": "inc:agreed_inspection", "initiator": "guild",
                                     "parties": ["guild", "towns"], "undertaking": {"kind": u.INSPECT}}}
                        if month == 5 and accept:
                            choice = data["evidence_index"]["intent:towns"]["choice"]
                            if choice["intent"]:
                                return {"kind": "unilateral", "actions": {"towns": {
                                    "terms": "Allocate own crew; potential lost service slot.", "effects": [], "maintenance": True}}}
                        return {"kind": "unilateral", "actions": {}}
                    data = parse(prompt)
                    choices = {a: data["evidence_index"][ref]["choice"] for a, ref in data["choices"].items()}
                    return {"exchange_id": data["exchange_id"], "interactions": [],
                            "actors": {a: {"disposition": "proposed" if c["intent"] else "restraint",
                                           "assessment": "Review scoped evidence and actual means.",
                                           "proposed_terms": c["intent"] if c["intent"] else None,
                                           "evidence": ["intent:" + a, "ferry:current"] if c["intent"] else []}
                                       for a, c in choices.items()}}

                with patch.object(pilot, "complete_json", side_effect=infer):
                    result = pilot.run("mock", output, months=5, source_revision="test", persistence=True,
                                       ferry_arm="H5-E", material_speech_review=True, faction_dynamics=True,
                                       high_volatility=True, ruthless_npcs=True, nonterminal_refusal=True,
                                       independent_occurrences=True, compact_context=True, consequential_undertakings=True,
                                       input_fn=lambda label: "[]" if label.startswith("Ordinary unconsidered speech") else self.h51_operator()(label),
                                       display=lambda _: None)
                self.assertEqual(result["completed_months"], 5)
                self.assertEqual(result["undertaking_policy"], u.POLICY)
                self.assertEqual(result["resolved_declined_rounds"], 0 if accept else 2)
                self.assertEqual(stats, [(u.REIMBURSE, "maris"), (u.REIMBURSE, "towns"),
                                         (u.INSPECT, "guild"), (u.INSPECT, "towns")])
                s = pilot.read_json(output / "scenario.json")
                m2 = pilot.read_json(output / "month-02.json")
                pending_m3 = pilot.read_json(output / "month-03-round-01-detached.json")
                m3 = pilot.read_json(output / "month-03.json")
                pending_m4 = pilot.read_json(output / "month-04-round-01-detached.json")
                m4 = pilot.read_json(output / "month-04.json")
                state = pilot.read_json(output / "month-05.json")
                for checkpoint in (m2, pending_m3, m3, pending_m4, m4, state):
                    runner.verify_checkpoint(s, checkpoint)
                self.assertEqual(m2["values"][u.TOWNS], 20)
                self.assertEqual(pending_m3["values"], m2["values"])
                self.assertEqual(m3["values"][u.MARIS], 75 if accept else 80)
                self.assertEqual(m3["values"][u.TOWNS], 25 if accept else 20)
                self.assertEqual(pending_m4["values"][u.GUILD], 25)
                self.assertEqual(m4["values"][u.GUILD], 22 if accept else 25)
                rows = [r for r in state["requests"] if r.get("origin") == u.ORIGIN]
                self.assertEqual(len(rows), 2 if accept else 0)
                self.assertEqual(not any(c["id"] == "recover_charter" for c in afd.assess(
                    s, m3, "towns", player="maris")["candidates"]), accept)
                for actor in s["actors"]:
                    view = observe(s, m4, actor)
                    self.assertEqual("channel_condition" in json.dumps(view), accept and actor in ("guild", "towns"))
                    self.assertEqual("charter_invoices" in json.dumps(view), actor in ("maris", "towns"))
                if accept:
                    self.assertEqual(rows[0]["fulfillment"], "stock_transferred")
                    self.assertEqual(rows[1]["fulfillment"], "stock_expended")
                    for row, expected in ((rows[0], [(u.MARIS, -5), (u.TOWNS, 5)]),
                                          (rows[1], [(u.GUILD, -3)])):
                        self.assertEqual([(e["key"], e["delta"]) for e in state["ledger"]
                                          if e["id"] == "stock-request:" + str(row["sequence"]) + ":" + e["key"]], expected)

                    self.assertNotIn("finding", next(r for r in pending_m4["requests"] if r.get("action") == u.INSPECT))
                    self.assertEqual(rows[1]["finding"]["minute"], 172800)
                    self.assertEqual(state["ferry_results"][4]["maintenance"], 1)
                else:
                    self.assertEqual(state["ferry_results"][4]["maintenance"], 0)
                for owner, action in (("maris", u.REIMBURSE), ("guild", u.INSPECT)):
                    with self.assertRaisesRegex(ValueError, "consented settlement"):
                        runner.submit_request(s, state, owner, {"action": action})
                with sqlite3.connect(output / "roles.sqlite") as db:
                    identity = json.loads(db.execute("SELECT identity FROM binding").fetchone()[0])
                    self.assertEqual(identity["undertaking_policy"], u.POLICY)
                    self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                    records = [json.loads(row) for row, in db.execute("SELECT row FROM rounds WHERE status='admitted'")]
                    if accept:
                        row = next(r for r in records if r["kind"] == "settlement")
                        offer = row["release"]["offer"]
                        self.assertEqual(offer["undertaking"], {"kind": u.REIMBURSE, "invoice_month": 2})
                        self.assertIn("5 credits", offer["terms"])
                        prior = pilot.read_json(output / "month-03-occurrence-detached.json")
                        args = (s, prior, row["window"], row["choices"], row["exchange"], row["proposal"])
                        # No fictional invoice, changed payer/terms, unconsented party,
                        # or runtime-owned identity can become a scheduled transfer.
                        for altered in (
                                {**offer, "undertaking": {"kind": u.REIMBURSE, "invoice_month": 99}},
                                {**offer, "parties": ["maris", "ridge", "towns"]},
                                {**offer, "terms": "Maris pays only 2 credits."},
                                {**offer, "id": "inc:v4_policy_test"}):
                            with self.assertRaises(ValueError):
                                settlement.prepare(*args, altered)
                        with self.assertRaises(ValueError):
                            settlement.confirm(*args, row["release"], row["approve"],
                                               {"towns": row["responses"]["towns"]}, row["confirmation_id"])
                        denied = {**row["responses"], "maris": {**row["responses"]["maris"], "approved": False}}
                        with self.assertRaises(ValueError):
                            settlement.confirm(*args, row["release"], row["approve"], denied, row["confirmation_id"])
                        with self.assertRaises(ValueError):
                            settlement.confirm(s, state, row["window"], row["choices"], row["exchange"],
                                               row["proposal"], row["release"], row["approve"], row["responses"],
                                               row["confirmation_id"])
                        self.assertNotIn({"kind": u.REIMBURSE, "invoice_month": 2}, u.options(s, state))
                        self.assertNotIn({"kind": u.INSPECT}, u.options(s, state))
                        # Counterpart liquidity is private even if a prospective
                        # recipient sees a scoped eligible invoice.
                        low = json.loads(json.dumps(prior))
                        low["values"][u.MARIS] = 20
                        self.assertNotIn({"kind": u.REIMBURSE, "invoice_month": 2}, u.options(s, low))
                        self.assertIn({"kind": u.REIMBURSE, "invoice_month": 2}, u.options(s, low, actor="towns"))
                        self.assertNotIn(u.MARIS, json.dumps(u.actor_view(s, low, "towns")))
                        tampered = json.loads(json.dumps(state))
                        next(r for r in tampered["requests"] if r.get("action") == u.INSPECT)["finding"]["channel_condition"] = "fabricated"
                        with self.assertRaises(ValueError):
                            runner.verify_checkpoint(s, tampered)

    def test_ic1_invalid_or_uncertain_occurrence_stops_before_fresh_choices(self):
        import sqlite3
        from strategic.runtime import ferry_process as ferry
        for fault in ("invalid", "timeout"):
            with self.subTest(fault=fault), TemporaryDirectory() as directory:
                output = Path(directory) / "private"
                ordinary = self.h51_transport(False)
                def infer(prompt, model, base, timeout, *, max_tokens):
                    if prompt.startswith("Act as independent Strategic world GM"):
                        if fault == "timeout":
                            raise TimeoutError("uncertain occurrence delivery")
                        return {"packet_id": "wrong", "occurrence": None}
                    return ordinary(prompt, model, base, timeout, max_tokens=max_tokens)
                def answer(label):
                    if label.startswith("Ordinary unconsidered speech"):
                        return "[]"
                    return self.h51_operator()(label)
                with patch.object(pilot, "complete_json", side_effect=infer):
                    with self.assertRaises(TimeoutError if fault == "timeout" else ValueError):
                        pilot.run("mock", output, months=2, source_revision="test", persistence=True,
                                  ferry_arm="H5-E", material_speech_review=True, nonterminal_refusal=True,
                                  independent_occurrences=True, input_fn=answer, display=lambda _: None)
                result = pilot.read_json(output / "result.json")
                self.assertEqual(result["completed_months"], 1)
                self.assertEqual(result["reviewed_occurrence_boundaries"], 0)
                self.assertEqual(result["admitted_occurrences"], 0)
                state = pilot.read_json(output / "working-checkpoint.json")
                self.assertEqual(state, pilot.read_json(output / "month-01.json"))
                self.assertFalse(any(r["origin"] == ferry.OCCURRENCE for r in state["requests"]))
                with sqlite3.connect(output / "roles.sqlite") as db:
                    self.assertEqual(db.execute("SELECT phase FROM exchanges e JOIN rounds r "
                        "ON e.round_id=r.id WHERE r.minute=43200").fetchall(), [("occurrence",)])

    def test_ic1_occurrence_scope_authority_and_interrupted_save(self):
        from copy import deepcopy
        from strategic.runtime import ferry_process as ferry, strategic_occurrence as occurrence
        from strategic.runtime.role_history import RoleHistory
        from strategic.runtime.observations import observe
        root = pilot.ROOT / "strategic/scenarios/qualification"
        base, initial = pilot.read_json(root / pilot.SCENARIO), pilot.read_json(root / pilot.OPENING)
        s = ferry.derive(base, "H5-E", independent_occurrences=True)
        a = runner.initialize(s)
        for record in (initial, ferry.opening_extension(initial, s)):
            a = runner.establish_context(s, a, runner.digest(a), record)
        with self.assertRaises(ValueError):
            occurrence.packet(s, a)
        a = runner.advance(s, a)
        with self.assertRaises(ValueError):
            runner.advance(s, a)
        packet = occurrence.packet(s, a)
        event = {"label": "Independent news", "truth": "Confidential private occurrence.",
                 "report": None, "audience": [], "basis": "Not yet known to any institution.",
                 "capacity_delta": 0, "charter_offer": False}
        response = {"packet_id": packet["packet_id"], "occurrence": event}
        for invalid in ({**event, "capacity_delta": 1}, {**event, "charter_offer": True},
                        {**event, "capacity_delta": True}, {**event, "audience": ["unknown"]},
                        {**event, "report": "Leaked secret."}):
            with self.assertRaises(ValueError):
                occurrence.review(s, a, packet, {"packet_id": packet["packet_id"], "occurrence": invalid})
        with TemporaryDirectory() as directory:
            p = Path(directory)
            runner.save(p / "checkpoint.json", a)
            opts = dict(source_revision="test", session_id="ic1", player_actor="maris", pilot_support=True,
                        nonterminal_refusal=True, high_volatility=True)
            j = RoleHistory(s, p / "checkpoint.json", p / "roles.sqlite", **opts)
            j.create()
            with self.assertRaisesRegex(ValueError, "before actor decisions"):
                j.open_round("premature", ["ridge"])
            handle = j.prepare_occurrence("world")
            self.assertEqual(handle, j.prepare_occurrence("world"))
            with self.assertRaises(ValueError):
                j.prepare_occurrence("duplicate")
            j.request(handle, lambda _: response)
            receipt = occurrence.review(s, a, packet, response)
            with self.assertRaises(ValueError):
                j.stage_occurrence("world", "wrong")
            j.stage_occurrence("world", receipt["confirmation_id"])
            self.assertEqual(j.reconcile(), "pending")
            candidate = j.pending_candidate()
            self.assertEqual(candidate["values"], a["values"])
            with self.assertRaises(ValueError):
                runner.establish_context(s, candidate, runner.digest(candidate), {"details": [{
                    "id": "inc:world_occurrence_fake", "kind": "setting_detail", "label": "Forged",
                    "description": "Not an occurrence.", "audience": ["maris"], "basis": "Forged."}]})
            for actor in s["actors"]:
                self.assertNotIn(event["truth"], json.dumps(observe(s, candidate, actor)))
            runner.save(p / "checkpoint.json", candidate)
            j = RoleHistory(s, p / "checkpoint.json", p / "roles.sqlite", **opts)
            self.assertEqual(j.reconcile(), "occurrence")
            self.assertEqual(j.reconcile(), "settled")
            with self.assertRaises(ValueError):
                j.prepare_occurrence("again")
            with self.assertRaises(ValueError):
                runner.submit_request(s, candidate, "towns", {"action": ferry.CHARTER})
            with self.assertRaises(ValueError):
                ferry.append_charter(s, candidate, "towns", "a" * 64)
            altered = deepcopy(candidate)
            altered["requests"][-1]["occurrence"]["truth"] = "Altered fact."
            with self.assertRaises(ValueError):
                runner.verify_checkpoint(s, altered)
            backup = j.backup(p / "pair")
            fork = j.fork(backup, p / "fork.json", p / "fork.sqlite", session_id="fork")
            self.assertEqual(fork.identity["occurrence_policy"], ferry.OCCURRENCE_POLICY)
            h = fork.open_round("first-real-choice", ["ridge"])["ridge"]
            self.assertNotIn(event["truth"], h["prompt"])

    def test_nr1_refused_maintenance_advances_without_allocation(self):
        import sqlite3
        from strategic.runtime import strategic_cycle as cycle
        from strategic.runtime.observations import observe
        with TemporaryDirectory() as directory:
            output = Path(directory) / "private"
            def answer(label):
                if label.startswith("Ordinary unconsidered speech"):
                    return "[]"
                return self.h51_operator()(label)
            with patch.object(pilot, "complete_json", side_effect=self.h51_transport(False)):
                result = pilot.run("mock", output, months=1, source_revision="test",
                                   persistence=True, ferry_arm="H5-E", material_speech_review=True,
                                   nonterminal_refusal=True, input_fn=answer, display=lambda _: None)
            self.assertEqual(result["completed_months"], 1)
            self.assertEqual(result["resolved_declined_rounds"], 1)
            self.assertEqual(result["refusal_policy"], cycle.REFUSAL_POLICY)
            state, scenario = [pilot.read_json(output / path) for path in ("month-01.json", "scenario.json")]
            runner.verify_checkpoint(scenario, state)
            self.assertEqual(state["ferry_results"][0]["maintenance"], 0)
            self.assertFalse(any(r["origin"] == "ferry_maintenance" for r in state["requests"]))
            for actor in scenario["actors"]:
                notices = {k: v for k, v in observe(scenario, state, actor)["established_context"].items()
                           if k.startswith(cycle.REFUSAL_PREFIX)}
                self.assertEqual(len(notices), 2 if actor == "towns" else 0)
                if actor == "towns":
                    self.assertEqual(len({key.rsplit("_", 1)[0] for key in notices}), 1)
            with sqlite3.connect(output / "roles.sqlite") as db:
                status, row = db.execute("SELECT status,row FROM rounds").fetchone()
                self.assertEqual(status, "declined")
                row = json.loads(row)
                self.assertEqual(row["kind"], "declined_unilateral")
                self.assertTrue(row["release"]["actions"]["towns"]["maintenance"])
                self.assertFalse(row["responses"]["towns"]["approved"])
                self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")

    def test_nr1_uncertain_or_invalid_authorization_does_not_continue(self):
        import sqlite3
        from strategic.runtime import strategic_cycle as cycle
        from strategic.runtime.establishment import entities
        for fault in ("timeout", "malformed"):
            with self.subTest(fault=fault), TemporaryDirectory() as directory:
                output = Path(directory) / "private"
                ordinary = self.h51_transport(False)
                def infer(prompt, model, base, timeout, *, max_tokens):
                    if prompt.startswith("Act only as the named faction. Authorize"):
                        if fault == "timeout":
                            raise TimeoutError("uncertain transport")
                        reply = ordinary(prompt, model, base, timeout, max_tokens=max_tokens)
                        reply["approved"] = "false"  # not an explicit boolean
                        return reply
                    return ordinary(prompt, model, base, timeout, max_tokens=max_tokens)
                with patch.object(pilot, "complete_json", side_effect=infer):
                    with self.assertRaises(TimeoutError if fault == "timeout" else ValueError):
                        pilot.run("mock", output, months=1, source_revision="test", persistence=True,
                                  ferry_arm="H5-E", material_speech_review=True, nonterminal_refusal=True,
                                  input_fn=self.h51_operator(), display=lambda _: None)
                result = pilot.read_json(output / "result.json")
                self.assertEqual(result["status"], "failed")
                self.assertEqual(result["completed_months"], 0)
                self.assertEqual(result["resolved_declined_rounds"], 0)
                state = pilot.read_json(output / "working-checkpoint.json")
                self.assertEqual(state, pilot.read_json(output / "month-00.json"))
                self.assertFalse(any(k.startswith(cycle.REFUSAL_PREFIX) for k in entities(state)))
                with sqlite3.connect(output / "roles.sqlite") as db:
                    self.assertEqual(db.execute("SELECT count(*) FROM rounds WHERE status='declined'").fetchone()[0], 0)
                    self.assertEqual(db.execute("SELECT count(*) FROM transitions").fetchone()[0], 0)

    def test_nr1_counteroffer_after_settlement_refusal_and_mixed_batch(self):
        """Exercise isolated dispatch, fresh choice/consent, genuine speech and replay."""
        import sqlite3
        from strategic.runtime import (faction_dynamics as afd, pilot_support as support,
                                       strategic_cycle as cycle, role_doctrine as doctrine)
        from strategic.runtime.establishment import entities
        from strategic.runtime.observations import observe

        for mode in ("settlement", "mixed"):
            with self.subTest(mode=mode), TemporaryDirectory() as directory:
                output = Path(directory) / "private"
                rounds = []
                auth = []
                turns = [0]
                blocked_attempts = []
                private_reason = "Our treasury cannot carry the entire exposure."
                initial_terms = "Ridge bears full survey cost; Maris receives report."
                counter_terms = "Share survey costs equally; specific spending requires later authority."
                speech = "Ridge proposes equal survey cost sharing; no agreement yet."
                league_effect = {"id": "inc:east_notice", "kind": "administrative_detail",
                                 "label": "Eastern notice", "description": "League issued its own service notice.",
                                 "audience": ["league"], "basis": "Reviewed own notice."}
                league_action = {"terms": "Announce our own eastern service; no borrowing.",
                                 "effects": [league_effect]}
                towns_action = {"terms": "Use our own crew; service slot may be lost.",
                                "effects": [], "maintenance": True}

                def parse(prompt):
                    return json.loads(prompt.split(support.RECALL_MARKER, 1)[0].split(
                        cycle.REFUSAL_MARKER, 1)[0].split(afd.MARKER, 1)[0].split(
                        "\nActor-local staff advice", 1)[0].splitlines()[-1])

                def infer(prompt, model, base, timeout, *, max_tokens):
                    n = turns[0]
                    if prompt.startswith("Return exactly one JSON object with key briefing"):
                        self.assertNotIn(private_reason, prompt)
                        return {"briefing": "Review actual scoped notices and obligations."}
                    if (prompt.startswith("Act only as the named faction. Authorize") or
                            prompt.startswith("Act only as the named faction. Decide whether")):
                        packet = parse(prompt)
                        actor = packet["actor"]
                        self.assertEqual(doctrine.NPC_RUTHLESS in prompt, actor != "maris")
                        self.assertEqual(cycle.REFUSAL_MARKER in prompt, n > 0)
                        if n:
                            self.assertIn("A withheld prior approval is not current consent", prompt)
                            self.assertIn("Do not reverse a prior material refusal", prompt)
                        if mode == "settlement":
                            self.assertEqual(packet["offer"]["terms"], initial_terms if n == 0 else counter_terms)
                            approved = not (n == 0 and actor == "ridge")
                        else:
                            approved = actor != "towns"
                            self.assertNotIn(private_reason, prompt)
                        auth.append((n, actor, packet["packet_id"], approved))
                        return {"packet_id": packet["packet_id"], "approved": approved,
                                "reason": "Accept exact terms." if approved else private_reason}
                    if prompt.startswith("Act only as the named faction"):
                        packet = parse(prompt)
                        actor = packet["actor"]
                        response = {"packet_id": packet["packet_id"], "intent": None,
                                    "limits": [], "messages": []}
                        if mode == "settlement":
                            if n == 0 and actor == "ridge":
                                response["intent"] = "Seek comprehensive survey cooperation."
                            elif actor == "ridge":
                                self.assertIn(private_reason, prompt)
                                self.assertIn(initial_terms, prompt)
                                self.assertIn(cycle.REFUSAL_MARKER, prompt)
                                if n == 1:
                                    response["messages"] = [{"recipients": ["maris"], "claim": speech}]
                                else:
                                    response["intent"] = "Agree only to equal survey cost sharing."
                            elif actor == "maris" and n == 2:
                                self.assertIn(speech, prompt)
                                self.assertIn(initial_terms, prompt)
                                self.assertNotIn(private_reason, prompt)
                        else:
                            if actor == "league":
                                response["intent"] = "Issue our own service notice."
                                if n:
                                    self.assertIn("Own approved initiative withheld", prompt)
                                    self.assertIn(cycle.REFUSAL_MARKER, prompt)
                                    self.assertNotIn(private_reason, prompt)
                            if actor == "towns" and n == 0:
                                response["intent"] = "Consider crew maintenance."
                                response["messages"] = [{"recipients": ["guild"], "claim": "Discuss training only."}]
                            if actor == "guild" and n:
                                self.assertIn("Discuss training only.", prompt)
                                self.assertNotIn(private_reason, prompt)
                                self.assertNotIn(cycle.REFUSAL_MARKER, prompt)
                        if actor != "maris":
                            response["policy_response"] = {
                                "disposition": "adapt" if response["intent"] or response["messages"] else "decline",
                                "reason": "Pursue our own feasible interest; no extra commitments."}
                        return response
                    if prompt.startswith("Act as trusted Strategic GM. Draft"):
                        if mode == "settlement":
                            if n == 1:
                                return {"kind": "unilateral", "actions": {}}
                            return {"kind": "settlement", "offer": {
                                "id": "inc:survey_old" if n == 0 else "inc:survey_new",
                                "initiator": "ridge", "parties": ["ridge", "maris"],
                                "label": "Survey terms", "terms": initial_terms if n == 0 else counter_terms}}
                        return {"kind": "unilateral", "actions": {
                            "league": league_action, **({"towns": towns_action} if n == 0 else {})}}
                    packet = parse(prompt)
                    return {"exchange_id": packet["exchange_id"], "interactions": [],
                            "actors": {a: {"disposition": "proposed" if c["intent"] else
                                           ("communication_only" if c["messages"] else "restraint"),
                                           "assessment": "Consider the actual means and exact terms.",
                                           "proposed_terms": "Own feasible initiative." if c["intent"] else None,
                                           "evidence": ["intent:" + a] if c["intent"] else []}
                                       for a, c in packet["choices"].items()}}

                def operator(label):
                    n = turns[0]
                    if label.startswith("Advance review"):
                        rounds.append(n)
                        if mode == "settlement" and n < 2:
                            return "round"
                        return "advance"
                    if label.startswith("Actors needing a fresh decision"):
                        turns[0] += 1
                        return json.dumps((["ridge"] if n == 0 else ["maris", "ridge"])
                                          if mode == "settlement" else ["guild", "league"])
                    if label.startswith("Ordinary unconsidered speech"):
                        return "[]"
                    return self.h51_operator()(label)

                def display(message):
                    if message.startswith("Advance blocked:"):
                        blocked_attempts.append(message)

                with patch.object(pilot, "complete_json", side_effect=infer):
                    result = pilot.run("mock", output, months=1, source_revision="test",
                                       persistence=True, ferry_arm="H5-E", material_speech_review=True,
                                       nonterminal_refusal=True, faction_dynamics=True, high_volatility=True,
                                       ruthless_npcs=True, input_fn=operator, display=display)
                self.assertEqual(result["completed_months"], 1)
                self.assertEqual(result["resolved_declined_rounds"], 1)
                self.assertEqual(rounds, [0, 1, 2] if mode == "settlement" else [0, 1])
                scenario = pilot.read_json(output / "scenario.json")
                state = pilot.read_json(output / "month-01.json")
                opening = pilot.read_json(output / "month-00.json")
                refused_state = pilot.read_json(output / "month-01-round-01-detached.json")
                runner.verify_checkpoint(scenario, state)
                with sqlite3.connect(output / "roles.sqlite") as db:
                    data = db.execute("SELECT status,row FROM rounds ORDER BY seq").fetchall()
                    rows = [json.loads(row) for _, row in data]
                    self.assertEqual(data[0][0], "declined")
                    self.assertTrue(all(status == "admitted" for status, _ in data[1:]))
                    self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                self.assertEqual(refused_state["values"], opening["values"])
                self.assertEqual(refused_state["ledger"], opening["ledger"])
                self.assertEqual(refused_state["minute"], opening["minute"])
                self.assertTrue(any(k.startswith(cycle.REFUSAL_PREFIX)
                                    for k in entities(refused_state)))
                self.assertFalse(any(r["origin"] == "ferry_maintenance" for r in state["requests"]))
                if mode == "settlement":
                    self.assertNotIn("inc:survey_old", entities(state))
                    self.assertNotIn("inc:survey_new", entities(refused_state))
                    self.assertEqual(entities(state)["inc:survey_new"]["description"], counter_terms)
                    self.assertEqual(len(auth), 4)
                    self.assertNotEqual(auth[0][2], auth[2][2])
                    self.assertTrue(any(r.get("communication", {}).get("claim") == speech
                                        for r in state["requests"]))
                    self.assertNotIn(private_reason, json.dumps(observe(scenario, state, "maris")))
                    self.assertFalse(blocked_attempts)
                else:
                    self.assertIn("unresolved faction decisions before advance", blocked_attempts[0])
                    self.assertIn("league", blocked_attempts[0])
                    self.assertNotIn("inc:east_notice", entities(refused_state))
                    self.assertIn("inc:east_notice", entities(state))
                    league_auth = [a for a in auth if a[1] == "league"]
                    self.assertEqual(len(league_auth), 2)
                    self.assertNotEqual(league_auth[0][2], league_auth[1][2])
                    self.assertTrue(any(r.get("communication", {}).get("claim") == "Discuss training only."
                                        for r in refused_state["requests"]))
                # Full cycle replay reproduces the saved result; altered or
                # duplicated rejection evidence cannot authorize any effect.
                review = cycle.review_advance(scenario, opening, rows, required_actors=sorted(scenario["actors"]),
                                              response_windows=[], basis="Reviewed.", deferred_speech=[])
                replay = cycle.confirm_advance(scenario, opening, rows, required_actors=sorted(scenario["actors"]),
                                                response_windows=[], basis="Reviewed.", deferred_speech=[],
                                                advance_id=review["advance_id"])
                self.assertEqual(replay["checkpoint"], state)
                from copy import deepcopy
                for tampered in ("confirmation_id", "missing_reply", "all_approved", "wrong_packet"):
                    altered = deepcopy(rows[0])
                    if tampered == "confirmation_id":
                        altered["confirmation_id"] = "not the receipt"
                    elif tampered == "missing_reply":
                        altered["responses"].pop(next(iter(altered["responses"])))
                    elif tampered == "all_approved":
                        for response in altered["responses"].values():
                            response["approved"] = True
                        from strategic.runtime import strategic_settlement as ss
                        review_fn = ss.review_consent if mode == "settlement" else cycle.review_round
                        altered["confirmation_id"] = review_fn(
                            scenario, opening, altered["window"], altered["choices"], altered["exchange"],
                            altered["proposal"], altered["release"], altered["approve"],
                            altered["responses"])["confirmation_id"]
                    else:
                        altered["responses"][next(iter(altered["responses"]))]["packet_id"] = "stale"
                    with self.subTest(tampered=tampered), self.assertRaises(ValueError):
                        cycle._resolve_round(scenario, opening, altered)
                with self.assertRaises(ValueError):
                    cycle._resolve_round(scenario, refused_state, rows[0])

    def test_h51_bad_manual_arithmetic_stops_without_substitution(self):
        answer = self.h51_operator()
        wrong = {"capacity": 5, "moved": 5, "queue_after": 4, "obstruction_after": 0}

        def operator(label):
            if label.startswith("Independently calculated ferry"):
                return json.dumps(wrong)
            return answer(label)

        with TemporaryDirectory() as directory:
            output = Path(directory) / "private"
            with patch.object(pilot, "complete_json", side_effect=self.h51_transport()):
                result = pilot.run("mock", output, months=1, source_revision="test",
                                   persistence=True, ferry_arm="H5-D", input_fn=operator,
                                   display=lambda _: None)
            self.assertEqual(result["completed_months"], 0)
            self.assertEqual(result["requested_calls"], 10)
            self.assertEqual(result["status"], "stopped")
            state = pilot.read_json(output / "working-checkpoint.json")
            self.assertFalse(state["ferry_results"])
            self.assertTrue(any(r["origin"] == "ferry_maintenance" for r in state["requests"]))
            trace = [json.loads(line) for line in (output / "private-trace.jsonl").read_text().splitlines()]
            self.assertTrue(any(r["kind"] == "ferry_manual_input" and r["arithmetic"] == wrong for r in trace))

    def test_h52_model_arithmetic_exact_trace_and_native_receipt(self):
        import sqlite3
        from strategic.runtime import ferry_process as ferry
        base = self.h51_transport()
        answers = iter([{"capacity": 5, "moved": 5, "queue_after": 5, "obstruction_after": 0},
                        {"capacity": 4, "moved": 4, "queue_after": 5, "obstruction_after": 0}])
        def infer(prompt, model, endpoint, timeout, *, max_tokens):
            if not prompt.startswith("Act as the trusted Strategic GM for a private calculation only."):
                return base(prompt, model, endpoint, timeout, max_tokens=max_tokens)
            self.assertEqual(model, "mock")
            self.assertEqual(max_tokens, 4096)
            packet = json.loads(prompt.rsplit("\n", 1)[1])
            self.assertEqual(packet["arm"], "H5-D")
            self.assertTrue(packet["maintenance_authorized"])
            self.assertNotIn("weather", packet)
            self.assertNotIn(json.dumps(list(ferry.WEATHER)), prompt)
            self.assertNotIn("attention_candidates", packet)
            self.assertEqual(set(packet), {"scope", "minute", "arm", "queue", "latent_obstruction",
                                          "current_weather", "maintenance_authorized", "rules"})
            return next(answers)
        operator = self.h51_operator()
        def answer(label):
            self.assertFalse(label.startswith(("Record actual manual", "Independently calculated ferry")))
            return operator(label)
        with TemporaryDirectory() as directory:
            output = Path(directory) / "private"
            with patch.object(pilot, "complete_json", side_effect=infer):
                result = pilot.run("mock", output, months=2, source_revision="test",
                                   persistence=True, ferry_arm="H5-D", ferry_d_source="model",
                                   input_fn=answer, display=lambda _: None)
            self.assertEqual(result["completed_months"], 2)
            self.assertEqual(result["requested_calls"], 22)
            self.assertEqual(result["ferry_d_source"], "model")
            trace = [json.loads(line) for line in (output / "private-trace.jsonl").read_text().splitlines()]
            state = pilot.read_json(output / "month-02.json")
            scenario = pilot.read_json(output / "scenario.json")
            runner.verify_checkpoint(scenario, state)
            self.assertEqual(state["values"], {"ferry_queue": 5, "latent_obstruction": 0})
            with sqlite3.connect(output / "roles.sqlite") as db:
                self.assertEqual(db.execute("SELECT count(*) FROM exchanges WHERE status='accepted'").fetchone()[0], 20)
            for month in (1, 2):
                dispatch = next(r for r in trace if r["kind"] == "ferry_calculation_dispatch" and r["month"] == month)
                number = dispatch["call_number"]
                request = next(r for r in trace if r["kind"] == "inference_input" and r["call_number"] == number)
                reply = next(r for r in trace if r["kind"] == "inference_output" and r["call_number"] == number)
                arithmetic = next(r for r in trace if r["kind"] == "ferry_manual_input" and r["month"] == month)
                review = next(r for r in trace if r["kind"] == "ferry_calculation_reviewed" and r["month"] == month)
                commit = next(r for r in trace if r["kind"] == "committed_interval" and r["month"] == month)
                self.assertEqual(request["role"], "gm_ferry_calculation")
                self.assertEqual(request["prompt_digest"], dispatch["prompt_digest"])
                self.assertEqual(arithmetic["arithmetic"], reply["response"])
                self.assertEqual(review["candidate_revision"], commit["review"]["resolved_revision"])
                self.assertEqual(review["advance_id"], state["ferry_results"][month-1]["manual_receipt"])

    def test_h52_model_arithmetic_fails_closed_without_retry_or_manual_fallback(self):
        base = self.h51_transport()
        for mode in ("wrong", "timeout", "invalid_transport"):
            with self.subTest(mode=mode), TemporaryDirectory() as directory:
                output = Path(directory) / "private"
                wrong = {"capacity": 5, "moved": 5, "queue_after": 4, "obstruction_after": 0}
                def infer(prompt, model, endpoint, timeout, *, max_tokens):
                    if prompt.startswith("Act as the trusted Strategic GM for a private calculation only."):
                        if mode == "timeout":
                            raise TimeoutError("synthetic transport timeout")
                        if mode == "invalid_transport":
                            raise ValueError("invalid JSON from transport")
                        return wrong
                    return base(prompt, model, endpoint, timeout, max_tokens=max_tokens)
                operator = self.h51_operator()
                def answer(label):
                    self.assertFalse(label.startswith(("Record actual manual", "Independently calculated ferry")))
                    return operator(label)
                with patch.object(pilot, "complete_json", side_effect=infer):
                    kwargs = dict(months=1, source_revision="test", persistence=True, ferry_arm="H5-D",
                                  ferry_d_source="model", input_fn=answer, display=lambda _: None)
                    if mode == "wrong":
                        self.assertEqual(pilot.run("mock", output, **kwargs)["status"], "stopped")
                    else:
                        with self.assertRaises(TimeoutError if mode == "timeout" else ValueError):
                            pilot.run("mock", output, **kwargs)
                result = pilot.read_json(output / "result.json")
                self.assertEqual(result["requested_calls"], 11)
                self.assertEqual(result["completed_months"], 0)
                state = pilot.read_json(output / "working-checkpoint.json")
                self.assertFalse(state["ferry_results"])
                self.assertEqual(state["minute"], 0)
                self.assertFalse((output / "month-01.json").exists())
                trace = [json.loads(line) for line in (output / "private-trace.jsonl").read_text().splitlines()]
                self.assertEqual(sum(r["kind"] == "ferry_calculation_dispatch" for r in trace), 1)
                self.assertFalse(any(r["kind"] == "ferry_calculation_reviewed" for r in trace))

    def test_h52_model_arithmetic_is_explicit_d_only(self):
        with TemporaryDirectory() as directory:
            output = Path(directory) / "private"
            for arm in (None, "H5-E"):
                with self.assertRaisesRegex(ValueError, "H5-D-only"):
                    pilot.run("mock", output, source_revision="test", persistence=True,
                              ferry_arm=arm, ferry_d_source="model")
                self.assertFalse(output.exists())

    def test_h51_interrupted_advance_recovers_without_second_flow(self):
        from strategic.runtime.role_history import RoleHistory
        for at in ("before-save", "after-save"):
            with self.subTest(at=at), TemporaryDirectory() as directory:
                output = Path(directory) / "private"
                original_commit = RoleHistory.commit_pending
                original_settle = RoleHistory._settle

                def commit(journal):
                    candidate = journal.pending_candidate()
                    if at == "before-save" and candidate["minute"]:
                        raise TimeoutError("Synthetic interruption before native advance save")
                    return original_commit(journal)

                def settle(journal, db, pending):
                    if at == "after-save" and pending["kind"] == "advance":
                        raise TimeoutError("Synthetic interruption after native advance save")
                    return original_settle(journal, db, pending)

                with patch.object(pilot, "complete_json", side_effect=self.h51_transport()), \
                        patch.object(RoleHistory, "commit_pending", commit), \
                        patch.object(RoleHistory, "_settle", settle):
                    with self.assertRaises(TimeoutError):
                        pilot.run("mock", output, months=1, source_revision="test",
                                  persistence=True, ferry_arm="H5-E",
                                  input_fn=self.h51_operator(), display=lambda _: None)
                result = pilot.read_json(output / "result.json")
                self.assertEqual(result["completed_months"], 0)
                scenario = pilot.read_json(output / "scenario.json")
                journal = RoleHistory(scenario, output / "working-checkpoint.json", output / "roles.sqlite",
                                      source_revision="test", session_id=result["journal_session"],
                                      player_actor="maris", pilot_support=True)
                candidate = journal.pending_candidate()
                self.assertEqual(candidate["minute"], 43200)
                self.assertEqual(len(candidate["ferry_results"]), 1)
                self.assertEqual(journal.reconcile(), "pending" if at == "before-save" else "admitted")
                if at == "before-save":
                    self.assertEqual(journal.commit_pending(), "admitted")
                self.assertEqual(journal.commit_pending(), "settled")
                self.assertEqual(candidate, pilot.read_json(output / "working-checkpoint.json"))
                runner.verify_checkpoint(scenario, candidate)

    def test_h52_advisory_recovery_commits_actual_speech_and_fresh_player_choice(self):
        import sqlite3
        from strategic.runtime import pilot_support, strategic_cycle
        from strategic.runtime.role_history import RoleHistory
        from age_runtime.interfaces.model_transport import InvalidModelContent

        for arm in ("H5-D", "H5-E"):
            with self.subTest(arm=arm), TemporaryDirectory() as directory:
                boundary = 0
                calls = []
                rejected = "Unsupported new agreement binds until month 48."
                speech = "Please consider our conditional financing proposal."
                malformed = '{"kind":"unilateral","actions":{'
                reason = "Unverified staff claim; withhold."
                output = Path(directory) / "private"

                def infer(prompt, model, base, timeout, *, max_tokens, **options):
                    calls.append(prompt)
                    canonical = prompt.split(pilot_support.RECALL_MARKER, 1)[0].split(
                        "\nUnverified staff advice withheld.", 1)[0]
                    if prompt.startswith("Return exactly one JSON object with key briefing"):
                        return {"briefing": rejected}
                    if prompt.startswith("Act only as the named faction"):
                        packet = json.loads(canonical.split("\n", 1)[1])
                        actor = packet["actor"]
                        self.assertNotIn(rejected, prompt)
                        self.assertNotIn(reason, prompt)
                        self.assertNotIn("latent_obstruction", prompt)
                        if actor == "maris":
                            self.assertIn("Unverified staff advice withheld.", prompt)
                            if boundary:
                                self.assertIn(speech, prompt)
                        return {"packet_id": packet["packet_id"],
                                "intent": "Allocate our own crew this interval." if actor == "towns" and not boundary else None,
                                "limits": [],
                                "messages": [{"recipients": ["maris"], "claim": speech}]
                                if actor == "bank" and not boundary else []}
                    if prompt.startswith("Act as trusted Strategic GM. Draft"):
                        self.assertEqual(options, {"classify_content": True,
                                                  "response_format": pilot_support.draft_response_format()})
                        if not boundary:
                            raise InvalidModelContent(malformed, json.JSONDecodeError("bad JSON", malformed, len(malformed)), "length")
                        return {"kind": "unilateral", "actions": {}}
                    packet = json.loads(canonical.rsplit("\n", 1)[1])
                    return {"exchange_id": packet["exchange_id"], "interactions": [],
                            "actors": {a: {"disposition": "proposed" if c["intent"] else
                                           "communication_only" if c["messages"] else "restraint",
                                           "assessment": "Actual means considered.",
                                           "proposed_terms": c["intent"], "evidence": ["intent:" + a] if c["intent"] else []}
                                       for a, c in packet["choices"].items()}}

                def answer(label):
                    nonlocal boundary
                    if label.startswith("Approve actor-local"):
                        return "omit"
                    if label.startswith("Reason for withholding"):
                        return reason
                    if label.startswith("Release actual speech"):
                        return "speech"
                    if label.startswith("Reason for speech-only"):
                        return "Permit submitted speech only; no commitments."
                    if label.startswith("Advance review"):
                        boundary += 1
                        return "round" if boundary == 1 else "advance"
                    if label.startswith("Actors needing"):
                        return '["maris","towns"]'
                    if label.startswith("Outstanding material"):
                        return "[]"
                    if label.startswith("Basis for safe"):
                        return "Actual speech received and independently considered."
                    if label.startswith("Record actual manual"):
                        return "Synthetic manual calculation."
                    if label.startswith("Independently calculated ferry"):
                        return '{"capacity":6,"moved":6,"queue_after":4,"obstruction_after":0}'
                    return "yes"

                prepare = RoleHistory.prepare_authorizations
                def checked_prepare(journal, round_id, kind, release, approve, **options):
                    if options["recover_speech_only"]:
                        inputs = journal.round_inputs(round_id)
                        state = pilot.read_json(journal.checkpoint)
                        # Even a valid proposed material initiative cannot enter
                        # a recovery release without an accepted GM draft.
                        material = strategic_cycle.prepare(journal.scenario, state, *inputs, {
                            "towns": {"terms": "Use own crew; forfeits one service slot.",
                                      "effects": [], "maintenance": True}})
                        with self.assertRaisesRegex(ValueError, "speech-only recovery"):
                            prepare(journal, round_id, kind, material, material["release_id"], **options)
                        with self.assertRaises(ValueError):
                            prepare(journal, round_id, kind, release, approve)
                    return prepare(journal, round_id, kind, release, approve, **options)
                with patch.object(pilot, "complete_json", side_effect=infer), \
                        patch.object(RoleHistory, "prepare_authorizations", checked_prepare):
                    result = pilot.run("mock", output, months=1, source_revision="test",
                                       persistence=True, ferry_arm=arm, advisory_recovery=True,
                                       structured_draft=True, input_fn=answer, display=lambda _: None)
                self.assertEqual(result["completed_months"], 1)
                state = pilot.read_json(output / "month-01.json")
                scenario = pilot.read_json(output / "scenario.json")
                runner.verify_checkpoint(scenario, state)
                self.assertEqual(state["ferry_results"][0]["maintenance"], 0)
                with sqlite3.connect(output / "roles.sqlite") as db:
                    rows = db.execute("SELECT kind,record FROM advisory_events ORDER BY rowid").fetchall()
                    self.assertCountEqual([r[0] for r in rows],
                                          ["staff_withheld", "draft_invalid_content", "draft_speech_only", "staff_withheld"])
                    self.assertNotIn(malformed, str(rows))
                    self.assertEqual(db.execute("SELECT status,raw_response FROM exchanges WHERE phase='draft' ORDER BY seq").fetchall()[0],
                                     ("invalid_response", None))
                    self.assertEqual(db.execute("SELECT COUNT(*) FROM exchanges WHERE phase='authorization'").fetchone()[0], 0)
                    self.assertEqual(db.execute("SELECT COUNT(*) FROM exchanges WHERE phase='staff' AND status='accepted'").fetchone()[0], 2)
                    self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                trace = [json.loads(line) for line in (output / "private-trace.jsonl").read_text().splitlines()]
                self.assertEqual([r["prompt"] for r in trace if r["kind"] == "inference_input"], calls)
                self.assertEqual(len([r for r in trace if r["kind"] == "inference_failure"]), 1)
                first = next(r for r in trace if r["kind"] == "detached_round")
                self.assertEqual(first["row"]["release"]["actions"], {})
                self.assertEqual(first["row"]["choices"]["bank"]["messages"][0]["claim"], speech)

    def test_h52_malformed_draft_without_speech_or_uncertain_delivery_fails_closed(self):
        import sqlite3
        from age_runtime.interfaces.model_transport import InvalidModelContent
        from strategic.runtime import pilot_support

        for known in (True, False):
            with self.subTest(known=known), TemporaryDirectory() as directory:
                output = Path(directory) / "private"
                base = self.h51_transport()

                def infer(prompt, *args, **kwargs):
                    if prompt.startswith("Act as trusted Strategic GM. Draft"):
                        if known:
                            raise InvalidModelContent("{", ValueError("parse error"))
                        raise TimeoutError("uncertain delivery")
                    return base(prompt, *args, **kwargs)

                with patch.object(pilot, "complete_json", side_effect=infer):
                    with self.assertRaises(InvalidModelContent if known else TimeoutError):
                        pilot.run("mock", output, months=1, source_revision="test", persistence=True,
                                  ferry_arm="H5-E", advisory_recovery=True,
                                  input_fn=lambda _: "yes", display=lambda _: None)
                result = pilot.read_json(output / "result.json")
                self.assertEqual(result["completed_months"], 0)
                with sqlite3.connect(output / "roles.sqlite") as db:
                    self.assertEqual(db.execute("SELECT status FROM exchanges WHERE phase='draft'").fetchone()[0],
                                     "invalid_response" if known else "dispatching")
                    self.assertEqual(db.execute("SELECT COUNT(*) FROM transitions").fetchone()[0], 0)
                    self.assertEqual(db.execute("SELECT COUNT(*) FROM advisory_events").fetchone()[0],
                                     1 if known else 0)

    def test_h52_transport_distinguishes_envelope_and_final_content(self):
        from unittest.mock import MagicMock
        from age_runtime.interfaces import model_transport as transport
        from strategic.runtime import pilot_support
        schema = pilot_support.draft_response_format()
        def reply(data):
            opener = MagicMock()
            opener.open.return_value.__enter__.return_value.read.return_value = data
            return opener
        malformed = '{"kind":"unilateral",'
        envelope = json.dumps({"choices": [{"message": {"content": malformed,
                                "reasoning_content": "private"}, "finish_reason": "length"}]}).encode()
        opener = reply(envelope)
        with patch.object(transport, "build_opener", return_value=opener):
            with self.assertRaises(transport.InvalidModelContent) as ctx:
                transport.complete_json("test", "mock", response_format=schema, classify_content=True)
            self.assertEqual(ctx.exception.diagnostic["finish_reason"], "length")
            self.assertEqual(ctx.exception.diagnostic["characters"], len(malformed))
            self.assertNotIn(malformed, str(ctx.exception.diagnostic))
            self.assertNotIn("private", str(ctx.exception.diagnostic))
            self.assertEqual(json.loads(opener.open.call_args.args[0].data)["response_format"], schema)
        with patch.object(transport, "build_opener", return_value=reply(b'{"choices":')):
            with self.assertRaises(json.JSONDecodeError):
                transport.complete_json("test", "mock", classify_content=True)

    def test_afd_actual_persistent_path_two_months(self):
        """Synthetic transport proves policy delivery plus native consent, not live gameplay."""
        self._afd_path()

    def test_extreme_actual_persistent_path_two_months(self):
        for high_volatility, ruthless_npcs in ((True, False), (False, True), (True, True)):
            with self.subTest(high_volatility=high_volatility, ruthless_npcs=ruthless_npcs):
                self._afd_path(high_volatility=high_volatility, ruthless_npcs=ruthless_npcs)

    def _afd_path(self, *, high_volatility=False, ruthless_npcs=False):
        import sqlite3
        from strategic.runtime import faction_dynamics as afd, pilot_support, role_doctrine as doctrine
        seen = []
        with TemporaryDirectory() as directory:
            output = Path(directory) / "private"

            def infer(prompt, model, base, timeout, *, max_tokens):
                canonical = prompt.split(afd.MARKER, 1)[0].split(pilot_support.RECALL_MARKER, 1)[0].split(
                    "\nActor-local staff advice", 1)[0]
                if prompt.startswith("Return exactly one JSON object with key briefing"):
                    self.assertNotIn(afd.MARKER, prompt)
                    self.assertNotIn(doctrine.NPC_RUTHLESS, prompt)
                    self.assertNotIn(doctrine.GM_EXTREME, prompt)
                    if high_volatility:
                        self.assertNotIn("Do not force a reversal", prompt)
                        self.assertNotIn("no compulsory cliffhanger", prompt)
                    return {"briefing": "Consider only dated reports and own obligations."}
                if prompt.startswith("Act only as the named faction. Authorize"):
                    packet = json.loads(canonical.rsplit("\n", 1)[1])
                    self.assertEqual(packet["actor"], "towns")
                    self.assertIn("crew_allocation", packet)
                    self.assertNotIn(afd.MARKER, prompt)
                    self.assertEqual(doctrine.NPC_RUTHLESS in prompt, ruthless_npcs)
                    self.assertNotIn(doctrine.GM_EXTREME, prompt)
                    return {"packet_id": packet["packet_id"], "approved": True,
                            "reason": "Synthetic independent crew consent."}
                if prompt.startswith("Act only as the named faction"):
                    packet = json.loads(canonical.split("\n", 1)[1])
                    actor = packet["actor"]
                    response = {"packet_id": packet["packet_id"], "intent": None,
                                "limits": [], "messages": []}
                    self.assertNotIn(doctrine.GM_EXTREME, prompt)
                    if actor == "maris":
                        self.assertNotIn(afd.MARKER, prompt)
                        self.assertNotIn(doctrine.NPC_RUTHLESS, prompt)
                        return response
                    self.assertIn(afd.MARKER, prompt)
                    self.assertEqual(doctrine.NPC_RUTHLESS in prompt, ruthless_npcs)
                    self.assertEqual("restraint when warranted" in prompt, not ruthless_npcs)
                    mask = prompt.split(afd.MARKER, 1)[1]
                    self.assertNotIn('"score"', mask)
                    self.assertNotIn("assessment_id", mask)
                    self.assertNotIn("latent_obstruction", prompt)
                    self.assertNotIn(afd.PROFILES["league" if actor != "league" else "bank"]["desire"], mask)
                    with sqlite3.connect(output / "roles.sqlite") as db:
                        record = json.loads(db.execute(
                            "SELECT record FROM advisory_events WHERE kind=? ORDER BY rowid DESC LIMIT 1",
                            ("afd:" + actor,)).fetchone()[0])
                    self.assertEqual(record["prompt_digest"], runner.digest(prompt))
                    self.assertEqual(record["packet_id"], packet["packet_id"])
                    chosen = record["assessment"]["selected"]
                    seen.append((actor, packet["observation"]["minute"], chosen))
                    response["policy_response"] = {"disposition": "decline",
                                                   "reason": "Synthetic legitimate refusal."}
                    if actor == "towns" and chosen == "maintenance":
                        response.update(intent="Allocate our own crew to channel maintenance this interval.",
                                        policy_response={"disposition": "implement",
                                                         "reason": "Rough observed conditions; accept lost service time."})
                    return response
                self.assertNotIn(afd.MARKER, prompt)
                self.assertNotIn(doctrine.NPC_RUTHLESS, prompt)
                self.assertEqual(doctrine.GM_EXTREME in prompt, high_volatility)
                if high_volatility:
                    for clause in ("Allow quiet periods", "Do not force escalation",
                                   "quiet progress may be appropriate", "choose quiet or blocked",
                                   "do not manufacture conflict", "Preserve quiet"):
                        self.assertNotIn(clause, prompt)
                if prompt.startswith("Act as trusted Strategic GM. Draft"):
                    # Only the actually submitted Towns initiative reaches the GM.
                    active = seen[-1] == ("towns", 43200, "maintenance")
                    return {"kind": "unilateral", "actions": {
                        "towns": {"terms": "Use our own crew; service time may be displaced.",
                                  "effects": [], "maintenance": True}} if active else {}}
                packet = json.loads(canonical.rsplit("\n", 1)[1])
                self.assertNotIn("policy_response", json.dumps(packet["choices"]))
                return {"exchange_id": packet["exchange_id"], "interactions": [],
                        "actors": {a: {"disposition": "proposed" if c["intent"] else "restraint",
                                       "assessment": "Consider means.",
                                       "proposed_terms": "Own crew with service cost." if c["intent"] else None,
                                       "evidence": ["intent:" + a] if c["intent"] else []}
                                   for a, c in packet["choices"].items()}}

            def answer(label):
                if label.startswith("Ordinary unconsidered speech"):
                    return "[]"
                return self.h51_operator()(label)

            with patch.object(pilot, "complete_json", side_effect=infer):
                result = pilot.run("mock", output, months=2, source_revision="test",
                                   persistence=True, ferry_arm="H5-E", material_speech_review=True,
                                   faction_dynamics=True, high_volatility=high_volatility,
                                   ruthless_npcs=ruthless_npcs, input_fn=answer, display=lambda _: None)
            self.assertEqual(result["completed_months"], 2)
            self.assertEqual(result["faction_dynamics"], afd.identity())
            self.assertEqual(result.get("role_doctrine"),
                             doctrine.identity(high_volatility, ruthless_npcs)
                             if high_volatility or ruthless_npcs else None)
            self.assertEqual(result["requested_calls"], 19)
            self.assertEqual(len(seen), 10)
            self.assertIn(("towns", 0, "service"), seen)
            self.assertIn(("towns", 43200, "maintenance"), seen)
            state = pilot.read_json(output / "month-02.json")
            scenario = pilot.read_json(output / "scenario.json")
            runner.verify_checkpoint(scenario, state)
            self.assertEqual([r["maintenance"] for r in state["ferry_results"]], [0, 1])
            self.assertEqual([r["obstruction_after"] for r in state["ferry_results"]], [0, 0])
            staged = pilot.read_json(output / "month-02-round-01-detached.json")
            allocated = afd.assess(scenario, staged, "towns", player="maris")
            self.assertEqual(allocated["selected"], "honor_allocation")
            self.assertFalse(next(c["available"] for c in allocated["candidates"] if c["id"] == "maintenance"))
            with sqlite3.connect(output / "roles.sqlite") as db:
                self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                self.assertEqual(db.execute("SELECT count(*) FROM advisory_events WHERE kind LIKE 'afd:%'").fetchone()[0], 10)
                for raw, normalized in db.execute(
                        "SELECT raw_response,normalized FROM exchanges WHERE role='faction' AND phase='choice'"):
                    self.assertIn("policy_response", json.loads(raw))
                    self.assertNotIn("policy_response", json.loads(normalized))

    def test_extreme_settlement_scope_refusal_and_fork(self):
        self._extreme_settlement_scope_refusal_and_fork()

    def test_nr1_refusal_staging_interruption_and_fork(self):
        self._extreme_settlement_scope_refusal_and_fork(nonterminal_refusal=True)

    def _extreme_settlement_scope_refusal_and_fork(self, *, nonterminal_refusal=False):
        from strategic.runtime import (faction_dynamics as afd, ferry_process as ferry,
                                       strategic_interaction as gm, strategic_settlement as settlement,
                                       pilot_support as support, role_doctrine as doctrine,
                                       strategic_cycle as cycle)
        from strategic.runtime.role_history import RoleHistory
        root = pilot.ROOT / "strategic/scenarios/qualification"
        base, initial = pilot.read_json(root / pilot.SCENARIO), pilot.read_json(root / pilot.OPENING)
        s = ferry.derive(base, "H5-E")
        a = runner.initialize(s)
        for record in (initial, ferry.opening_extension(initial, s)):
            a = runner.establish_context(s, a, runner.digest(a), record)
        with TemporaryDirectory() as directory:
            p = Path(directory)
            runner.save(p / "checkpoint.json", a)
            identity = dict(source_revision="test", session_id="extreme", player_actor="maris",
                            pilot_support=True, faction_dynamics=True)
            args = (s, p / "checkpoint.json", p / "roles.sqlite")
            modes = dict(high_volatility=True, ruthless_npcs=True, nonterminal_refusal=nonterminal_refusal)
            j = RoleHistory(*args, **identity, **modes)
            j.create()
            with self.assertRaisesRegex(ValueError, "identity/source"):
                RoleHistory(*args, **identity).reconcile()
            backup = j.backup(p / "backup")
            fork = j.fork(backup, p / "fork.json", p / "fork.sqlite", session_id="fork")
            self.assertEqual(fork.identity["role_doctrine"], doctrine.identity(True, True))
            self.assertEqual(fork.identity["faction_dynamics"], afd.identity())
            self.assertEqual(fork.identity.get("refusal_policy"),
                             cycle.REFUSAL_POLICY if nonterminal_refusal else None)
            h = j.open_round("offer", ["ridge"])["ridge"]
            packet = json.loads(h["prompt"].split(support.RECALL_MARKER, 1)[0].split(afd.MARKER, 1)[0].splitlines()[-1])
            j.request(h, lambda _: {"packet_id": packet["packet_id"],
                      "intent": "Negotiate survey cooperation with Maris.", "limits": [], "messages": [],
                      "policy_response": {"disposition": "adapt", "reason": "Shared survey lowers exposure."}})
            g = j.prepare_referee("offer")
            projected = json.loads(g["prompt"].split(support.RECALL_MARKER, 1)[0].splitlines()[-1])
            self.assertIn(doctrine.GM_EXTREME, g["prompt"])
            j.request(g, lambda _: {"exchange_id": projected["exchange_id"], "interactions": [],
                       "actors": {"ridge": {"disposition": "proposed", "assessment": "Survey cooperation.",
                           "proposed_terms": "Discuss shared survey.", "evidence": ["intent:ridge"]}}})
            inputs = j.round_inputs("offer")
            exchange = inputs[2]
            self.assertEqual(gm.delivery_exchange(exchange, high_volatility=True), projected)
            self.assertEqual(exchange["exchange_id"], projected["exchange_id"])
            self.assertEqual(exchange["evidence_index"], projected["evidence_index"])
            self.assertNotEqual(exchange["contextual_direction"]["disposition"],
                                projected["contextual_direction"]["disposition"])
            offer = {"id": "inc:survey_terms", "initiator": "ridge", "parties": ["ridge", "maris"],
                     "label": "Survey discussion", "terms": "Discuss survey; no work authorized."}
            j.request(j.prepare_draft("offer"), lambda _: {"kind": "settlement", "offer": offer})
            release = settlement.prepare(s, a, *inputs, offer)
            handles = j.prepare_authorizations("offer", "settlement", release, release["release_id"])
            packets = settlement.consent_packets(s, a, *inputs, release, release["release_id"])
            responses = {}
            for actor, handle in handles.items():
                prompt = handle["prompt"]
                self.assertEqual(doctrine.NPC_RUTHLESS in prompt, actor == "ridge")
                self.assertNotIn(doctrine.GM_EXTREME, prompt)
                self.assertNotIn(afd.MARKER, prompt)
                self.assertEqual(json.loads(prompt.split(support.RECALL_MARKER, 1)[0].splitlines()[-1]),
                                 packets[actor])
                responses[actor] = j.request(handle, lambda _: {
                    "packet_id": packets[actor]["packet_id"], "approved": actor == "maris",
                    "reason": "Exact terms reviewed; insufficient return." if actor == "ridge" else "Accept."})
                if nonterminal_refusal and len(responses) == 1:
                    with self.assertRaisesRegex(ValueError, "all exact independently delivered responses required"):
                        j.stage_declined_round("offer", "incomplete")
            receipt = settlement.review_consent(s, a, *inputs, release, release["release_id"], responses)
            self.assertEqual(receipt["status"], "declined")
            with self.assertRaises(ValueError):
                j.stage_round("offer", receipt["confirmation_id"])
            if nonterminal_refusal:
                with self.assertRaisesRegex(ValueError, "exact declined authorization confirmation"):
                    j.stage_declined_round("offer", "wrong receipt")
                j.stage_declined_round("offer", receipt["confirmation_id"])
                self.assertEqual(pilot.read_json(p / "checkpoint.json"), a)
                # Interruption before native save: pending candidate only;
                # interruption after save: settle journal once without inference.
                j = RoleHistory(*args, **identity, **modes)
                self.assertEqual(j.reconcile(), "pending")
                pending = j.pending_candidate()
                runner.verify_checkpoint(s, pending)
                self.assertEqual(pending["minute"], a["minute"])
                runner.save(p / "checkpoint.json", pending)
                j = RoleHistory(*args, **identity, **modes)
                self.assertEqual(j.reconcile(), "declined")
                self.assertEqual(j.reconcile(), "settled")
                self.assertEqual(j.commit_pending(), "settled")
                self.assertEqual(pilot.read_json(p / "checkpoint.json"), pending)
                self.assertEqual(j.history("faction", "ridge")[-1]["disposition"], "declined")
                with self.assertRaises(ValueError):
                    j.stage_declined_round("offer", receipt["confirmation_id"])
                backup = j.backup(p / "resolved-backup")
                fork = j.fork(backup, p / "resolved-fork.json", p / "resolved-fork.sqlite", session_id="resolved-fork")
                self.assertEqual(fork.identity["refusal_policy"], cycle.REFUSAL_POLICY)
                self.assertEqual(fork.history("faction", "ridge"), j.history("faction", "ridge"))
                next_choice = fork.open_round("new-offer", ["ridge"])["ridge"]
                self.assertIn(cycle.REFUSAL_MARKER, next_choice["prompt"])
                self.assertIn("insufficient return", next_choice["prompt"])
            else:
                with self.assertRaisesRegex(ValueError, "NR.1 refusal continuation not enabled"):
                    j.stage_declined_round("offer", receipt["confirmation_id"])
                j.reject_round("offer", "Ridge declined exact terms.")
                self.assertEqual(pilot.read_json(p / "checkpoint.json"), a)
            self.assertFalse(j.history("faction", "ridge")[-1]["response"]["approved"])

    def test_extreme_configuration_is_explicit(self):
        with TemporaryDirectory() as directory:
            p = Path(directory) / "output"
            for options in ({"high_volatility": True}, {"ruthless_npcs": True},
                            {"high_volatility": "yes"}, {"nonterminal_refusal": True},
                            {"nonterminal_refusal": "yes"}, {"independent_occurrences": True},
                            {"independent_occurrences": "yes"},
                            {"ruthless_npcs": True, "persistence": True, "ferry_arm": "H5-E",
                             "material_speech_review": True}):
                with self.subTest(options=options), self.assertRaises(ValueError):
                    pilot.run("mock", p, source_revision="test", **options)
                self.assertFalse(p.exists())

    def test_afd_controls_and_actor_scope(self):
        from strategic.runtime import faction_dynamics as afd, ferry_process as ferry
        base = pilot.read_json(pilot.ROOT / "strategic/scenarios/qualification" / pilot.SCENARIO)
        initial = pilot.read_json(pilot.ROOT / "strategic/scenarios/qualification" / pilot.OPENING)

        def opening(weather):
            scenario = ferry.derive(base, "H5-E", weather=weather)
            state = runner.initialize(scenario)
            for record in (initial, ferry.opening_extension(initial, scenario)):
                state = runner.establish_context(scenario, state, runner.digest(state), record)
            return scenario, state

        # Rebuild from independently replayable cases: no future knowledge, no
        # universal visibility of contemporaneous weather, no policy effect on state.
        normal, a = opening([0, 0, 0, 0, 0, 0])
        rough, b = opening([0, 1, 1, 1, 1, 1])
        future, c = opening([0, 1, 1, 1, 1, 1])
        before = runner.digest(a)
        for actor in afd.PROFILES:
            x = afd.assess(normal, a, actor, player="maris")
            self.assertEqual(x, afd.assess(normal, a, actor, player="maris"))
            self.assertEqual(afd.render(x), afd.render(afd.assess(future, c, actor, player="maris")))
            y = afd.assess(rough, runner.advance(rough, b), actor, player="maris")
            calm_next = afd.assess(normal, runner.advance(normal, a), actor, player="maris")
            if actor != "towns":
                self.assertEqual(afd.render(calm_next), afd.render(y))
            else:
                self.assertEqual(x["selected"], "service")
                self.assertEqual(calm_next["selected"], "service")
                self.assertEqual(y["selected"], "maintenance")
                self.assertIn("rough conditions", afd.render(y))
        self.assertEqual(runner.digest(a), before)
        with self.assertRaises(ValueError):
            afd.assess(normal, a, "maris", player="maris")
        with self.assertRaises(ValueError):
            afd.require_configuration(ferry.derive(base, "H5-D"), "maris")
        with TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "AFD requires"):
                pilot.run("mock", Path(directory) / "private", source_revision="test",
                          faction_dynamics=True, persistence=True, ferry_arm="H5-D",
                          material_speech_review=True)

    def test_afd_contact_signal_and_elapsed_time_are_native_scoped(self):
        from strategic.runtime import faction_dynamics as afd, ferry_process as ferry, faction_deliberation as fd
        root = pilot.ROOT / "strategic/scenarios/qualification"
        base, initial = pilot.read_json(root / pilot.SCENARIO), pilot.read_json(root / pilot.OPENING)
        s = ferry.derive(base, "H5-E")
        a = runner.initialize(s)
        for record in (initial, ferry.opening_extension(initial, s)):
            a = runner.establish_context(s, a, runner.digest(a), record)
        before = afd.assess(s, a, "bank", player="maris")
        self.assertEqual(before["selected"], "solicit")
        # Two messages from the same actual sender are a single contact cue;
        # no financial commitment is inferred, and the private recipient only sees them.
        window = fd.open_window(s, a, ["league"])
        choice = {"league": {"packet_id": window["packets"]["league"]["packet_id"],
                             "intent": None, "limits": [], "messages": [
                                 {"recipients": ["bank"], "claim": "Discuss a possible commercial proposal."},
                                 {"recipients": ["bank"], "claim": "No terms or financing offered."}]}}
        review = fd.gm_exchange(s, a, window, choice)
        staged = fd.stage_communications(s, a, window, choice, review["review_id"])
        after = afd.assess(s, staged, "bank", player="maris")
        self.assertEqual(after["minute"], before["minute"])
        self.assertEqual(after["selected"], "underwrite")
        self.assertEqual(after["candidates"][0]["components"]["correspondence_opportunity"], 1)
        self.assertEqual(afd.render(afd.assess(s, a, "ridge", player="maris")),
                         afd.render(afd.assess(s, staged, "ridge", player="maris")))
        elapsed = runner.advance(s, a)  # synthetic native physical interval, no faction decision claim
        next_rank = afd.assess(s, elapsed, "bank", player="maris")
        self.assertEqual(next_rank["candidates"][0]["components"]["elapsed_opportunity_weight"], 1)
        self.assertEqual(next_rank["selected"], "underwrite")

    def test_afd_response_requires_explicit_policy_disposition_no_substitution(self):
        from strategic.runtime import faction_dynamics as afd, ferry_process as ferry, faction_deliberation as fd
        from strategic.runtime.role_history import RoleHistory
        import sqlite3
        root = pilot.ROOT / "strategic/scenarios/qualification"
        base, initial = pilot.read_json(root / pilot.SCENARIO), pilot.read_json(root / pilot.OPENING)
        s = ferry.derive(base, "H5-E")
        a = runner.initialize(s)
        for record in (initial, ferry.opening_extension(initial, s)):
            a = runner.establish_context(s, a, runner.digest(a), record)
        with TemporaryDirectory() as directory:
            p = Path(directory)
            runner.save(p / "checkpoint.json", a)
            args = (s, p / "checkpoint.json", p / "roles.sqlite")
            identity = dict(source_revision="test", session_id="afd", player_actor="maris",
                            pilot_support=True)
            j = RoleHistory(*args, **identity, faction_dynamics=True)
            j.create()
            handle = j.open_round("choice", ["league"])["league"]
            self.assertEqual(handle, j.open_round("choice", ["league"])["league"])
            with self.assertRaisesRegex(ValueError, "identity/source"):
                RoleHistory(*args, **identity).open_round("choice", ["league"])
            packet = fd.actor_packet(s, a, "league")
            raw = {"packet_id": packet["packet_id"], "intent": None, "limits": [], "messages": []}
            with self.assertRaisesRegex(ValueError, "policy_response"):
                j.request(handle, lambda _: raw)
            with self.assertRaises(ValueError):
                j.request(handle, lambda _: {**raw, "policy_response": {
                    "disposition": "decline", "reason": "Not affordable."}})
            self.assertEqual(pilot.read_json(p / "checkpoint.json"), a)
            with sqlite3.connect(p / "roles.sqlite") as db:
                self.assertEqual(db.execute("SELECT status FROM exchanges").fetchone()[0], "invalid_response")

    def test_afd_altered_policy_receipt_cannot_bind_actor_response(self):
        from strategic.runtime import faction_dynamics as afd, ferry_process as ferry, faction_deliberation as fd
        from strategic.runtime.role_history import RoleHistory
        import sqlite3
        root = pilot.ROOT / "strategic/scenarios/qualification"
        base, initial = pilot.read_json(root / pilot.SCENARIO), pilot.read_json(root / pilot.OPENING)
        s = ferry.derive(base, "H5-E")
        a = runner.initialize(s)
        for record in (initial, ferry.opening_extension(initial, s)):
            a = runner.establish_context(s, a, runner.digest(a), record)
        a = runner.advance(s, a)  # synthetic fixture with current rough conditions
        packet = fd.actor_packet(s, a, "towns")
        assessment = afd.assess(s, a, "towns", player="maris")
        self.assertEqual(assessment["selected"], "maintenance")
        self.assertFalse(ferry.allocation(a))  # a direction is not authorization
        decline = {"packet_id": packet["packet_id"], "intent": None, "limits": [], "messages": [],
                   "policy_response": {"disposition": "decline", "reason": "Crew costs outweigh expected benefit."}}
        self.assertIsNone(afd.validate_response(packet, assessment, decline)["intent"])
        invalid = {**decline, "policy_response": {"disposition": "implement", "reason": "Will maintain."}}
        with self.assertRaisesRegex(ValueError, "requires an intention"):
            afd.validate_response(packet, assessment, invalid)
        with TemporaryDirectory() as directory:
            p = Path(directory)
            runner.save(p / "checkpoint.json", a)
            j = RoleHistory(s, p / "checkpoint.json", p / "roles.sqlite",
                            source_revision="test", session_id="afd", player_actor="maris",
                            pilot_support=True, faction_dynamics=True)
            j.create()
            h = j.open_round("choice", ["towns"])["towns"]
            # Simulated private journal alteration, not a real operator change.
            with sqlite3.connect(p / "roles.sqlite") as db:
                record = json.loads(db.execute("SELECT record FROM advisory_events").fetchone()[0])
                record["assessment"]["selected"] = "service"
                db.execute("UPDATE advisory_events SET record=?", (json.dumps(record),))
            with self.assertRaisesRegex(ValueError, "invalid delivered response"):
                j.request(h, lambda _: decline)
            self.assertEqual(pilot.read_json(p / "checkpoint.json"), a)
            with sqlite3.connect(p / "roles.sqlite") as db:
                self.assertEqual(db.execute("SELECT status FROM exchanges").fetchone()[0], "invalid_response")

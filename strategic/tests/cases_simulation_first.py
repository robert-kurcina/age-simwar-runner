"""Treatment C: actual pilot, pure scoped decisions, and source/authority controls."""
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from strategic.runtime import (strategic_agent_pilot as pilot, runner,
    ferry_process as ferry, ferry_undertakings as u, faction_dynamics as afd,
    simulation_first as sf, pilot_support as support, strategic_cycle as cycle,
    faction_deliberation as fd)
from strategic.runtime.role_history import RoleHistory
from strategic.runtime.observations import observe


EVENT = {"label": "Independent carrier withdrawal", "truth": "Private carrier withdrawal.",
         "report": "Ferry service disrupted; independent charter is offered.",
         "audience": ["towns"], "basis": "Synthetic carrier notice.",
         "capacity_delta": -3, "charter_offer": True}


def opening():
    root = pilot.ROOT / "strategic/scenarios/qualification"
    original, initial = pilot.read_json(root / pilot.SCENARIO), pilot.read_json(root / pilot.OPENING)
    scenario = ferry.derive(original, "H5-E", independent_occurrences=True, consequential_undertakings=True)
    state = runner.initialize(scenario)
    state = runner.establish_context(scenario, state, runner.digest(state), initial)
    state = runner.establish_context(scenario, state, runner.digest(state), ferry.opening_extension(initial, scenario))
    return scenario, state


def parse(prompt):
    return json.loads(prompt.split(support.RECALL_MARKER, 1)[0].split(
        cycle.REFUSAL_MARKER, 1)[0].split(afd.MARKER, 1)[0].split(
        "\nActor-local staff advice", 1)[0].split(
        "\nPrivate exact script-selected", 1)[0].splitlines()[-1])


class SimulationFirstTests(unittest.TestCase):
    def test_c_six_month_actual_pilot_with_script_choices_and_refusal(self):
        """The model fixture supplies no routine NPC decisions or GM releases.

        Reimbursement acceptance remains an actual player response. No
        scripted output is substituted for any failed or missing model call.
        """
        for accept in (True, False):
            with self.subTest(accept=accept), TemporaryDirectory() as directory:
                out = Path(directory) / "run"
                model_roles = []
                def infer(prompt, *args, **kwargs):
                    if prompt.startswith("Act as independent Strategic world GM"):
                        data = parse(prompt)
                        model_roles.append(("occurrence", data["minute"]))
                        return {"packet_id": data["packet_id"],
                                "occurrence": EVENT if data["minute"] == 43200 else None}
                    if prompt.startswith("Return exactly one JSON object with key briefing"):
                        model_roles.append(("staff", None))
                        self.assertNotIn('"guild_treasury"', prompt)
                        return {"briefing": "Review the current scoped reports."}
                    if prompt.startswith("Act only as the named faction. Decide whether"):
                        data = parse(prompt)
                        self.assertEqual(data["actor"], "maris")
                        self.assertEqual(data["offer"]["undertaking"]["kind"], u.REIMBURSE)
                        model_roles.append(("player_consent", data["actor"]))
                        return {"packet_id": data["packet_id"], "approved": accept,
                                "reason": "Voluntary contribution acceptable." if accept else "Preserve Maris funds."}
                    if prompt.startswith("Act only as the named faction"):
                        data = parse(prompt)
                        actor = data["actor"]
                        self.assertIn(actor, ("bank", "league", "ridge", "maris"))
                        model_roles.append(("choice", actor))
                        response = {"packet_id": data["packet_id"], "intent": None,
                                    "limits": [], "messages": []}
                        if actor != "maris":
                            response["policy_response"] = {"disposition": "decline",
                                "reason": "No funded new opportunity in this synthetic exception response."}
                        return response
                    self.fail("unexpected routine inference: " + prompt[:125])

                def operator(label):
                    if label.startswith("Advance review"):
                        return "advance"
                    if label.startswith(("Ordinary unconsidered speech", "Outstanding material response windows")):
                        return "[]"
                    if label.startswith("Basis for safe next"):
                        return "Synthetic closed response window."
                    return "yes"

                with patch.object(pilot, "complete_json", side_effect=infer):
                    result = pilot.run("mock", out, months=6, source_revision="test",
                        persistence=True, ferry_arm="H5-E", material_speech_review=True,
                        faction_dynamics=True, nonterminal_refusal=True, independent_occurrences=True,
                        consequential_undertakings=True, compact_context=True, simulation_first=True,
                        input_fn=operator, display=lambda _: None)
                self.assertEqual(result["completed_months"], 6)
                self.assertEqual(result["classification"].split(";")[-1].strip(),
                                 "simulation-first Treatment C, not live qualification")
                self.assertEqual(result["requested_calls"], len(model_roles))
                self.assertEqual(result["scripted_exchanges"]["referee"], 6)
                self.assertEqual(result["scripted_exchanges"]["draft"], 6)
                self.assertEqual(result["resolved_declined_rounds"], 0 if accept else 1)
                scenario = pilot.read_json(out / "scenario.json")
                states = [pilot.read_json(out / ("month-%02d.json" % m)) for m in range(7)]
                for state in states:
                    runner.verify_checkpoint(scenario, state)
                self.assertEqual(states[0]["values"][u.GUILD], 25)
                self.assertEqual(states[1]["values"][u.GUILD], 22)
                self.assertEqual(states[2]["values"][u.TOWNS], 20)
                self.assertEqual(states[3]["values"][u.TOWNS], 25 if accept else 20)
                self.assertEqual(states[3]["values"][u.MARIS], 75 if accept else 80)
                self.assertEqual(states[5]["ferry_results"][4]["maintenance"], 1)
                self.assertEqual(sum(r.get("action") == u.REIMBURSE for r in states[6]["requests"]), int(accept))
                self.assertEqual(sum(r.get("action") == u.INSPECT for r in states[6]["requests"]), 1)
                with sqlite3.connect(out / "roles.sqlite") as db:
                    identity = json.loads(db.execute("SELECT identity FROM binding").fetchone()[0])
                    self.assertEqual(identity["simulation_first"], sf.identity())
                    self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                    rows = db.execute("""SELECT e.phase,e.actor,e.status,e.raw_response,a.record
                        FROM exchanges e JOIN advisory_events a ON e.round_id=a.round_id
                        AND a.kind='simulation:'||e.id""").fetchall()
                    script = [row for row in rows if json.loads(row[4])["mode"] == "script"]
                    self.assertEqual(len(script), sum(result["scripted_exchanges"].values()))
                    self.assertTrue(all(row[1] != "maris" and row[2] == "accepted" and
                                        json.loads(row[3]) == json.loads(row[4])["response"] for row in script))
                    self.assertEqual(len(rows)-len(script), result["requested_calls"])
                trace = [json.loads(line) for line in (out / "private-trace.jsonl").read_text().splitlines()]
                self.assertEqual(sum(r["kind"] == "inference_input" for r in trace), result["requested_calls"])
                self.assertEqual(sum(r["kind"] == "simulation_route" and r["route"]["mode"] == "script" for r in trace), len(script))
                self.assertNotIn("guild_treasury", json.dumps(observe(scenario, states[6], "maris")))
                print("C synthetic", "accept" if accept else "refuse", result["requested_calls"], result["scripted_exchanges"])

    def test_c_unknown_input_routes_before_transport_and_exact_scopes(self):
        scenario, state = opening()
        guild = fd.actor_packet(scenario, state, "guild")
        view = observe(scenario, state, "guild")
        plan = sf.choice(guild, view, scenario["turn_minutes"])
        self.assertEqual(plan["action"]["kind"], u.INSPECT)
        self.assertNotIn("maris_treasury", json.dumps(plan))
        # Rival private facts never appear in the actor input/plan. An actual
        # new scoped message is routed to independent interpretation.
        changed = json.loads(json.dumps(view))
        changed["communications"].append({"id": "message", "speaker": "maris"})
        self.assertEqual(sf.choice(guild, changed, scenario["turn_minutes"], plan)["mode"], "model")
        self.assertEqual(sf.choice(guild, view, scenario["turn_minutes"], plan), plan)
        self.assertNotIn("latent_obstruction", json.dumps(plan))
        bank = fd.actor_packet(scenario, state, "bank")
        bank_view = observe(scenario, state, "bank")
        initial = sf.choice(bank, bank_view, scenario["turn_minutes"])
        self.assertEqual(initial["mode"], "model")
        self.assertEqual(sf.choice(bank, bank_view, scenario["turn_minutes"], initial, 0)["mode"], "script")
        with TemporaryDirectory() as directory:
            checkpoint = Path(directory) / "state.json"
            runner.save(checkpoint, state)
            journal = RoleHistory(scenario, checkpoint, Path(directory) / "roles.sqlite",
                source_revision="test", session_id="simulation-first", player_actor="maris",
                pilot_support=True, faction_dynamics=True, nonterminal_refusal=True, simulation_first=True)
            journal.create()
            handles = journal.open_round("opening", ["bank", "guild"])
            with self.assertRaisesRegex(ValueError, "recorded independent inference route"):
                journal.dispatch(handles["guild"]["id"], handles["guild"]["digest"])
            routed = journal.resolve_simulation(handles["guild"])
            self.assertEqual(routed["normalized"], plan["response"])
            self.assertEqual(journal.resolve_simulation(handles["guild"]), routed)
            with self.assertRaisesRegex(ValueError, "already attempted"):
                journal.dispatch(handles["guild"]["id"], handles["guild"]["digest"])
            self.assertEqual(journal.resolve_simulation(handles["bank"])["mode"], "model")
            journal.dispatch(handles["bank"]["id"], handles["bank"]["digest"])
            with self.assertRaisesRegex(ValueError, "already attempted"):
                journal.resolve_simulation(handles["bank"])
            self.assertEqual(runner.digest(journal._state()), runner.digest(state))
        # A routine release cannot authorize extra conditions or unseen effects.
        towns = fd.actor_packet(scenario, state, "towns")
        tview = observe(scenario, state, "towns")
        exact = {"kind": "maintenance", "terms": ferry.AUTHORIZATION}
        packet = {"packet_id": "p", "actor": "towns", "terms": ferry.AUTHORIZATION,
                  "crew_allocation": True}
        owner = {"mode": "script", "action": exact}
        release = {"actions": {"towns": {"terms": ferry.AUTHORIZATION, "effects": [],
                                        "maintenance": True}}}
        self.assertTrue(sf.authorization(packet, tview, owner, release)["response"]["approved"])
        release["actions"]["towns"]["effects"] = [{"unsupported": True}]
        self.assertFalse(sf.authorization(packet, tview, owner, release)["response"]["approved"])

    def test_c_reviewer_does_not_erase_open_ended_player_or_exception_intent(self):
        scenario, state = opening()
        window = fd.open_window(scenario, state, ["maris", "guild"])
        choices = {"maris": {"packet_id": window["packets"]["maris"]["packet_id"],
                   "intent": "Novel strategy requiring open-ended adjudication.", "limits": [], "messages": []}}
        plan = sf.choice(window["packets"]["guild"], observe(scenario, state, "guild"), scenario["turn_minutes"])
        choices["guild"] = plan["response"]
        from strategic.runtime import strategic_interaction as gm
        exchange = gm.exchange(scenario, state, window, choices)
        self.assertIsNone(sf.routine_review(exchange, {"guild": plan}))

    def test_c_actual_pilot_calls_gm_for_novel_player_action(self):
        """The same treatment must still arbitrate novel free-form player intent."""
        with TemporaryDirectory() as directory:
            out = Path(directory) / "run"
            roles = []
            def infer(prompt, *args, **kwargs):
                if prompt.startswith("Return exactly one JSON object with key briefing"):
                    return {"briefing": "Review scoped opportunities."}
                data = parse(prompt)
                if prompt.startswith("Act only as the named faction"):
                    actor = data["actor"]
                    self.assertIn(actor, ("maris", "bank", "league", "ridge"))
                    response = {"packet_id": data["packet_id"],
                        "intent": "Create a new harbor-based institution with undefined financing." if actor == "maris" else None,
                        "limits": [], "messages": []}
                    if actor != "maris":
                        response["policy_response"] = {"disposition": "decline", "reason": "Synthetic restraint."}
                    return response
                if prompt.startswith("Act as trusted Strategic GM. Draft"):
                    roles.append("draft")
                    self.assertIn("Private exact script-selected native initiatives", prompt)
                    return {"kind": "settlement", "offer": {"id": "inc:open_interpretation",
                        "initiator": "guild", "parties": ["guild", "towns"],
                        "undertaking": {"kind": u.INSPECT}}}
                roles.append("gm")
                self.assertIn("Private exact script-selected native initiatives", prompt)
                choices = {actor: data["evidence_index"][ref]["choice"] for actor, ref in data["choices"].items()}
                self.assertIn("undefined financing", choices["maris"]["intent"])
                return {"exchange_id": data["exchange_id"], "interactions": [],
                        "actors": {a: {"disposition": "proposed" if a == "guild"
                                       else "blocked" if a == "maris" else "restraint",
                                       "assessment": "Unmodeled Maris financing incomplete." if a == "maris"
                                                     else "Review independent scoped decision.",
                                       "proposed_terms": c["intent"] if a == "guild" else None,
                                       "evidence": ["intent:" + a, "ferry:current"] if a == "guild" else ["intent:" + a]}
                                   for a, c in choices.items()}}
            def operator(label):
                if label.startswith("Advance review"):
                    return "advance"
                if label.startswith(("Ordinary unconsidered speech", "Outstanding material response windows")):
                    return "[]"
                if label.startswith("Basis for safe next"):
                    return "Synthetic closed window."
                return "yes"
            with patch.object(pilot, "complete_json", side_effect=infer):
                result = pilot.run("mock", out, months=1, source_revision="test",
                    persistence=True, ferry_arm="H5-E", material_speech_review=True,
                    faction_dynamics=True, nonterminal_refusal=True, independent_occurrences=True,
                    consequential_undertakings=True, compact_context=True, simulation_first=True,
                    input_fn=operator, display=lambda _: None)
            self.assertEqual(result["completed_months"], 1)
            self.assertEqual(roles, ["gm", "draft"])
            self.assertEqual(result["model_routes"]["referee"], 1)
            self.assertEqual(result["model_routes"]["draft"], 1)
            self.assertEqual(result["scripted_exchanges"]["authorization"], 2)
            self.assertEqual(pilot.read_json(out / "month-01.json")["values"][u.GUILD], 22)

    def test_c_competing_known_initiatives_remain_pending_and_unavailable_contract_blocks(self):
        """A fully covered round is not permission to erase another proposal."""
        from strategic.runtime import strategic_interaction as gm
        root = pilot.ROOT / "strategic/scenarios/qualification"
        original = pilot.read_json(root / pilot.SCENARIO)
        initial = pilot.read_json(root / pilot.OPENING)
        # Deliberately labeled synthetic probe; frozen controls remain unchanged.
        scenario = ferry.derive(original, "H5-E", weather=(1, 1, 1, 0, 1, 0),
                                independent_occurrences=True, consequential_undertakings=True)
        state = runner.initialize(scenario)
        state = runner.establish_context(scenario, state, runner.digest(state), initial)
        state = runner.establish_context(scenario, state, runner.digest(state), ferry.opening_extension(initial, scenario))
        all_actors = sorted(scenario["actors"])
        window = fd.open_window(scenario, state, all_actors)
        plans = {a: sf.choice(window["packets"][a], observe(scenario, state, a), scenario["turn_minutes"])
                 for a in ("towns", "guild")}
        self.assertEqual(plans["towns"]["action"]["kind"], "maintenance")
        self.assertEqual(plans["guild"]["action"]["kind"], u.INSPECT)
        choices = {a: plans[a]["response"] if a in plans else {"packet_id": window["packets"][a]["packet_id"],
                   "intent": None, "limits": [], "messages": []} for a in all_actors}
        exchange = gm.exchange(scenario, state, window, choices)
        proposal = sf.routine_review(exchange, plans)
        review = gm.review(scenario, state, window, choices, exchange, proposal)
        draft = sf.routine_draft(exchange, plans, review)
        args = (scenario, state, window, choices, exchange, proposal)
        release = cycle.prepare(*args, draft["actions"])
        self.assertEqual(release["pending"], ["guild"])
        packets = cycle.authorization_packets(*args, release, release["release_id"])
        responses = {a: sf.authorization(p, observe(scenario, state, a), plans[a], release)["response"]
                     for a, p in packets.items()}
        receipt = cycle.review_round(*args, release, release["release_id"], responses)
        row = {"kind": "unilateral", "window": window, "choices": choices, "exchange": exchange,
               "proposal": proposal, "release": release, "approve": release["release_id"],
               "responses": responses, "confirmation_id": receipt["confirmation_id"]}
        with self.assertRaisesRegex(ValueError, "unresolved faction decisions.*guild"):
            cycle.review_advance(scenario, state, [row], required_actors=all_actors,
                                 response_windows=[], basis="Synthetic pending check.", deferred_speech=[])
        # Pure router probe: receiver sees an eligible option, but the private
        # authoritative referee availability reads empty. Block, never create
        # an unfundable contract or pretend the payer refused.
        unavailable = json.loads(json.dumps(exchange))
        unavailable["evidence_index"]["ferry:current"]["record"]["consequential_undertakings"]["available_contracts"] = []
        route = sf.routine_review(unavailable, plans)
        self.assertEqual(route["actors"]["guild"]["disposition"], "blocked")
        self.assertIsNone(route["actors"]["guild"]["proposed_terms"])

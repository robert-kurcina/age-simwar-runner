"""Treatment C: actual pilot, pure scoped decisions, and source/authority controls."""
import json
from copy import deepcopy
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


def opening(*, headworks_assessment=False):
    root = pilot.ROOT / "strategic/scenarios/qualification"
    original, initial = pilot.read_json(root / pilot.SCENARIO), pilot.read_json(root / pilot.OPENING)
    scenario = ferry.derive(original, "H5-E", independent_occurrences=True, consequential_undertakings=True,
                            headworks_assessment=headworks_assessment)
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

    def test_tp1c_paired_six_month_actual_pilot(self):
        self._paired_six_month_actual_pilot(tp1d=False)

    def test_tp1d_paired_six_month_actual_pilot(self):
        self._paired_six_month_actual_pilot(tp1d=True)

    def test_tp1e_paired_six_month_targeted_progression(self):
        self._paired_six_month_actual_pilot(tp1d=True, tp1e=True)

    def test_tp1e2_paired_six_month_exact_transactions(self):
        self._paired_six_month_actual_pilot(tp1d=True, tp1e=True, tp1e2=True)

    def _paired_six_month_actual_pilot(self, tp1d, tp1e=False, tp1e2=False):
        """Synthetic independent transport, not live inference or a gameplay result."""
        counts = {}
        objective = "Assess a future lending facility against audited collateral; do not pledge credit."
        material_claim = "Maris must decide before this interval ends whether to release its financial records; otherwise this offer lapses."
        refusal_claim = "Maris declines to release its financial records; the offer may lapse without any commitment."
        for simulation in (False, True):
            with self.subTest(simulation=simulation), TemporaryDirectory() as directory:
                out = Path(directory) / "run"
                calls, revisits, displayed, prompt_bytes = [], [], {}, []
                def choices(exchange):
                    return {a: exchange["evidence_index"][c]["choice"] if isinstance(c, str) else c
                            for a, c in exchange["choices"].items()}
                def infer(prompt, *args, **kwargs):
                    prompt_bytes.append(len(prompt.encode("utf-8")))
                    if prompt.startswith("Act as independent Strategic world GM"):
                        data = parse(prompt)
                        calls.append("occurrence")
                        return {"packet_id": data["packet_id"],
                                "occurrence": EVENT if data["minute"] == 43200 else None}
                    if prompt.startswith("Return exactly one JSON object with key briefing"):
                        calls.append("staff")
                        return {"briefing": "Review the current scoped reports."}
                    if prompt.startswith(("Act only as the named faction. Decide whether",
                                          "Act only as the named faction. Authorize or reject")):
                        data = parse(prompt)
                        calls.append("authorization")
                        return {"packet_id": data["packet_id"], "approved": True,
                                "reason": "Exact limited terms acceptable in the synthetic fixture."}
                    if prompt.startswith("Act only as the named faction"):
                        data = parse(prompt)
                        actor, minute = data["actor"], data["observation"]["minute"]
                        calls.append("choice")
                        if actor != "bank":
                            self.assertNotIn(objective, prompt)
                        response = {"packet_id": data["packet_id"], "intent": None,
                                    "limits": [], "messages": []}
                        if actor == "bank":
                            if minute == 0:
                                response["deferred_intent"] = objective
                            elif minute <= 3 * 43200:
                                self.assertIn(objective, prompt)
                                revisits.append(minute)
                                if minute == 3 * 43200:
                                    response["deferred_intent"] = None
                            else:
                                self.assertNotIn(objective, prompt)
                            if minute in (0, 2 * 43200):
                                response["messages"] = [{"recipients": ["league" if tp1e2 and minute == 86400 else "maris"],
                                    "claim": "Please share audited proposals when available; no credit pledged."}]
                                if tp1e and minute == 0:
                                    response["messages"].append({"recipients": ["maris"], "claim": material_claim})
                        elif tp1d and actor == "ridge":
                            if minute == 0:
                                response["deferred_intent"] = "Reconsider owned headworks assessment next interval."
                            elif minute in (43200, 86400):
                                contract = {"kind": u.ASSESS if minute == 43200 else u.REPAIR}
                                self.assertIn(contract, data["observation"]["consequential_undertakings"]["available_contracts"])
                                if minute == 43200:
                                    self.assertNotIn("headworks_service_units", data["observation"]["values"])
                                    response["deferred_intent"] = None
                                else:
                                    self.assertEqual(data["observation"]["consequential_undertakings"]["headworks"][0]["finding"]["available_service_units"], 2)
                                response["intent"] = u.contract_terms(contract)["terms"]
                                if tp1e2:
                                    response["exact_order_id"] = next(o["order_id"] for o in data["exact_orders"]
                                                                     if o["undertaking"] == contract)
                        elif tp1d and actor == "maris":
                            if minute == 0:
                                if tp1e and material_claim in json.dumps(data["observation"]):
                                    response["messages"] = [{"recipients": ["bank"], "claim": refusal_claim}]
                                else:
                                    response["messages"] = [{"recipients": ["guild"], "claim": "Thank you for your prior public service reports; no commitments or new information."}]
                            elif minute == 86400:
                                matching = [o for o in data.get("exact_orders", []) if o["undertaking"]["kind"] == u.REIMBURSE]
                                if tp1e2 and matching:
                                    response.update(intent=matching[0]["terms"], exact_order_id=matching[0]["order_id"])
                                else:
                                    response["messages"] = [{"recipients": ["towns"], "claim": "Please consider only the exact partial reimbursement of the paid charter invoice."}]
                        elif actor in ("guild", "towns"):
                            view = data["observation"]
                            plan = sf.choice(data, view, 43200,
                                             {"signals": sf._signals(view)} if tp1d else None)
                            self.assertEqual(plan["mode"], "script")
                            response = plan["response"]
                            if tp1e2 and actor == "towns" and minute == 86400:
                                matching = [o for o in data.get("exact_orders", []) if o["undertaking"]["kind"] == u.REIMBURSE]
                                if matching:
                                    response.update(intent=matching[0]["terms"], exact_order_id=matching[0]["order_id"], limits=[])
                            if tp1d and actor == "guild" and minute == 0:
                                response["messages"] = [{"recipients": ["towns"], "claim": "Request exact permission for the three-credit independent inspection only."}]
                        if actor != "maris":
                            response["policy_response"] = {
                                "disposition": "implement" if response["intent"] or response["messages"] else "decline",
                                "reason": "Synthetic scoped policy choice, no inferred counterparty consent."}
                        return response
                    if "Act as trusted impartial Strategic GM" in prompt:
                        data = parse(prompt)
                        calls.append("referee")
                        return {"exchange_id": data["exchange_id"], "actors": {
                            a: {"disposition": "proposed" if c["intent"] else fd.idle_disposition(c),
                                "assessment": "Review actual submitted initiative or no immediate action.",
                                "proposed_terms": c["intent"], "evidence": ["intent:" + a]}
                            for a, c in choices(data).items()}, "interactions": []}
                    if prompt.startswith("Act as trusted Strategic GM. Draft"):
                        data = parse(prompt)
                        calls.append("draft")
                        exchange = data["exchange"]
                        submitted = choices(exchange)
                        # Admit speech before any distinct bilateral contract.
                        if not tp1d and any(c["messages"] for c in submitted.values()):
                            return {"kind": "unilateral", "actions": {}}
                        # In TP.1d, prioritize the existing charter/maintenance
                        # before the new Ridge assessment, then settle pending Ridge.
                        for a, c in sorted(submitted.items(), key=lambda item: (item[0] == "ridge", item[0])):
                            if not c["intent"]:
                                continue
                            terms = c["intent"]
                            for kind, expected in (("charter", sf.CHARTER_TERMS),
                                                   ("maintenance", ferry.AUTHORIZATION)):
                                if terms == expected:
                                    return {"kind": "unilateral", "actions": {
                                        a: {"terms": terms, "effects": [], kind: True}}}
                            for contract in exchange["evidence_index"]["ferry:current"]["record"]["consequential_undertakings"]["available_contracts"]:
                                exact = u.contract_terms(contract)
                                if exact["terms"] == terms:
                                    return {"kind": "settlement", "offer": {
                                        **({"id": "missing_prefix"} if tp1e and contract["kind"] == u.INSPECT
                                            else {} if tp1e else {"id": "inc:tp1c_" + runner.digest([exchange["exchange_id"], contract])[:24]}),
                                        "initiator": a, "parties": exact["parties"], "undertaking": contract}}
                            self.fail("unexpected immediate initiative: " + terms)
                        return {"kind": "unilateral", "actions": {}}
                    self.fail("unexpected fixture prompt " + prompt[:120])

                def display(value):
                    try:
                        displayed["last"] = json.loads(value)
                    except (TypeError, ValueError):
                        pass

                def operator(label):
                    if label.startswith("Use draft and explicitly release"):
                        self.assertTrue(tp1e)
                        if displayed["last"]["preflight_error"]:
                            original = displayed["last"]["draft"]
                            self.assertEqual(original["offer"]["id"], "missing_prefix")
                            edited = deepcopy(original)
                            del edited["offer"]["id"]
                            displayed["edit"] = edited
                            return "edit"
                        self.assertIsNotNone(displayed["last"]["native_release"])
                        return "yes"
                    if label.startswith("Exact edited release"):
                        return json.dumps(displayed["edit"])
                    if label.startswith("Reason for referee intervention"):
                        return "Remove invalid administrative ID; native generator supplies it without changing terms."
                    if label.startswith("Advance review"):
                        self.assertFalse(tp1e, "native pacing must not ask for a manual boundary choice")
                        # Native release explicitly records omitted current initiatives.
                        trace = [json.loads(x) for x in (out / "private-trace.jsonl").read_text().splitlines()]
                        row = next(r["row"] for r in reversed(trace) if r["kind"] == "detached_round")
                        if row["kind"] == "unilateral":
                            pending = row["release"]["pending"]
                        else:
                            pending = [a for a, x in row["proposal"]["actors"].items()
                                       if x["disposition"] in ("proposed", "needs_clarification")
                                       and a != row["release"]["offer"]["initiator"]]
                        displayed["pending"] = pending
                        return "round" if pending else "advance"
                    if label.startswith("Actors needing a fresh decision"):
                        self.assertFalse(tp1e, "native pacing must not ask for a manually selected actor")
                        return json.dumps(displayed["pending"])
                    if label.startswith("Ordinary unconsidered speech"):
                        if not tp1e:
                            self.assertEqual(displayed["last"]["unresolved_other_actors"], [])
                        return json.dumps([{"id": x["id"], "recipient": x["recipient"],
                            "reason": "Ordinary solicitation, no current commitment or deadline.",
                            **({"settled_by": x["settlement_consideration"]["confirmation_id"]}
                               if tp1d and x.get("settlement_consideration") and
                               x["claim"] in ("Request exact permission for the three-credit independent inspection only.",
                                              "Please consider only the exact partial reimbursement of the paid charter invoice.")
                               else {"script_safe": True} if tp1d and x["recipient"] == "guild" else {})}
                            for x in displayed["last"]["unconsidered_speech"]
                            if not tp1e or x["claim"] != material_claim])
                    if label.startswith("Outstanding material response windows"):
                        return "[]"
                    if label.startswith("Basis for safe next"):
                        return "All actual material initiatives resolved; ordinary solicitation deferred."
                    return "yes"

                with patch.object(pilot, "complete_json", side_effect=infer):
                    result = pilot.run("fixture", out, months=6, source_revision="TP.1e.2-fixture" if tp1e2 else "TP.1e-fixture" if tp1e else "TP.1d-fixture" if tp1d else "TP.1c-fixture",
                        persistence=True, ferry_arm="H5-E", material_speech_review=True,
                        faction_dynamics=True, nonterminal_refusal=True, independent_occurrences=True,
                        consequential_undertakings=True, compact_context=True, simulation_first=simulation,
                        headworks_assessment=tp1d, autonomous_progression=tp1e, exact_transactions=tp1e2,
                        input_fn=operator, display=display)
                self.assertEqual(result["completed_months"], 6)
                self.assertEqual(result["requested_calls"], len(calls))
                self.assertEqual(revisits, [43200, 86400, 129600])
                states = [pilot.read_json(out / ("month-%02d.json" % m)) for m in range(7)]
                scenario = pilot.read_json(out / "scenario.json")
                for index, state in enumerate(states):
                    runner.verify_checkpoint(scenario, state)
                    self.assertEqual(state["minute"], index * 43200)
                    if tp1e2:
                        pair = out / ("month-%02d-pair" % index)
                        self.assertEqual(pilot.read_json(pair / "checkpoint.json"), state)
                        with sqlite3.connect(pair / "roles.sqlite") as db:
                            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                            revision, pending = db.execute("SELECT revision,pending FROM binding").fetchone()
                            self.assertEqual((revision, pending), (runner.digest(state), None))
                self.assertEqual(states[1]["values"][u.GUILD], 22)
                self.assertEqual(states[2]["values"][u.TOWNS], 20)
                self.assertEqual(states[3]["values"][u.MARIS], 75)
                self.assertEqual(states[3]["values"][u.TOWNS], 25)
                self.assertEqual(len(states[6]["ferry_results"]), 6)
                if tp1d:
                    self.assertEqual([states[m]["values"][u.RIDGE] for m in range(4)], [55, 55, 53, 41])
                    self.assertEqual([states[m]["values"][u.SERVICE] for m in range(4)], [2, 2, 2, 3])
                    self.assertNotIn(u.SERVICE, observe(scenario, states[0], "ridge")["values"])
                    for actor in ("bank", "maris", "towns", "guild", "league"):
                        self.assertNotIn("headworks_service_units", json.dumps(observe(scenario, states[6], actor)))
                        self.assertNotIn("ridge_treasury", json.dumps(observe(scenario, states[6], actor)))
                    trace = [json.loads(x) for x in (out / "private-trace.jsonl").read_text().splitlines()]
                    mixed = [r["row"] for r in trace if r["kind"] == "detached_round" and r["row"]["kind"] == "settlement" and any(c["messages"] for c in r["row"]["choices"].values())]
                    self.assertTrue(mixed, "actual journal must execute mixed speech and settlement")
                    with sqlite3.connect(out / "roles.sqlite") as journal_db:
                        advances = [json.loads(r[0])["native_receipt"] for r in journal_db.execute(
                            "SELECT receipt FROM transitions WHERE kind='advance'")]
                    if not tp1e2 or not simulation:
                        self.assertTrue(any(d["disposition"] == "settlement_considered"
                                            for a in advances for d in a.get("speech_dispositions", [])))
                    for message in ("Thank you for your prior public service reports; no commitments or new information.",):
                        self.assertEqual(sum(r.get("communication", {}).get("claim") == message for r in states[6]["requests"]), 1)
                if tp1e:
                    routes = [r for r in trace if r["kind"] == "targeted_decision_route"]
                    self.assertTrue(routes)
                    self.assertEqual(result["targeted_decision_rounds"], len(routes))
                    self.assertEqual(routes[0]["month"], 1)
                    self.assertIn("maris", routes[0]["actors"])
                    self.assertNotIn("bank", routes[0]["actors"])
                    self.assertEqual(result["progression_policy"], cycle.PROGRESSION_POLICY)
                    for claim in (material_claim, refusal_claim):
                        self.assertEqual(sum(r.get("communication", {}).get("claim") == claim
                                             for r in states[6]["requests"]), 1)
                    failed = [r for r in trace if r["kind"] == "release_preflight" and r["error"]]
                    self.assertEqual(len(failed), 1)
                    self.assertIn("settlement identity", failed[0]["error"])
                    self.assertEqual(sum(r["kind"] == "manual_intervention" for r in trace), 1)
                    self.assertTrue(any(r["kind"] == "exact_release_approved" for r in trace))
                    with sqlite3.connect(out / "roles.sqlite") as db:
                        replies = [json.loads(r[0]) for r in db.execute(
                            "SELECT raw_response FROM exchanges WHERE phase='draft' AND raw_response IS NOT NULL")]
                    self.assertTrue(any(r.get("offer", {}).get("id") == "missing_prefix" for r in replies))
                    self.assertTrue(any(row["release"]["offer"]["id"].startswith("inc:sf_")
                                        for row in mixed))
                    if tp1e2:
                        batches = [r for r in trace if r["kind"] == "exact_batch_confirmed"]
                        self.assertTrue(batches)
                        self.assertTrue(any(tx["choice_authorizations"] for r in batches
                                            for tx in r["receipt"]["transactions"]))
                        if not simulation:
                            self.assertTrue(any(len(r["receipt"]["transactions"]) == 2 for r in batches))
                        print("TP.1e.2", "C" if simulation else "B", "batch sizes",
                              [len(r["receipt"]["transactions"]) for r in batches])
                    print("TP.1e targeted routes", [r["actors"] for r in routes],
                          "manual operator inputs", sum(r["kind"] in ("operator_review", "operator_input", "draft_review")
                                                        for r in trace))
                with sqlite3.connect(out / "roles.sqlite") as db:
                    self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                    self.assertEqual(json.loads(db.execute("SELECT identity FROM binding").fetchone()[0])[
                        "temporal_intent_policy"], fd.TEMPORAL_INTENT_POLICY)
                # Identity receipts may differ between treatments; compare actual physical outcomes.
                outcomes = [{k: v for k, v in row.items() if not k.endswith("_receipt")}
                            for row in states[-1]["ferry_results"]]
                counts[simulation] = (len(calls), states[-1]["values"], outcomes)
                print("TP.1e.2" if tp1e2 else "TP.1e" if tp1e else "TP.1d" if tp1d else "TP.1c", "C" if simulation else "B", "six months", len(calls), "prompt bytes", sum(prompt_bytes), result.get("scripted_exchanges", {}))
        self.assertEqual(set(counts), {False, True})
        self.assertLess(counts[True][0], counts[False][0])
        self.assertEqual(counts[True][1:], counts[False][1:])

    @staticmethod
    def _exact_choice(packet, kind, *, typed=True, messages=None):
        result = {"packet_id": packet["packet_id"], "intent": None, "limits": [], "messages": messages or []}
        if kind:
            order = next(o for o in packet["exact_orders"] if o["undertaking"]["kind"] == kind)
            result["intent"] = order["terms"]
            if typed:
                result["exact_order_id"] = order["order_id"]
        return result

    @staticmethod
    def _proposed(exchange):
        return {"exchange_id": exchange["exchange_id"], "actors": {
            a: {"disposition": "proposed" if c["intent"] else fd.idle_disposition(c),
                "assessment": "Review the exact submitted initiative.", "proposed_terms": c["intent"],
                "evidence": ["intent:" + a]} for a, c in exchange["choices"].items()}, "interactions": []}

    def test_tp1e2_batch_exact_scope_separate_pending_and_atomic_replay(self):
        from strategic.runtime import exact_transactions as tx, strategic_interaction as gm
        from strategic.runtime import strategic_settlement as ss
        scenario, state = opening(headworks_assessment=True)
        window = fd.open_window(scenario, state, ["guild", "towns", "ridge", "league", "bank"],
                                exact_transactions=True)
        choices = {a: self._exact_choice(p, {"guild": u.INSPECT, "towns": u.INSPECT, "ridge": u.ASSESS}.get(a))
                   for a, p in window["packets"].items()}
        choices["league"]["intent"] = "Review a separate competitive commercial initiative."
        choices["bank"]["messages"] = [{"recipients": ["league"], "claim": "Independent commercial inquiry."}]
        # No hidden payer balance or headworks truth has entered the recipient's terms.
        self.assertNotIn("guild_treasury", json.dumps(window["packets"]["towns"]))
        for a in ("guild", "towns", "ridge"):
            packet, choice = window["packets"][a], choices[a]
            for alteration in ({"exact_order_id": "foreign"}, {"limits": ["Only if refunded."]},
                               {"intent": choice["intent"] + " Additional rights."},
                               {"exact_order_id": [choice["exact_order_id"]]}):
                with self.subTest(actor=a, alteration=alteration), self.assertRaises(ValueError):
                    fd.validate_choice(packet, {**choice, **alteration})
        exchange = gm.exchange(scenario, state, window, choices)
        proposal = self._proposed(exchange)
        args = (scenario, state, window, choices, exchange, proposal)
        before = runner.digest(state)
        release = tx.prepare(*args)
        self.assertEqual(len(release["releases"]), 2)
        self.assertEqual(release["pending"], ["league"])
        receipt = tx.review(*args, release, release["release_id"], {})
        self.assertEqual({a for item in receipt["transactions"] for a in item["choice_authorizations"]},
                         {"guild", "towns", "ridge"})
        self.assertTrue(all(not item["responses"] for item in receipt["transactions"]))
        for bad in ("unconfirmed", ""):
            with self.assertRaises(ValueError):
                tx.confirm(*args, release, release["release_id"], {}, bad)
        altered = deepcopy(release)
        altered["pending"] = []
        with self.assertRaises(ValueError):
            tx.confirm(*args, altered, release["release_id"], {}, receipt["confirmation_id"])
        row = {"kind": "exact_batch", "window": window, "choices": choices, "exchange": exchange,
               "proposal": proposal, "release": release, "approve": release["release_id"], "responses": {},
               "confirmation_id": receipt["confirmation_id"]}
        candidate, replay, _, pending = cycle._resolve_round(scenario, state, row, include_speech=False)
        self.assertEqual(pending, {"league"})
        self.assertEqual(replay, receipt)
        self.assertEqual(before, runner.digest(state))
        self.assertEqual(candidate["values"], state["values"])
        self.assertEqual(len(u.pending(scenario, candidate)), 2)
        self.assertEqual(sum(r.get("communication", {}).get("claim") == "Independent commercial inquiry."
                             for r in candidate["requests"]), 1)
        runner.verify_checkpoint(scenario, candidate)
        with self.assertRaises(ValueError):
            cycle._resolve_round(scenario, candidate, row)
        # A second contract for already reserved scope is not offered.
        fresh = fd.open_window(scenario, candidate, ["ridge", "guild", "towns"], exact_transactions=True)
        self.assertFalse(any(o["undertaking"]["kind"] in (u.ASSESS, u.INSPECT)
                             for p in fresh["packets"].values() for o in p["exact_orders"]))
        # The typed choice cannot be transformed into a different native or unilateral release.
        with self.assertRaises(ValueError):
            cycle.prepare(*args, {"ridge": {"terms": "Spend otherwise.", "effects": []}})
        with self.assertRaises(ValueError):
            ss.prepare(*args, {"initiator": "ridge", "parties": ["ridge"], "undertaking": {"kind": u.REPAIR}})

    def test_tp1e2_unmatched_prose_refusal_and_new_speech_require_actual_response(self):
        from strategic.runtime import exact_transactions as tx, strategic_interaction as gm
        from strategic.runtime import strategic_settlement as ss
        scenario, state = opening(headworks_assessment=True)
        window = fd.open_window(scenario, state, ["guild", "towns"], exact_transactions=True)
        guild, towns = window["packets"]["guild"], window["packets"]["towns"]
        for mode in ("prose", "changed_terms", "new_speech", "typed"):
            with self.subTest(mode=mode):
                choices = {"guild": self._exact_choice(guild, u.INSPECT),
                           "towns": self._exact_choice(towns, u.INSPECT, typed=mode != "prose",
                                messages=[{"recipients": ["guild"], "claim": "New conditions require review."}]
                                if mode == "new_speech" else [])}
                exchange = gm.exchange(scenario, state, window, choices)
                proposal = self._proposed(exchange)
                if mode == "changed_terms":
                    proposal["actors"]["towns"]["proposed_terms"] += " Review other conditions."
                args = (scenario, state, window, choices, exchange, proposal)
                release = ss.prepare(*args, {"initiator": "guild", "parties": ["guild", "towns"],
                                             "undertaking": {"kind": u.INSPECT}})
                packets = ss.consent_packets(*args, release, release["release_id"])
                expected = {"guild", "towns"} if mode == "new_speech" else set() if mode == "typed" else {"towns"}
                self.assertEqual(set(packets), expected)
                if mode != "typed":
                    self.assertIsNone(tx.prepare(*args))
                    with self.assertRaises(ValueError):
                        ss.review_consent(*args, release, release["release_id"], {})
                    responses = {a: {"packet_id": p["packet_id"], "approved": False,
                                     "reason": "Exact release declined in fixture."} for a, p in packets.items()}
                    receipt = ss.review_consent(*args, release, release["release_id"], responses)
                    self.assertEqual(receipt["status"], "declined")
                    result = cycle.confirm_declined(*args, release, release["release_id"], responses,
                                                    receipt["confirmation_id"], kind="settlement")
                    self.assertFalse(u.pending(scenario, result["checkpoint"]))
                else:
                    receipt = ss.review_consent(*args, release, release["release_id"], {})
                    row = {"kind": "settlement", "window": window, "choices": choices, "exchange": exchange,
                           "proposal": proposal, "release": release, "approve": release["release_id"],
                           "responses": {}, "confirmation_id": receipt["confirmation_id"]}
                    _, _, _, pending = cycle._resolve_round(scenario, state, row, include_speech=False)
                    self.assertFalse(pending, "exactly authorized matching co-submitter closed")

    def test_tp1e2_script_exact_choice_is_own_authorization_only(self):
        scenario, state = opening(headworks_assessment=True)
        old = fd.open_window(scenario, state, ["guild"])["packets"]["guild"]
        packet = fd.open_window(scenario, state, ["guild"], exact_transactions=True)["packets"]["guild"]
        view = observe(scenario, state, "guild")
        original = sf.choice(old, view, scenario["turn_minutes"])
        plan = sf.choice(packet, view, scenario["turn_minutes"])
        self.assertEqual(plan["mode"], "script")
        self.assertEqual(plan["action"], original["action"])
        self.assertNotIn("exact_order_id", original["response"])
        self.assertEqual(plan["response"]["limits"], [])
        self.assertEqual(fd.selected_exact_order({"packets": {"guild": packet}},
                                               {"guild": plan["response"]}, "guild")["undertaking"],
                         {"kind": u.INSPECT})
        self.assertNotIn("towns_treasury", json.dumps(packet))
        self.assertNotIn("evidence_index", packet)

    def test_tp1e2_journal_batch_recovery_before_and_after_save(self):
        from strategic.runtime import exact_transactions as tx
        scenario, state = opening(headworks_assessment=True)
        with TemporaryDirectory() as directory:
            checkpoint, database = Path(directory) / "checkpoint.json", Path(directory) / "roles.sqlite"
            runner.save(checkpoint, state)
            def reopen():
                return RoleHistory(scenario, checkpoint, database, source_revision="fixture",
                    session_id="exact-batch", player_actor="maris", pilot_support=True, faction_dynamics=True,
                    nonterminal_refusal=True, exact_transactions=True)
            journal = reopen()
            journal.create()
            handles = journal.open_round("r1", ["guild", "towns", "ridge"])
            for actor, handle in handles.items():
                def answer(prompt):
                    packet = parse(prompt)
                    choice = self._exact_choice(packet, u.ASSESS if actor == "ridge" else u.INSPECT)
                    return {**choice, "policy_response": {"disposition": "implement", "reason": "Explicit fixture authorization."}}
                journal.request(handle, answer)
            journal.request(journal.prepare_referee("r1"), lambda prompt: self._proposed(parse(prompt)))
            batch = journal.preflight_exact_batch("r1")
            self.assertEqual(len(batch["release"]["releases"]), 2)
            with self.assertRaises(ValueError):
                journal.stage_exact_batch("r1", batch["release"]["release_id"], "wrong")
            native = journal.stage_exact_batch("r1", batch["release"]["release_id"], batch["receipt"]["confirmation_id"])
            journal = reopen()
            self.assertEqual(journal.reconcile(), "pending")
            candidate = journal.pending_candidate()
            self.assertEqual(runner.digest(candidate), native["receipt"]["after"])
            runner.save(checkpoint, candidate)
            journal = reopen()
            self.assertEqual(journal.reconcile(), "admitted")
            self.assertEqual(journal.commit_pending(), "settled")
            self.assertEqual(len(u.pending(scenario, pilot.read_json(checkpoint))), 2)
            with sqlite3.connect(database) as db:
                self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                self.assertEqual(db.execute("SELECT COUNT(*) FROM exchanges WHERE phase IN ('draft','authorization')").fetchone()[0], 0)
                self.assertEqual(json.loads(db.execute("SELECT identity FROM binding").fetchone()[0])["exact_transactions"], tx.POLICY)

    def _native_settlement(self, scenario, state, actor, contract, *, message=None):
        from strategic.runtime import strategic_interaction as gm, strategic_settlement as ss
        window = fd.open_window(scenario, state, [actor])
        choice = {"packet_id": window["packets"][actor]["packet_id"],
                  "intent": u.contract_terms(contract)["terms"], "limits": [],
                  "messages": [message] if message else []}
        choices = {actor: choice}
        exchange = gm.exchange(scenario, state, window, choices)
        proposal = {"exchange_id": exchange["exchange_id"], "actors": {
            actor: {"disposition": "proposed", "assessment": "Exact limited native action.",
                    "proposed_terms": choice["intent"], "evidence": ["intent:" + actor]}},
                    "interactions": ([{"actors": [actor, "league"],
                        "assessment": "Separate prospective commercial conversation.",
                        "possible_consequence": "No right or commitment created by the inspection.",
                        "evidence": ["intent:" + actor]}] if actor == "guild" else [])}
        args = (scenario, state, window, choices, exchange, proposal)
        offer = {"id": "inc:test_native_" + contract["kind"], "initiator": actor,
                 "parties": u.contract_terms(contract)["parties"], "undertaking": contract}
        release = ss.prepare(*args, offer)
        return args, release, ss.consent_packets(*args, release, release["release_id"])

    def test_tp1e_native_generated_id_preflight_and_exact_scope(self):
        from strategic.runtime import strategic_settlement as ss
        scenario, state = opening(headworks_assessment=True)
        contract = {"kind": u.INSPECT}
        args, legacy, _ = self._native_settlement(scenario, state, "guild", contract)
        before = runner.digest(state)
        draft = {"kind": "settlement", "offer": {"initiator": "guild", "parties": ["towns", "guild"],
                                                  "undertaking": contract}}
        original = deepcopy(draft)
        release = support.preflight_release(*args, draft)
        self.assertEqual(release["offer"]["id"], ss.undertaking_identity(args[4], "guild", contract))
        self.assertEqual(release["offer"]["terms"], legacy["offer"]["terms"])
        self.assertEqual(release, support.preflight_release(*args, draft))
        self.assertEqual(release, ss.prepare(*args, release["offer"]))
        self.assertEqual(draft, original)
        self.assertEqual(runner.digest(state), before)
        self.assertEqual(u.pending(scenario, state), [])
        for changed in ({"id": "malformed"}, {"id": None}, {"parties": ["guild"]},
                        {"initiator": "towns"}, {"label": "Wrong label", "terms": "Wrong terms"},
                        {"undertaking": {"kind": u.REPAIR}}):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                support.preflight_release(*args, {"kind": "settlement", "offer": {**draft["offer"], **changed}})
        with self.assertRaises(ValueError):
            ss.consent_packets(*args, release, "unapproved")
        packets = ss.consent_packets(*args, release, release["release_id"])
        self.assertEqual(set(packets), {"guild", "towns"})
        with self.assertRaises(ValueError):
            ss.review_consent(*args, release, release["release_id"], {})
        self.assertEqual(runner.digest(state), before)

    def test_tp1d_mixed_settlement_scope_stale_refusal_exactly_once(self):
        from strategic.runtime import strategic_settlement as ss
        scenario, state = opening(headworks_assessment=True)
        message = {"recipients": ["towns"], "claim": "Request inspection permission only."}
        args, release, packets = self._native_settlement(
            scenario, state, "guild", {"kind": u.INSPECT}, message=message)
        self.assertIn(message["claim"], json.dumps(packets["towns"]["observation"]))
        self.assertNotIn(message["claim"], json.dumps(observe(scenario, state, "towns")))
        responses = {a: {"packet_id": p["packet_id"], "approved": True,
                         "reason": "Synthetic assent."} for a, p in packets.items()}
        call = (*args, release, release["release_id"])
        receipt = ss.review_consent(*call, responses)
        res = ss.confirm(*call, responses, receipt["confirmation_id"])["checkpoint"]
        runner.verify_checkpoint(scenario, res)
        self.assertEqual(res["minute"], state["minute"])
        self.assertEqual(res["values"][u.GUILD], 25)
        self.assertEqual(sum(r.get("communication", {}).get("claim") == message["claim"]
                             for r in res["requests"]), 1)
        self.assertEqual(len(u.pending(scenario, res)), 1)
        with self.assertRaises(ValueError):
            ss.confirm(scenario, res, *call[2:], responses, receipt["confirmation_id"])
        declined = deepcopy(responses)
        declined["towns"]["approved"] = False
        refusal = ss.review_consent(*call, declined)
        stopped = cycle.confirm_declined(*call, declined, refusal["confirmation_id"], kind="settlement")["checkpoint"]
        runner.verify_checkpoint(scenario, stopped)
        self.assertEqual(sum(r.get("communication", {}).get("claim") == message["claim"]
                             for r in stopped["requests"]), 1)
        self.assertEqual(u.pending(scenario, stopped), [])
        self.assertEqual(runner.advance(scenario, stopped)["values"][u.GUILD], 25)
        self.assertNotIn(message["claim"], json.dumps(observe(scenario, res, "maris")))

    def test_tp1d_assessment_prerequisite_owner_scope_and_tampering(self):
        from strategic.runtime import strategic_settlement as ss
        old, _ = opening()
        self.assertFalse(u.headworks_enabled(old))
        self.assertNotIn(u.RIDGE, old["initial"])
        scenario, state = opening(headworks_assessment=True)
        self.assertNotIn(u.SERVICE, observe(scenario, state, "ridge")["values"])
        self.assertEqual(u.options(scenario, state, actor="ridge"), [{"kind": u.ASSESS}])
        with self.assertRaises(ValueError):
            u.exact_contract(scenario, state, {"kind": u.REPAIR})
        with self.assertRaises(ValueError):
            runner.submit_request(scenario, state, "ridge", {"action": u.ASSESS})
        args, release, packets = self._native_settlement(scenario, state, "ridge", {"kind": u.ASSESS})
        self.assertEqual(set(packets), {"ridge"})
        self.assertNotIn("headworks_service_units", json.dumps(packets))
        consent = {"ridge": {"packet_id": packets["ridge"]["packet_id"], "approved": True, "reason": "Assessment approved."}}
        call = (*args, release, release["release_id"])
        receipt = ss.review_consent(*call, consent)
        pending = ss.confirm(*call, consent, receipt["confirmation_id"])["checkpoint"]
        self.assertEqual(pending["values"][u.RIDGE], 55)
        self.assertEqual(u.options(scenario, pending, actor="ridge"), [])
        self.assertNotIn("finding", u.actor_view(scenario, pending, "ridge")["consequential_undertakings"]["headworks"][0])
        actual = runner.advance(scenario, pending)
        runner.verify_checkpoint(scenario, actual)
        self.assertEqual(actual["values"][u.RIDGE], 53)
        self.assertEqual(actual["values"][u.SERVICE], 2)
        self.assertEqual(u.options(scenario, actual, actor="ridge"), [{"kind": u.REPAIR}])
        self.assertNotIn("available_service_units", json.dumps(observe(scenario, actual, "maris")))
        corrupt = deepcopy(actual)
        corrupt["values"][u.SERVICE] = 3
        with self.assertRaises(ValueError):
            runner.verify_checkpoint(scenario, corrupt)

    def test_tp1d_routine_speech_is_opt_in_and_periodically_reconsidered(self):
        scenario, state = opening()
        view = observe(scenario, state, "guild")
        packet = fd.actor_packet(scenario, state, "guild")
        interval = scenario["turn_minutes"]
        original = sf.choice(packet, view, interval)
        new = deepcopy(view)
        new["communications"].append({"id": "routine_notice", "speaker": "maris"})
        new["minute"] = interval
        self.assertEqual(sf.choice(packet, new, interval, original)["mode"], "model")
        self.assertEqual(sf.choice(packet, new, interval, original, routine_speech=["unrelated"])["mode"], "model")
        routed = sf.choice(packet, new, interval, original, routine_speech=["routine_notice"])
        self.assertEqual(routed["mode"], "script")
        self.assertEqual(routed["uninterpreted_ordinary"], {"routine_notice": interval})
        new["minute"] = 3 * interval
        self.assertEqual(sf.choice(packet, new, interval, routed)["mode"], "model")
        pending = {**original, "active_unmodeled_intent": True}
        self.assertEqual(sf.choice(packet, new, interval, pending, routine_speech=["routine_notice"])["mode"], "model")
        speech = {("routine_notice", "guild"): {"id": "routine_notice", "recipient": "guild",
                  "sender": "maris", "claim": "Acknowledged.", "delivery_minute": 0}}
        disposition = {"id": "routine_notice", "recipient": "guild", "reason": "No new material effect.", "script_safe": True}
        self.assertTrue(cycle._review_speech(scenario, speech, [disposition], interval)[0]["script_safe"])
        with self.assertRaises(ValueError):
            cycle._review_speech(scenario, speech, [{**disposition, "script_safe": "true"}], interval)
        with self.assertRaises(ValueError):
            cycle._review_speech(scenario, speech, [{**disposition, "recipient": "bank"}], interval)
        considered = {"id": "routine_notice", "recipient": "guild", "reason": "Exact scope considered.",
                      "settled_by": "receipt"}
        with self.assertRaises(ValueError):
            cycle._review_speech(scenario, speech, [considered], interval)
        speech[("routine_notice", "guild")]["settlement_consideration"] = {
            "confirmation_id": "receipt", "status": "declined", "offer": {"parties": ["maris", "guild"]}}
        self.assertEqual(cycle._review_speech(scenario, speech, [considered], interval)[0]["disposition"],
                         "settlement_considered")
        with self.assertRaises(ValueError):
            cycle._review_speech(scenario, speech, [{**considered, "settled_by": "other"}], interval)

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

import json
from copy import deepcopy
from pathlib import Path
import unittest
from unittest.mock import patch

from strategic.runtime import runner, faction_deliberation as fd
from strategic.runtime import strategic_interaction as gm, strategic_cycle as sc
from strategic.runtime import strategic_settlement as ss
from strategic.runtime.observations import observe


class StrategicCycleTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[2] / "strategic/scenarios/qualification"
        self.s = json.loads((root / "strait-compact-s5a.json").read_text())
        self.opening = json.loads((root / "strait-compact-s5a-opening.json").read_text())
        self.state = self.initialize()

    def initialize(self):
        state = runner.initialize(self.s)
        return runner.establish_context(self.s, state, runner.digest(state), self.opening)

    def window(self, state, actors, intents=None, messages=None):
        intents, messages = intents or {}, messages or {}
        w = fd.open_window(self.s, state, actors)
        choices = {a: {"packet_id": p["packet_id"], "intent": intents.get(a),
                       "limits": [], "messages": messages.get(a, [])}
                   for a, p in w["packets"].items()}
        e = gm.exchange(self.s, state, w, choices)
        p = {"exchange_id": e["exchange_id"], "actors": {}, "interactions": []}
        for a, choice in choices.items():
            active = choice["intent"] is not None
            p["actors"][a] = {"disposition": "proposed" if active else
                              ("communication_only" if choice["messages"] else "restraint"),
                              "assessment": "Consider actual means." if active else "No new action.",
                              "proposed_terms": "Authorize own initiative." if active else None,
                              "evidence": ["intent:" + a]}
        return w, choices, e, p

    def round(self, state, actors, intents=None, messages=None, actions=None):
        w, c, e, p = self.window(state, actors, intents, messages)
        actions = actions or {}
        args = (self.s, state, w, c, e, p)
        release = sc.prepare(*args, actions)
        packets = sc.authorization_packets(*args, release, release["release_id"])
        responses = {a: {"packet_id": packet["packet_id"], "approved": True,
                         "reason": "Accepted exact terms."} for a, packet in packets.items()}
        receipt = sc.review_round(*args, release, release["release_id"], responses)
        return {"kind": "unilateral", "window": w, "choices": c, "exchange": e,
                "proposal": p, "release": release, "approve": release["release_id"],
                "responses": responses, "confirmation_id": receipt["confirmation_id"]}

    def stage(self, state, row):
        return sc.confirm_round(self.s, state, row["window"], row["choices"], row["exchange"],
                                row["proposal"], row["release"], row["approve"],
                                row["responses"], row["confirmation_id"])["checkpoint"]

    def advance(self, rounds, actors, windows=None):
        return sc.review_advance(self.s, self.state, rounds, required_actors=actors,
                                 response_windows=windows or [], basis="Reviewed actual windows.")

    def action_round(self):
        effects = [{"id": "inc:east_notice", "kind": "administrative_detail",
                    "label": "New eastern service",
                    "description": "League announced a new independently operated service.",
                    "audience": ["league", "maris"], "basis": "Synthetic immediate announcement."}]
        return self.round(self.state, ["league", "maris"],
                          intents={"league": "Develop an independent service."},
                          actions={"league": {"terms": "Announce a service; no borrowing.",
                                              "effects": effects}})

    def test_unilateral_does_not_require_rival_consent_and_persists_policy(self):
        row = self.action_round()
        self.assertEqual(set(row["responses"]), {"league"})
        before = runner.digest(self.state)
        state = self.stage(self.state, row)
        runner.verify_checkpoint(self.s, state)
        self.assertEqual(state["minute"], self.state["minute"])
        self.assertEqual(state["values"], self.state["values"])
        maris = observe(self.s, state, "maris")["established_context"]
        league = observe(self.s, state, "league")["established_context"]
        self.assertIn("inc:east_notice", maris)
        self.assertIn(sc._policy_id("league"), league)
        self.assertNotIn(sc._policy_id("league"), maris)
        self.assertIn("no borrowing", league[sc._policy_id("league")]["description"])
        self.assertEqual(runner.digest(self.state), before)
        with self.assertRaises(ValueError):
            self.stage(state, row)
        with self.assertRaises(ValueError):
            self.advance([row], ["league", "maris"])
        response = self.round(state, ["maris"])
        review = self.advance([row, response], ["league", "maris"])
        result = sc.confirm_advance(self.s, self.state, [row, response],
            required_actors=["league", "maris"], response_windows=[],
            basis="Reviewed actual windows.", advance_id=review["advance_id"])
        self.assertEqual(result["checkpoint"]["minute"], self.s["turn_minutes"])
        runner.verify_checkpoint(self.s, result["checkpoint"])

    def test_refusal_and_missing_authorization_do_not_stage(self):
        row = self.action_round()
        before = runner.digest(self.state)
        for responses in ({}, {**row["responses"], "league": {
                **row["responses"]["league"], "approved": False}}):
            bad = {**row, "responses": responses}
            with self.assertRaises(ValueError):
                self.stage(self.state, bad)
        self.assertEqual(runner.digest(self.state), before)

    def test_new_speech_requires_fresh_recipient_window(self):
        row = self.round(self.state, ["league", "ridge"],
                         messages={"league": [{"recipients": ["ridge"], "claim": "Discuss access?"}]})
        staged = self.stage(self.state, row)
        with self.assertRaises(ValueError):
            self.advance([row], ["league", "ridge"])
        fresh = self.round(staged, ["ridge"])
        self.assertIn("Discuss access?", json.dumps(fresh["window"]["packets"]["ridge"]))
        self.assertEqual(self.advance([row, fresh], ["league", "ridge"])["end_minute"],
                         self.s["turn_minutes"])

    def test_sequential_settlement_in_cycle(self):
        first = self.round(self.state, ["league"],
                           messages={"league": [{"recipients": ["ridge"], "claim": "Discuss survey?"}]})
        state = self.stage(self.state, first)
        w, c, e, p = self.window(state, ["ridge"], intents={"ridge": "Agree to discuss a survey."})
        p["interactions"] = [{"actors": ["ridge", "league"], "assessment": "Possible cooperation.",
                             "possible_consequence": "A discussion.", "evidence": ["intent:ridge"]}]
        args = (self.s, state, w, c, e, p)
        offer = {"id": "inc:survey_terms", "initiator": "ridge", "parties": ["ridge", "league"],
                 "label": "Survey discussion", "terms": "Agree to discuss a survey; no work authorized."}
        release = ss.prepare(*args, offer)
        packets = ss.consent_packets(*args, release, release["release_id"])
        responses = {a: {"packet_id": x["packet_id"], "approved": True, "reason": "Agreed."}
                     for a, x in packets.items()}
        receipt = ss.review_consent(*args, release, release["release_id"], responses)
        second = {"kind": "settlement", "window": w, "choices": c, "exchange": e, "proposal": p,
                  "release": release, "approve": release["release_id"], "responses": responses,
                  "confirmation_id": receipt["confirmation_id"]}
        review = self.advance([first, second], ["league", "ridge"])
        result = sc.confirm_advance(self.s, self.state, [first, second],
            required_actors=["league", "ridge"], response_windows=[],
            basis="Reviewed actual windows.", advance_id=review["advance_id"])
        self.assertIn("inc:survey_terms", observe(self.s, result["checkpoint"], "ridge")["established_context"])
        self.assertNotIn("inc:survey_terms", observe(self.s, result["checkpoint"], "maris")["established_context"])

    def test_unresolved_proposal_deadline_duplicate_and_missing_actor_block(self):
        pending = self.round(self.state, ["league"], intents={"league": "Explore a new option."})
        with self.assertRaises(ValueError):
            self.advance([pending], ["league"])
        quiet = self.round(self.state, ["maris"])
        with self.assertRaises(ValueError):
            self.advance([quiet], ["maris", "ridge"])
        with self.assertRaises(ValueError):
            self.advance([quiet], ["maris"], [{"due_minute": 10, "reason": "Answer offer."}])
        with self.assertRaises(ValueError):
            self.advance([quiet, quiet], ["maris"])
        review = self.advance([quiet], ["maris"])
        with self.assertRaises(ValueError):
            sc.confirm_advance(self.s, self.state, [quiet], required_actors=["maris"],
                response_windows=[], basis="Reviewed actual windows.", advance_id="wrong")
        self.assertEqual(review["status"], "requires_referee_confirmation")

    def test_mid_interval_delivery_blocks_and_boundary_delivery_allowed(self):
        for delay in (10, self.s["turn_minutes"]):
            self.s["communication_delay_minutes"] = {"league": {"ridge": delay}}
            self.state = self.initialize()
            row = self.round(self.state, ["league", "ridge"],
                             messages={"league": [{"recipients": ["ridge"], "claim": "Offer."}]})
            state = self.stage(self.state, row)
            self.assertNotIn("Offer.", json.dumps(observe(self.s, state, "ridge")))
            if delay == 10:
                with self.assertRaises(ValueError):
                    self.advance([row], ["league", "ridge"])
            else:
                review = self.advance([row], ["league", "ridge"])
                result = sc.confirm_advance(self.s, self.state, [row],
                    required_actors=["league", "ridge"], response_windows=[],
                    basis="Reviewed actual windows.", advance_id=review["advance_id"])
                self.assertIn("Offer.", json.dumps(observe(self.s, result["checkpoint"], "ridge")))
                quiet = self.round(result["checkpoint"], ["league"])
                with self.assertRaises(ValueError):
                    sc.review_advance(self.s, result["checkpoint"], [quiet],
                        required_actors=["league"], response_windows=[], basis="Check deliveries.")

    def test_local_authorization_is_actor_scoped(self):
        row = self.action_round()
        args = (self.s, self.state, row["window"], row["choices"], row["exchange"], row["proposal"],
                row["release"], row["approve"])
        packets = sc.authorization_packets(*args)
        text = sc.authorization_prompt(packets["league"])
        self.assertNotIn("inc:maris", text)
        self.assertNotIn(row["release"]["revision"], text)
        self.assertNotIn("Synthetic immediate announcement.", text)
        with patch("strategic.runtime.local_model.complete_json",
                   return_value=row["responses"]["league"]) as infer:
            result = sc.collect_local(*args, player_actor="maris", player_response=None, model="test")
        self.assertEqual(result, row["responses"])
        self.assertEqual(infer.call_count, 1)
        with patch("strategic.runtime.local_model.complete_json") as infer:
            with self.assertRaises(ValueError):
                sc.collect_local(*args, player_actor="league", player_response=None, model="test")
            infer.assert_not_called()

    def test_failed_native_batch_leaves_original_unchanged(self):
        row = self.action_round()
        before = runner.digest(self.state)
        native = runner.establish_context
        calls = []
        def fail_second(*args):
            calls.append(1)
            if len(calls) == 2:
                raise ValueError("synthetic failure")
            return native(*args)
        with patch.object(runner, "establish_context", side_effect=fail_second):
            with self.assertRaises(ValueError):
                self.stage(self.state, row)
        self.assertEqual(len(calls), 2)
        self.assertEqual(runner.digest(self.state), before)

    def h5_preflight_scenario(self):
        """In-memory probe only; scheduled flows are NOT H5 recurrence."""
        original = deepcopy(self.s)
        s = self.s
        interval = s["turn_minutes"]
        s["id"] += "-h5-authority-preflight"
        s["end_minute"] = 48 * interval
        s["initial"].update(ferry_queue=6, latent_obstruction=0, service_signal=0)
        s["actors"]["towns"]["visible_keys"] = ["ferry_queue", "service_signal"]
        s["actors"]["maris"]["visible_keys"] = ["ferry_queue"]
        s["actors"]["maris"]["report_delay_minutes"] = {"ferry_queue": interval}
        s["stock_accounts"] = {"ferry": {"owner": "towns", "key": "ferry_queue", "unit": "lots"}}
        # Intentionally different second-period counts so actual and delayed
        # report values differ. Not a modeled ferry, reference trajectory or
        # frozen experiment arm. Loss is a stand-in for fulfilled movement.
        s["stock_flows"] = [
            {"id": f"probe-{kind}-{n}", "account": "ferry", "minute": n * interval,
             "kind": kind, "amount": amount, "basis": "Synthetic preflight only."}
            for n, moved in ((1, 6), (2, 2))
            for kind, amount in (("loss", moved), ("production", 4))]
        s["events"] = [{"id": "probe-obstruction", "minute": 2 * interval,
                         "key": "latent_obstruction", "delta": 1}]
        self.state = self.initialize()
        return original

    def test_h5_preflight_dated_stock_and_hidden_value_through_actual_cycle(self):
        from strategic.runtime.strategic_memory import MemoryBook, RefereeMemoryBook

        self.h5_preflight_scenario()
        actors = sorted(self.s["actors"])
        initial = deepcopy(self.state)
        interval = self.s["turn_minutes"]
        for n, queue, stale, hidden in ((0, 6, None, 0), (1, 4, 6, 0), (2, 6, 4, 1)):
            self.assertEqual(self.state["minute"], n * interval)
            self.assertEqual(self.state["values"]["ferry_queue"], queue)
            self.assertEqual(self.state["values"]["latent_obstruction"], hidden)
            before = runner.digest(self.state)
            for actor in actors:
                packet = fd.actor_packet(self.s, self.state, actor)
                prompt = fd.actor_prompt(packet)
                self.assertNotIn("latent_obstruction", prompt)
                self.assertNotIn("probe-obstruction", prompt)
                self.assertNotIn("probe-production", prompt)
                observation = packet["observation"]
                if actor == "towns":
                    self.assertEqual(observation["values"]["ferry_queue"], queue)
                    self.assertEqual(observation["stock_accounts"]["ferry"]["balance"], queue)
                elif actor == "maris":
                    report = observation["reports"]["ferry_queue"]
                    self.assertEqual(report["status"], "unknown" if stale is None else "stale")
                    self.assertEqual(report.get("value"), stale)
                    self.assertEqual(observation["stock_accounts"], {})
                else:
                    self.assertNotIn("ferry_queue", prompt)
                with MemoryBook(self.s, self.state, actor) as book:
                    self.assertEqual(book.search(self.s, self.state, actor,
                                                 identity="latent_obstruction"), [])
            with RefereeMemoryBook(self.s, self.state) as book:
                truth = book.search(self.s, self.state, kind="world_value",
                                    identity="latent_obstruction")
                self.assertEqual(truth[0]["record"], {"value": hidden})
            self.assertEqual(runner.digest(self.state), before)
            if n == 2:
                break
            row = self.round(self.state, actors)
            detached = self.stage(self.state, row)
            self.assertEqual(detached["values"], self.state["values"])
            self.assertEqual(detached["minute"], self.state["minute"])
            review = self.advance([row], actors)
            args = (self.s, self.state, [row])
            kwargs = dict(required_actors=actors, response_windows=[], basis="Reviewed actual windows.")
            with self.assertRaises(ValueError):
                sc.confirm_advance(*args, **kwargs, advance_id="altered")
            self.assertEqual(runner.digest(self.state), before)
            result = sc.confirm_advance(*args, **kwargs, advance_id=review["advance_id"])
            self.state = result["checkpoint"]
            runner.verify_checkpoint(self.s, self.state)
        self.assertEqual(initial["minute"], 0)
        self.assertEqual(initial["values"]["ferry_queue"], 6)
        altered = deepcopy(self.state)
        altered["values"]["latent_obstruction"] = 0
        with self.assertRaisesRegex(ValueError, "deterministic replay"):
            runner.verify_checkpoint(self.s, altered)

    def test_h5_preflight_preserves_writer_and_unknown_condition_guards(self):
        original = self.h5_preflight_scenario()
        self.assertEqual(self.s["end_minute"], 48 * self.s["turn_minutes"])
        self.assertEqual(original["end_minute"], self.s["end_minute"] + 1)
        bad = deepcopy(self.s)
        bad["end_minute"] = original["end_minute"]
        with self.assertRaisesRegex(ValueError, "stock accounting requires complete intervals"):
            runner.initialize(bad)
        for operation in ("write_stock", "hidden_guard"):
            bad = deepcopy(self.s)
            bad["dependent_events"] = [{
                "id": "probe-unapproved", "minute": self.s["turn_minutes"],
                "participant": "towns", "requires": [{
                    "key": "ferry_queue" if operation == "write_stock" else "latent_obstruction",
                    "at_least": 1}],
                "updates": {"ferry_queue" if operation == "write_stock" else "service_signal": -1}}]
            expected = ("invalid or overlapping stock binding" if operation == "write_stock"
                        else "condition not currently observable by participant")
            with self.subTest(operation=operation), self.assertRaisesRegex(ValueError, expected):
                runner.initialize(bad)
        before = runner.digest(self.state)
        with self.assertRaisesRegex(ValueError, "invalid descriptive audience"):
            runner.establish_context(self.s, self.state, before, {"details": [{
                "id": "inc:probe_hidden", "kind": "setting_detail", "label": "Obstruction",
                "description": "An undiscovered condition.", "audience": [],
                "basis": "Synthetic preflight."}]})
        self.assertEqual(runner.digest(self.state), before)

    def test_h5_preflight_accounted_matrix_is_not_freeform_cycle_bridge(self):
        from strategic.runtime.causal_compiler import compile_causal_pattern

        self.h5_preflight_scenario()
        s = self.s
        s["action_catalog"] = {"dispatch": {"description": "Dispatch one lot", "actors": ["towns"]}}
        s["stock_actions"] = {"dispatch": {"source": "ferry", "destination": None,
                                              "amount": 1, "purpose": "Synthetic stock debit"}}
        s["matrix_properties"] = {"service_signal": {"minimum": 0, "maximum": 10}}
        s["matrix_effects"] = {"dispatch": {"service_signal": 1}}
        s["dynamic_developments"] = True
        state = self.initialize()
        runner.verify_checkpoint(s, state)
        # Only the stock owner is allowed to authorize a catalog debit.
        with self.assertRaises(ValueError):
            runner.submit_request(s, state, "maris", {"action": "dispatch"})
        with self.assertRaisesRegex(ValueError, "requires experimental state-only"):
            fd.open_window(s, state, ["towns"])
        # A visible stock is still not a permissible causal compiler guard.
        stage = {"id": "dsc:probe", "minute": s["turn_minutes"],
                 "participant": "towns", "requires": [{"key": "ferry_queue", "at_least": 1}],
                 "updates": {"service_signal": 1}, "after": []}
        with self.assertRaisesRegex(ValueError, "causal guard must be a bounded non-account condition"):
            compile_causal_pattern(s, [stage])
        changed = {**stage, "requires": [{"key": "service_signal", "at_least": 0}],
                   "updates": {"ferry_queue": -1}}
        with self.assertRaisesRegex(ValueError, "matrix development may only update bounded matrix conditions"):
            compile_causal_pattern(s, [changed])

    def test_h5_preflight_reserve_recovery_differs_from_per_interval_crew(self):
        self.h5_preflight_scenario()
        s = self.s
        s["initial"].update(crew_available=1, crew_depleted=0)
        s["actors"]["towns"]["visible_keys"] += ["crew_available", "crew_depleted"]
        s["action_catalog"] = {"maintain": {"description": "Use crew this interval", "actors": ["towns"]}}
        s["reserve_accounts"] = {"crew": {"owner": "towns", "capacity": 1,
            "available": "crew_available", "depleted": "crew_depleted",
            "commitments": {}, "recovery": 1}}
        s["reserve_actions"] = {"maintain": {"account": "crew", "operation": "spend",
                                              "amount": 1, "commitment": None}}
        state = self.initialize()
        w, c, e, p = self.window(state, ["towns"], intents={"towns": "Maintain the channel."})
        # The current reviewed free-form release cannot carry a catalog order.
        with self.assertRaisesRegex(ValueError, "unilateral action requires a proposed intention"):
            sc.prepare(s, state, w, c, e, p, {"towns": {"terms": "Use crew.",
                        "effects": [], "native_orders": ["maintain"]}})
        with self.assertRaises(ValueError):
            runner.submit_request(s, state, "maris", {"action": "maintain"})
        # Direct native orders are only a mechanical probe here, NOT a way to
        # bypass the independent faction authorization above. A spend cannot
        # recover until the following interval, unlike H5's recurrent crew.
        for expected in ("spent", "allocation_conflict", "spent"):
            state = runner.submit_request(s, state, "towns", {"action": "maintain"})
            state = runner.advance(s, state)
            self.assertEqual(state["requests"][-1]["fulfillment"], expected)
            runner.verify_checkpoint(s, state)

    def h51_setup(self, arm="H5-E", weather=None):
        from strategic.runtime import ferry_process as ferry
        root = Path(__file__).resolve().parents[2] / "strategic/scenarios/qualification"
        base = json.loads((root / "strait-compact-s5a.json").read_text())
        self.s = ferry.derive(base, arm, **({"weather": weather} if weather is not None else {}))
        self.state = self.initialize()
        self.state = runner.establish_context(self.s, self.state, runner.digest(self.state),
                                              ferry.opening_extension(self.opening, self.s))

    def h51_round(self, maintenance=False):
        return self.round(self.state, sorted(self.s["actors"]),
                          intents={"towns": "Maintain our channel."} if maintenance else {},
                          actions={"towns": {"terms": "Allocate our crew; one service slot may be lost.",
                                      "effects": [], "maintenance": True}} if maintenance else {})

    def h51_advance(self, maintenance=False, manual=None):
        row = self.h51_round(maintenance)
        before = runner.digest(self.state)
        detached = self.stage(self.state, row)
        self.assertEqual(detached["values"], self.state["values"])
        self.assertEqual(detached["ferry_results"], self.state["ferry_results"])
        kwargs = {"required_actors": sorted(self.s["actors"]), "response_windows": [],
                  "basis": "Synthetic reviewed window.", "ferry_manual": manual}
        review = sc.review_advance(self.s, self.state, [row], **kwargs)
        with self.assertRaises(ValueError):
            sc.confirm_advance(self.s, self.state, [row], **kwargs, advance_id="invalid")
        self.assertEqual(runner.digest(self.state), before)
        output = sc.confirm_advance(self.s, self.state, [row], **kwargs, advance_id=review["advance_id"])
        self.assertEqual(output["resolved_checkpoint"], detached)
        self.state = output["checkpoint"]
        runner.verify_checkpoint(self.s, self.state)
        return self.state["ferry_results"][-1]

    def test_tp1_explicit_ordinary_speech_deferral_preserves_material_guards(self):
        for arm in ("H5-D", "H5-E"):
            with self.subTest(arm=arm):
                self.h51_setup(arm=arm)
                actors = sorted(self.s["actors"])
                messages = {actor: [{"recipients": [actors[(i + 1) % len(actors)]],
                                     "claim": "Explore a future discussion, without commitment."}]
                            for i, actor in enumerate(actors)}
                row = self.round(self.state, actors, messages=messages)
                kwargs = dict(required_actors=actors, response_windows=[], basis="Review actual windows.",
                              ferry_manual={"capacity": 6, "moved": 6, "queue_after": 4,
                                            "obstruction_after": 0} if arm == "H5-D" else None)
                before = runner.digest(self.state)
                view = sc.speech_review_candidates(self.s, self.state, [row], required_actors=actors)
                self.assertEqual(len(view["unconsidered_speech"]), 6)
                self.assertEqual(view["unresolved_other_actors"], [])
                deferred = [{"id": item["id"], "recipient": item["recipient"],
                             "reason": "Exploratory only; next month's decision is sufficient."}
                            for item in view["unconsidered_speech"]]
                for incomplete in (None, [], deferred[:-1]):
                    with self.assertRaisesRegex(ValueError, "unresolved faction decisions"):
                        sc.review_advance(self.s, self.state, [row], **kwargs, deferred_speech=incomplete)
                for bad in (deferred + [deferred[0]], [{**deferred[0], "id": "unknown"}],
                            [{**deferred[0], "recipient": "outsider"}]):
                    with self.assertRaisesRegex(ValueError, "unique unconsidered delivery|invalid H5 speech disposition"):
                        sc.review_advance(self.s, self.state, [row], **kwargs, deferred_speech=bad)
                urgent = {**kwargs, "response_windows": [{"due_minute": self.s["turn_minutes"],
                                                          "reason": "Material reply required."}]}
                with self.assertRaisesRegex(ValueError, "unresolved response window"):
                    sc.review_advance(self.s, self.state, [row], **urgent, deferred_speech=deferred)
                # Deferring speech cannot resolve another pending initiative.
                incomplete = self.round(self.state, actors, messages=messages,
                                        intents={actors[0]: "Investigate an enterprise."})
                d = sc.speech_review_candidates(self.s, self.state, [incomplete], required_actors=actors)
                self.assertIn(actors[0], d["unresolved_other_actors"])
                dd = [{"id": i["id"], "recipient": i["recipient"], "reason": "Ordinary conversation."}
                      for i in d["unconsidered_speech"]]
                with self.assertRaisesRegex(ValueError, "unresolved faction decisions"):
                    sc.review_advance(self.s, self.state, [incomplete], **kwargs, deferred_speech=dd)
                # A material admitted effect still requires the affected actor's fresh review.
                affected = self.round(self.state, actors, messages=messages,
                    intents={"league": "Announce an independent service."},
                    actions={"league": {"terms": "Announce a service without borrowing.", "effects": [
                        {"id": "inc:tp1_notice", "kind": "administrative_detail",
                         "label": "New service", "description": "League announced a new service.",
                         "audience": ["league", "ridge"], "basis": "Synthetic independent announcement."}]}})
                aview = sc.speech_review_candidates(self.s, self.state, [affected], required_actors=actors)
                self.assertIn("ridge", aview["unresolved_other_actors"])
                ad = [{"id": i["id"], "recipient": i["recipient"], "reason": "Ordinary conversation."}
                      for i in aview["unconsidered_speech"]]
                with self.assertRaisesRegex(sc.PendingDecisions, "unresolved faction decisions.*ridge") as blocked:
                    sc.review_advance(self.s, self.state, [affected], **kwargs, deferred_speech=ad)
                self.assertEqual(blocked.exception.actors, ("ridge",))
                self.assertEqual(blocked.exception.revision, aview["revision"])
                review = sc.review_advance(self.s, self.state, [row], **kwargs, deferred_speech=deferred)
                self.assertTrue(all(r["consider_at_minute"] == self.s["turn_minutes"]
                                    for r in review["speech_dispositions"]))
                changed = [{**deferred[0], "reason": "Different review basis."}, *deferred[1:]]
                with self.assertRaisesRegex(ValueError, "exact advance confirmation"):
                    sc.confirm_advance(self.s, self.state, [row], **kwargs, deferred_speech=changed,
                                       advance_id=review["advance_id"])
                result = sc.confirm_advance(self.s, self.state, [row], **kwargs, deferred_speech=deferred,
                                            advance_id=review["advance_id"])
                committed = result["checkpoint"]
                runner.verify_checkpoint(self.s, committed)
                self.assertEqual(committed["minute"], self.s["turn_minutes"])
                self.assertEqual(len(committed["ferry_results"]), 1)
                self.assertEqual(runner.digest(self.state), before)
                next_window = fd.open_window(self.s, committed, actors)
                for item in view["unconsidered_speech"]:
                    self.assertIn(item["id"], json.dumps(next_window["packets"][item["recipient"]]))
                    outsider = next(a for a in actors if a not in (item["sender"], item["recipient"]))
                    self.assertNotIn(item["id"], json.dumps(next_window["packets"][outsider]))

    def test_tp1_does_not_defer_speech_already_considered(self):
        self.h51_setup()
        actors = sorted(self.s["actors"])
        row = self.round(self.state, actors,
                         messages={"league": [{"recipients": ["ridge"], "claim": "Explore later."}]})
        staged = self.stage(self.state, row)
        next_row = self.round(staged, ["ridge"])
        view = sc.speech_review_candidates(self.s, self.state, [row, next_row], required_actors=actors)
        self.assertEqual(view["unconsidered_speech"], [])
        review = sc.review_advance(self.s, self.state, [row, next_row],
                                   required_actors=actors, response_windows=[], basis="Reviewed.")
        self.assertNotIn("speech_dispositions", review)

    def test_h51_reference_trajectories_and_tape_exhaustion(self):
        from strategic.runtime import ferry_process as ferry
        cases = [
            (None, [], [(4,0),(4,1),(5,2),(7,2),(10,3),(14,3)]),
            (None, [3,4], [(4,0),(4,1),(6,1),(7,0),(6,1),(6,1)]),
            ([0]*6, [], [(4,0)]*6),
            # Crew is actually used even if zero service slots remain.
            (None, [6], [(4,0),(4,1),(5,2),(7,2),(10,3),(14,2)]),
        ]
        for weather, maintenance, expected in cases:
            with self.subTest(weather=weather, maintenance=maintenance):
                self.h51_setup(weather=weather)
                for n, (q, s) in enumerate(expected, 1):
                    result = self.h51_advance(n in maintenance)
                    self.assertEqual((result["queue_after"], result["obstruction_after"]), (q, s))
                    self.assertEqual(self.state["values"], {ferry.Q: q, ferry.S: s})
                    self.assertEqual(result["maintenance"], int(n in maintenance))
                    self.assertEqual(result["queue_before"] - result["moved"] + result["arrivals"], q)
                    self.assertLessEqual(result["moved"], result["capacity"])
                    self.assertEqual(self.state["minute"], n * 43200)
                self.assertEqual(len(self.state["ferry_results"]), 6)
                self.assertEqual(self.s["end_minute"], 48 * 43200)
                if maintenance == [6]:
                    self.assertEqual(result["moved"], 0)
                    self.assertTrue(result["maintenance_receipt"])
                before = runner.digest(self.state)
                with self.assertRaisesRegex(ValueError, "no precommitted H5 interval"):
                    runner.advance(self.s, self.state)
                with self.assertRaisesRegex(ValueError, "no precommitted H5 decision interval"):
                    fd.open_window(self.s, self.state, ["towns"])
                self.assertEqual(runner.digest(self.state), before)

    def test_h51_manual_control_matches_derived_path_without_replacement(self):
        # Independent reference values: capacity, moved, closing Q/S. No call
        # to E's preview is used to supply D's manual input.
        manual_rows = [(6,6,4,0),(5,4,4,1),(2,2,6,1),(3,3,7,0),(5,5,6,1),(4,4,6,1)]
        from strategic.runtime import ferry_process as ferry
        observed = {}
        for arm in ("H5-D", "H5-E"):
            self.h51_setup(arm)
            observed[arm] = []
            for n, values in enumerate(manual_rows, 1):
                manual = dict(zip(ferry.RESULT_FIELDS, values))
                if n == 1:
                    row = self.h51_round()
                    kwargs = dict(required_actors=sorted(self.s["actors"]), response_windows=[],
                                  basis="Test manual refusal.")
                    wrong = {**manual, "moved": 5}
                    with self.assertRaises(ValueError):
                        sc.review_advance(self.s, self.state, [row], **kwargs, ferry_manual=wrong)
                    if arm == "H5-D":
                        with self.assertRaises(ValueError):
                            sc.review_advance(self.s, self.state, [row], **kwargs)
                    else:
                        with self.assertRaises(ValueError):
                            sc.review_advance(self.s, self.state, [row], **kwargs, ferry_manual=manual)
                result = self.h51_advance(n in (3, 4), manual if arm == "H5-D" else None)
                observed[arm].append(tuple(result[k] for k in ferry.RESULT_FIELDS))
                self.assertEqual(bool(result["manual_receipt"]), arm == "H5-D")
            self.assertEqual(observed[arm], manual_rows)
        self.assertEqual(observed["H5-D"], observed["H5-E"])

    def test_h51_exact_authorization_and_no_overallocation(self):
        from strategic.runtime import ferry_process as ferry
        self.h51_setup()
        row = self.h51_round(True)
        args = (self.s, self.state, row["window"], row["choices"], row["exchange"], row["proposal"])
        packet = sc.authorization_packets(*args, row["release"], row["approve"])["towns"]
        self.assertIn("crew_allocation", packet)
        self.assertIn("service slot", packet["crew_allocation"]["description"])
        self.assertNotIn("latent_obstruction", sc.authorization_prompt(packet))
        self.assertNotIn("current_weather", sc.authorization_prompt(packet))
        before = runner.digest(self.state)
        rejected = deepcopy(row)
        rejected["responses"]["towns"]["approved"] = False
        with self.assertRaises(ValueError):
            self.stage(self.state, rejected)
        self.assertEqual(runner.digest(self.state), before)
        self.assertIsNone(ferry.allocation(self.state))
        for actor in ("maris", "towns"):
            w, c, e, p = self.window(self.state, [actor], intents={actor: "Maintain the channel."})
            with self.assertRaises(ValueError):
                sc.prepare(self.s, self.state, w, c, e, p, {actor: {"terms": "Allocate crew.",
                    "effects": [], "maintenance": True if actor == "maris" else False}})
        state = self.stage(self.state, row)
        self.assertEqual(ferry.allocation(state)["receipt"], row["confirmation_id"])
        self.assertEqual(state["values"], self.state["values"])
        with self.assertRaises(ValueError):
            self.stage(state, row)
        w, c, e, p = self.window(state, ["towns"], intents={"towns": "Add another crew."})
        with self.assertRaisesRegex(ValueError, "unallocated Towns crew"):
            sc.prepare(self.s, state, w, c, e, p, {"towns": {"terms": "Allocate again.",
                       "effects": [], "maintenance": True}})
        with self.assertRaisesRegex(ValueError, "all six"):
            sc.review_advance(self.s, self.state, [row], required_actors=["towns"],
                              response_windows=[], basis="Incomplete round.")

    def test_h51_actor_reports_and_referee_only_material_attention(self):
        from strategic.runtime import ferry_process as ferry, pilot_support
        from strategic.runtime.strategic_memory import MemoryBook, RefereeMemoryBook
        self.h51_setup()
        # At opening only Towns has a current queue and operating condition.
        self.assertEqual(observe(self.s, self.state, "maris")["reports"][ferry.Q], {"status": "unknown"})
        for _ in range(5):
            self.h51_advance()
        self.assertEqual(self.state["values"], {ferry.Q: 10, ferry.S: 3})
        self.assertEqual(observe(self.s, self.state, "maris")["values"][ferry.Q], 7)
        self.assertEqual(observe(self.s, self.state, "towns")["values"][ferry.Q], 10)
        self.assertEqual(observe(self.s, self.state, "towns")["ferry_service"]["current_conditions"], "normal")
        row = self.h51_round()
        private = row["exchange"]["evidence_index"]["ferry:current"]["record"]
        self.assertEqual(private["latent_obstruction"], 3)
        self.assertEqual(private["current_weather"], 0)
        self.assertTrue(private["attention_candidates"])
        for prompt in (gm.prompt(row["exchange"]), pilot_support.draft_prompt(row["exchange"],
                        gm.review(self.s, self.state, row["window"], row["choices"], row["exchange"], row["proposal"]))):
            self.assertIn("latent_obstruction", prompt)
            self.assertIn("attention_candidates", prompt)
            self.assertNotIn(json.dumps(list(ferry.WEATHER)), prompt)
        for actor, packet in row["window"]["packets"].items():
            prompt = fd.actor_prompt(packet)
            for secret in ("latent_obstruction", "attention_candidates", "obstruction_before", "ferry:current"):
                self.assertNotIn(secret, prompt)
            self.assertNotIn(json.dumps(list(ferry.WEATHER)), prompt)
            if actor not in ("maris", "towns"):
                self.assertNotIn(ferry.Q, prompt)
            with MemoryBook(self.s, self.state, actor) as book:
                records = book.search(self.s, self.state, actor, kind="ferry_service")
                self.assertEqual(len(records), 5 if actor == "towns" else 0)
                self.assertNotIn("obstruction", json.dumps(records))
        self.assertNotIn("latent_obstruction", pilot_support.staff_prompt(self.s, self.state, "maris"))
        with RefereeMemoryBook(self.s, self.state) as book:
            rows = book.search(self.s, self.state, kind="ferry_result")
            self.assertEqual(len(rows), 5)
            self.assertIn("obstruction_after", json.dumps(rows))

    def test_h51_strict_writer_boundary_and_replay_tampering(self):
        from strategic.runtime import ferry_process as ferry
        self.h51_setup()
        for edit in (lambda s: s["actors"]["maris"]["visible_keys"].append(ferry.S),
                     lambda s: s["events"].append({"id": "competing", "minute": 43200, "key": ferry.S, "delta": 1}),
                     lambda s: s.update(stock_flows=[{"id": "competing", "minute": 43200, "account": "ferry",
                                     "kind": "production", "amount": 1, "basis": "Not authorized"}]),
                     lambda s: s["ferry_process"]["weather"].append(1),
                     lambda s: s["initial"].update(ferry_queue=7)):
            candidate = deepcopy(self.s)
            edit(candidate)
            with self.assertRaises(ValueError):
                runner.initialize(candidate)
        self.h51_advance(True)
        for field, value in (("moved", 999), ("maintenance", 0), ("obstruction_after", 3)):
            altered = deepcopy(self.state)
            altered["ferry_results"][-1][field] = value
            with self.assertRaisesRegex(ValueError, "deterministic replay"):
                runner.verify_checkpoint(self.s, altered)

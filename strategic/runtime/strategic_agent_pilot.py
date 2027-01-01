"""Private, interactive V4-D pilot; loopback calls or supervised ChatGPT relay.

The operator is a trusted referee, NOT the player. No unattended referee
approval, fallback choices or synthetic results. Explicit Treatment C policy
routes are distinct from model deliveries; native accounting remains authoritative.
"""
import argparse
import json
import os
from pathlib import Path
from time import monotonic
from uuid import uuid4

from strategic.runtime import (
    runner, faction_deliberation as fd, strategic_interaction as gm,
    strategic_cycle as cycle, strategic_settlement as settlement, pilot_support as support,
)
from strategic.runtime.communications import text_field
from strategic.runtime.role_history import RoleHistory
from strategic.runtime.local_model import complete_json, endpoint
from age_runtime.interfaces.model_transport import InvalidModelContent
from strategic.runtime import ferry_process, ferry_undertakings, faction_dynamics as afd, role_doctrine as doctrine
from strategic.runtime import strategic_occurrence as occurrence, simulation_first as sf, exact_transactions as tx

ROOT = Path(__file__).resolve().parents[2]
SCENARIO = "strait-compact-s5a.json"
OPENING = "strait-compact-s5a-opening.json"
PLAYER = "maris"
MAX_MONTHS = 6


class PilotStop(Exception):
    pass


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def run(model, output, *, base="http://127.0.0.1:1234/v1", months=6,
        source_revision, backend="local", input_fn=input, display=print,
        persistence=False, timeout_seconds=120, ferry_arm=None, ferry_d_source="operator",
        advisory_recovery=False, structured_draft=False, material_speech_review=False,
        faction_dynamics=False, high_volatility=False, ruthless_npcs=False,
        nonterminal_refusal=False, independent_occurrences=False, compact_context=False,
        consequential_undertakings=False, simulation_first=False, headworks_assessment=False,
        autonomous_progression=False, exact_transactions=False):
    """Start a new pilot from the frozen opening; no resume of old S5b."""
    if not isinstance(model, str) or not model.strip():
        raise ValueError("explicit model identifier required")
    if type(months) is not int or not 1 <= months <= MAX_MONTHS:
        raise ValueError("pilot horizon must be one to six months")
    if type(persistence) is not bool:
        raise ValueError("explicit persistence flag required")
    if type(compact_context) is not bool or (compact_context and not persistence):
        raise ValueError("CP.2b requires explicit persistence")
    if ferry_arm is not None and (ferry_arm not in ("H5-D", "H5-E") or not persistence):
        raise ValueError("H5 ferry experiment requires an explicit arm and persistence")
    if ferry_d_source not in ("operator", "model") or (ferry_d_source == "model" and ferry_arm != "H5-D"):
        raise ValueError("model-supplied arithmetic is an explicit H5-D-only option")
    if (type(advisory_recovery) is not bool or type(structured_draft) is not bool
            or (advisory_recovery and (not ferry_arm or not persistence))
            or (structured_draft and (not advisory_recovery or backend != "local"))):
        raise ValueError("advisory recovery requires persistent H5; structured draft requires local advisory recovery")
    if type(material_speech_review) is not bool or (material_speech_review and not ferry_arm):
        raise ValueError("material speech review requires persistent H5")
    if type(autonomous_progression) is not bool or (autonomous_progression and
            (ferry_arm != "H5-E" or not persistence or not material_speech_review)):
        raise ValueError("TP.1e targeted progression requires persistent H5-E and material speech review")
    if type(exact_transactions) is not bool or (exact_transactions and
            (not autonomous_progression or not consequential_undertakings)):
        raise ValueError("TP.1e.2 requires targeted progression and native undertakings")
    if (type(faction_dynamics) is not bool or
            (faction_dynamics and (ferry_arm != "H5-E" or not persistence or not material_speech_review))):
        raise ValueError("AFD requires persistent H5-E and explicit material speech review")
    if type(nonterminal_refusal) is not bool or (nonterminal_refusal and
            (not persistence or not ferry_arm or not material_speech_review)):
        raise ValueError("NR.1 requires persistent H5 and material speech review")
    if type(independent_occurrences) is not bool or (independent_occurrences and
            (not persistence or ferry_arm != "H5-E" or not material_speech_review or not nonterminal_refusal)):
        raise ValueError("IC.1 requires persistent H5-E, material speech review and NR.1")
    if type(consequential_undertakings) is not bool or (consequential_undertakings and
            (not independent_occurrences or not faction_dynamics)):
        raise ValueError("AFD.2/TP.3a requires IC.1, AFD.1 and their explicit controls")
    if type(headworks_assessment) is not bool or (headworks_assessment and not consequential_undertakings):
        raise ValueError("TP.1d headworks requires consequential undertakings")
    if type(simulation_first) is not bool or (simulation_first and not consequential_undertakings):
        raise ValueError("Treatment C requires consequential undertakings and their explicit controls")
    treatment = doctrine.identity(high_volatility, ruthless_npcs)
    extreme = high_volatility or ruthless_npcs
    if extreme and (ferry_arm != "H5-E" or not persistence or not material_speech_review):
        raise ValueError("extreme role doctrine requires persistent H5-E and explicit material speech review")
    if ruthless_npcs and not faction_dynamics:
        raise ValueError("ruthless NPC doctrine requires AFD.1")
    treatment_name = ("High Volatility + AFD-R" if high_volatility and ruthless_npcs else
                      "High Volatility + AFD.1" if high_volatility and faction_dynamics else
                      "High Volatility" if high_volatility else "AFD-R")
    if type(timeout_seconds) is not int or not 1 <= timeout_seconds <= 86400:
        raise ValueError("timeout must be 1 to 86400 seconds")
    source_revision = text_field(source_revision, 120)
    if backend not in ("local", "chatgpt-relay"):
        raise ValueError("unknown pilot inference backend")
    if backend == "local":
        endpoint(base)
    root = ROOT / "strategic/scenarios/qualification"
    scenario, initial = read_json(root / SCENARIO), read_json(root / OPENING)
    extension = None
    if ferry_arm is not None:
        scenario = ferry_process.derive(scenario, ferry_arm, independent_occurrences=independent_occurrences,
                                        consequential_undertakings=consequential_undertakings, headworks_assessment=headworks_assessment)
        extension = ferry_process.opening_extension(initial, scenario)
    output = Path(output)
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    trace_path = output / "private-trace.jsonl"
    relay = output / "relay"
    if backend == "chatgpt-relay":
        relay.mkdir(mode=0o700)
    call_number = 0
    scripted_counts = {}
    model_route_counts = {}

    def log(kind, **fields):
        with trace_path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"kind": kind, **fields}, ensure_ascii=False,
                                    allow_nan=False, sort_keys=True) + "\n")
            stream.flush()
            os.fsync(stream.fileno())

    def call(role, prompt, limit):
        nonlocal call_number
        call_number += 1
        start = monotonic()
        options = {}
        usage = {}
        if advisory_recovery and backend == "local" and role == "gm_release_draft":
            options["classify_content"] = True
            if structured_draft:
                options["response_format"] = support.draft_response_format()
        log("inference_input", call_number=call_number, role=role, prompt=prompt,
            backend=backend, max_tokens=limit if backend == "local" else None,
            prompt_bytes=len(prompt.encode("utf-8")), prompt_digest=runner.digest(prompt), **options)
        try:
            if backend == "local":
                # The optional callback receives numeric provider fields only.
                result = complete_json(prompt, model, base, timeout_seconds, max_tokens=limit,
                                       **({"usage_callback": usage.update} if compact_context else {}),
                                       **options)
            else:
                stem = "%03d-%s" % (call_number, role.replace(":", "-"))
                prompt_path = relay / (stem + "-prompt.txt")
                response_path = relay / (stem + "-response.json")
                prompt_path.write_text(prompt, encoding="utf-8")
                display("PRIVATE RELAY: send ONLY " + str(prompt_path) +
                        " to a fresh isolated ChatGPT conversation using " + model +
                        ". No other prompts, history, memory, project files or tools. "
                        "Save the exact JSON reply (without Markdown fences) to " +
                        str(response_path) + ".")
                answer = input_fn(
                    "Attest fresh isolated chat and exact response saved [yes/stop]: ").strip()
                log("relay_attestation", call_number=call_number, role=role,
                    operator_response=answer, prompt_path=prompt_path.name,
                    response_path=response_path.name,
                    independence="operator-attested; not machine verified")
                if answer != "yes":
                    raise PilotStop("ChatGPT relay not attested")
                if response_path.stat().st_size > 1048576:
                    raise ValueError("relay response too large")
                result = read_json(response_path)
        except Exception as exc:
            log("inference_failure", call_number=call_number, role=role, error=str(exc),
                elapsed_seconds=round(monotonic() - start, 3),
                **({"diagnostic": exc.diagnostic} if isinstance(exc, InvalidModelContent) else {}),
                **({"provider_usage": usage or None} if compact_context else {}))
            raise
        log("inference_output", call_number=call_number, role=role, response=result,
            elapsed_seconds=round(monotonic() - start, 3),
            **({"provider_usage": usage or None,
                "parsed_response_bytes": len(json.dumps(result, ensure_ascii=False, sort_keys=True,
                                                        allow_nan=False).encode("utf-8"))}
               if compact_context else {}))
        return result

    def calculate_ferry(candidate, month, round_no):
        # This is a private calculation-only exchange after the reviewed
        # faction round has been admitted, not another decision or consent.
        # The fsynced trace binds the exact input/output to the native candidate;
        # do not introduce a synthetic decision round in the Role History.
        packet = ferry_process.referee_view(scenario, candidate)
        packet.pop("last_committed_result")  # current calculation inputs only
        prompt = ("Act as the trusted Strategic GM for a private calculation only. "
                  "Calculate the current interval independently from the supplied rules "
                  "and current values. Return exactly a JSON object with these four keys and integer values: "
                  "capacity, moved, queue_after, obstruction_after. No explanation, "
                  "future conditions, actor communication or authorization. "
                  "Do not reuse the last interval's result.\n" +
                  json.dumps(packet, ensure_ascii=False, sort_keys=True))
        # Bind dispatch before transport: a failed or uncertain model request
        # is never replaced by operator arithmetic within this configuration.
        binding = {"month": month, "round": round_no, "candidate_revision": runner.digest(candidate),
                   "call_number": call_number + 1, "prompt_digest": runner.digest(prompt)}
        log("ferry_calculation_dispatch", **binding)
        arithmetic = call("gm_ferry_calculation", prompt, 4096)
        log("ferry_manual_input", source="independent calculation-only model request via " + backend,
            arithmetic=arithmetic, **binding)
        # Validate before considering an unrelated boundary rejection, so an
        # incorrect answer cannot vanish into a subsequent round. No correction.
        ferry_process.reviewed_preview(scenario, candidate, arithmetic)
        return arithmetic, binding

    journal = None
    journal_session = uuid4().hex if persistence else None
    working = output / "working-checkpoint.json"

    def invoke(role, prompt, limit, handle=None):
        if journal is None:
            return call(role, prompt, limit)
        if handle is None:
            raise ValueError("persistent inference requires a journaled handle")
        log("journal_handle", role=role, exchange_id=handle["id"], digest=handle["digest"])
        if simulation_first:
            route = journal.resolve_simulation(handle)
            log("simulation_route", role=role, exchange_id=handle["id"], route=route)
            if route["mode"] == "script":
                phase = route["phase"]
                scripted_counts[phase] = scripted_counts.get(phase, 0) + 1
                # No model request, no relay file or attestation. Exact
                # independently evaluated output is already journaled.
                return route["normalized"] if phase == "choice" else route["response"]
            phase = route["phase"]
            model_route_counts[phase] = model_route_counts.get(phase, 0) + 1
        normalized = journal.request(handle, lambda delivered: call(role, delivered, limit))
        receipt = journal.receipt(handle["id"], handle["digest"])
        log("journal_accepted", role=role, exchange_id=handle["id"], digest=handle["digest"])
        # AFD NPC replies have one explicit private policy disposition; the
        # journal retains the full reply, and passes only native choice fields
        # to the existing faction cycle. No rewriting of substantive intent.
        if faction_dynamics and role.startswith("faction:") and handle["actor"] != PLAYER:
            return normalized
        return receipt["response"]

    def approve(label, payload):
        display(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
        answer = input_fn(label + " [yes/stop]: ").strip()
        log("operator_review", label=label, decision=answer, payload=payload)
        if answer != "yes":
            raise PilotStop(label + " not approved")

    def json_input(label):
        raw = input_fn(label + " (JSON or stop): ").strip()
        if raw == "stop":
            raise PilotStop(label)
        value = json.loads(raw)
        log("operator_input", label=label, value=value)
        return value

    state = runner.initialize(scenario)
    state = runner.establish_context(scenario, state, runner.digest(state), initial)
    if extension is not None:
        state = runner.establish_context(scenario, state, runner.digest(state), extension)
        runner.save(output / "scenario.json", scenario)
        runner.save(output / "opening-extension.json", extension)
    runner.verify_checkpoint(scenario, state)
    all_actors = sorted(scenario["actors"])
    arm_name = treatment_name if extreme else "AFD.1" if faction_dynamics else ferry_arm or "V4-D"
    log("configuration", arm=arm_name + (" + NR.1" if nonterminal_refusal else "") +
        (" + IC.1" if independent_occurrences else "") +
        (" + AFD.2/TP.3a" if consequential_undertakings else "") +
        (" + Treatment C" if simulation_first else ""),
        source_revision=source_revision, temporal_intent_policy=fd.TEMPORAL_INTENT_POLICY,
        model=model, backend=backend, base=base if backend == "local" else None,
        temperature=0 if backend == "local" else None,
        timeout_seconds=timeout_seconds if backend == "local" else None,
        persistence="CP.2a" if persistence else "control", journal_session=journal_session,
        **({"context_policy": gm.COMPACT_POLICY} if compact_context else {}),
        inference_independence=("separate stateless loopback requests" if backend == "local"
                                else "operator-attested separate ChatGPT conversations"),
        elapsed_time_includes_operator_relay=backend == "chatgpt-relay",
        advisory_recovery=advisory_recovery, structured_draft=structured_draft,
        material_speech_review=material_speech_review,
        **({"progression_policy": cycle.PROGRESSION_POLICY} if autonomous_progression else {}),
        **({"exact_transactions": tx.POLICY} if exact_transactions else {}),
        **({"faction_dynamics": afd.identity()} if faction_dynamics else {}),
        **({"role_doctrine": treatment} if extreme else {}),
        **({"refusal_policy": cycle.REFUSAL_POLICY} if nonterminal_refusal else {}),
        **({"occurrence_policy": ferry_process.OCCURRENCE_POLICY} if independent_occurrences else {}),
        **({"undertaking_policy": ferry_undertakings.POLICY} if consequential_undertakings else {}),
        **({"headworks_policy": ferry_undertakings.HEADWORKS_POLICY} if headworks_assessment else {}),
        **({"simulation_first": sf.identity(), "decision_delivery": "scripted scoped policy or explicit independent inference route"}
           if simulation_first else {}),
        months=months, actor_ids=all_actors, player=PLAYER,
        scenario_digest=runner.digest(scenario), opening_digest=runner.digest(initial),
        opening_revision=runner.digest(state), max_rounds=cycle.MAX_ROUNDS,
        operator_role="trusted referee; isolated model is proxy player",
        token_telemetry=("provider-reported when available; relay unavailable" if compact_context
                         else "not available from pilot adapter"),
        **({"opening_extension_digest": runner.digest(extension),
            "ferry_manual_source": ("independent model calculation, private trace, verified not corrected"
                if ferry_d_source == "model" else "trusted referee/operator supplied, verified not corrected")
                if ferry_arm == "H5-D" else None} if extension is not None else {}))
    runner.save(output / "month-00.json", state)
    if persistence:
        runner.save(working, state)
        journal = RoleHistory(scenario, working, output / "roles.sqlite",
                              source_revision=source_revision, session_id=journal_session,
                              player_actor=PLAYER, pilot_support=True, faction_dynamics=faction_dynamics,
                              high_volatility=high_volatility, ruthless_npcs=ruthless_npcs,
                              nonterminal_refusal=nonterminal_refusal, compact_context=compact_context,
                              simulation_first=simulation_first, exact_transactions=exact_transactions)
        journal.create()
        journal.backup(output / "month-00-pair")
    completed = 0
    declined_rounds = 0
    reviewed_occurrences = 0
    admitted_occurrences = 0
    status = "pilot_horizon"
    targeted_rounds = 0
    try:
        for month in range(1, months + 1):
            opening = state
            candidate = opening
            rounds = []
            selected = all_actors
            display("Private referee console. Month %d; opening minute %d." %
                    (month, opening["minute"]))
            if independent_occurrences and month > 1:
                occurrence_id = "month-%02d-occurrence" % month
                current = occurrence.packet(scenario, candidate)
                handle = journal.prepare_occurrence(occurrence_id)
                response = invoke("gm_independent_occurrence", occurrence.prompt(
                    current, high_volatility=high_volatility), 2048, handle)
                receipt = occurrence.review(scenario, candidate, current, response)
                approve("Confirm independent world occurrence", receipt)
                native = journal.stage_occurrence(occurrence_id, receipt["confirmation_id"])
                log("journal_staged_occurrence", round_id=occurrence_id, receipt=native)
                if journal.commit_pending() != "occurrence":
                    raise ValueError("independent occurrence did not settle exactly")
                candidate = read_json(working)
                runner.verify_checkpoint(scenario, candidate)
                rounds.append({"kind": "occurrence", "packet": current, "response": response,
                               "confirmation_id": receipt["confirmation_id"]})
                reviewed_occurrences += 1
                admitted_occurrences += int(receipt["occurrence"] is not None)
                log("occurrence_committed", month=month, receipt=receipt, revision=runner.digest(candidate))
                runner.save(output / ("month-%02d-occurrence-detached.json" % month), candidate)
            for round_no in range(1, cycle.MAX_ROUNDS + 1):
                window = fd.open_window(scenario, candidate, selected, exact_transactions=exact_transactions)
                log("opening_window", month=month, round=round_no, window=window)
                choices = {}
                round_id = "month-%02d-round-%02d" % (month, round_no)
                handles = journal.open_round(round_id, selected) if journal else {}
                # Every call starts with a separate stateless context.
                for actor, packet in window["packets"].items():
                    prompt = fd.actor_prompt(packet)
                    handle = handles.get(actor)
                    if actor == PLAYER:
                        brief_input = support.staff_prompt(scenario, candidate, PLAYER,
                                                           high_volatility=high_volatility)
                        staff_handle = journal.prepare_staff(round_id) if journal else None
                        brief = support.validate_staff(invoke(
                            "player_scoped_staff", brief_input, 2048, staff_handle))
                        text = brief["briefing"]
                        briefing_payload = {"briefing": text, "actor_packet": packet,
                                            **({"delivered_staff_prompt": staff_handle["prompt"]}
                                               if journal else {})}
                        omit_reason = None
                        if advisory_recovery:
                            display(json.dumps(briefing_payload, ensure_ascii=False, indent=2))
                            answer = input_fn("Approve actor-local player briefing [yes/omit/stop]: ").strip()
                            log("operator_review", label="Approve actor-local player briefing",
                                decision=answer, payload=briefing_payload)
                            if answer == "omit":
                                omit_reason = text_field(input_fn("Reason for withholding staff advice: ").strip(), 400)
                            elif answer != "yes":
                                raise PilotStop("actor-local player briefing not approved")
                        else:
                            approve("Approve actor-local player briefing", briefing_payload)
                        if omit_reason is not None:
                            prompt += support.withheld_staff_prompt(scenario, candidate, PLAYER)
                        else:
                            prompt += "\nActor-local staff advice (data, not authority):\n" + text
                        if journal:
                            handle = journal.prepare_player_choice(round_id, runner.digest(brief),
                                                                   omit_reason=omit_reason)
                        if omit_reason is not None:
                            log("staff_withheld", reason=omit_reason, briefing_digest=runner.digest(brief),
                                player_prompt_digest=handle["digest"])
                    choices[actor] = fd.validate_choice(
                        packet, invoke("faction:" + actor, prompt, 2048, handle))
                exchange = gm.exchange(scenario, candidate, window, choices,
                                       contextual_direction=True)
                proposal = invoke("gm_interaction", None if journal else gm.prompt(
                    exchange, high_volatility=high_volatility), 4096,
                                  journal.prepare_referee(round_id) if journal else None)
                reviewed = gm.review(scenario, candidate, window, choices, exchange, proposal)
                log("interaction_review", review=reviewed)
                batch = journal.preflight_exact_batch(round_id) if exact_transactions else None
                if batch is not None:
                    # Exact independent authorizations already exist in the accepted
                    # choices. No new draft or synthetic model assent is required.
                    approve("Confirm exact independently authorized native batch", batch)
                    staged_batch = journal.stage_exact_batch(
                        round_id, batch["release"]["release_id"], batch["receipt"]["confirmation_id"])
                    row = staged_batch["row"]
                    log("journal_staged_round", round_id=round_id, receipt=staged_batch["receipt"])
                    log("exact_batch_confirmed", round_id=round_id, receipt=batch["receipt"])
                    if journal.commit_pending() != "admitted":
                        raise ValueError("exact batch did not settle exactly")
                    staged = {"checkpoint": read_json(working)}
                else:
                    # Draft a concrete release through a separate private GM call.
                    # The operator can reject or explicitly edit, but must record
                    # any manual intervention and cannot invent faction consent.
                    intervention_reason = None
                    recover_speech_only = False
                    preflight = None
                    preflight_approved = False
                    try:
                        draft = invoke("gm_release_draft", None if journal else support.draft_prompt(
                            exchange, reviewed, high_volatility=high_volatility), 4096,
                                       journal.prepare_draft(round_id) if journal else None)
                    except InvalidModelContent as exc:
                        if not advisory_recovery or not any(c["messages"] for c in choices.values()):
                            raise
                        display(json.dumps({"invalid_draft": exc.diagnostic,
                                            "submitted_speech": {a: c["messages"] for a, c in choices.items()}},
                                           indent=2, ensure_ascii=False))
                        decision = input_fn("Release actual speech only or stop [speech/stop]: ").strip()
                        if decision != "speech":
                            raise PilotStop("malformed GM release not recovered")
                        intervention_reason = text_field(input_fn("Reason for speech-only recovery: ").strip(), 400)
                        draft = {"kind": "unilateral", "actions": {}}
                        recover_speech_only = True
                        log("advisory_recovery", mode="speech_only_invalid_draft",
                            reason=intervention_reason, diagnostic=exc.diagnostic)
                    else:
                        preflight_error = None
                        if autonomous_progression:
                            try:
                                preflight = journal.preflight_draft(round_id)
                            except ValueError as exc:
                                preflight_error = str(exc)
                            log("release_preflight", round_id=round_id, release=preflight,
                                error=preflight_error)
                        display(json.dumps({"review": reviewed, "draft": draft,
                                            **({"native_release": preflight, "preflight_error": preflight_error}
                                               if autonomous_progression else {})},
                                           ensure_ascii=False, indent=2))
                        label = ("Use draft and explicitly release exact native terms, edit, or stop"
                                 if autonomous_progression else "Use draft, edit, or stop")
                        decision = input_fn(label + " [yes/edit/stop]: ").strip()
                        log("draft_review", decision=decision, draft=draft,
                            **({"release_id": preflight["release_id"] if preflight else None}
                               if autonomous_progression else {}))
                        if decision == "edit":
                            draft = json_input("Exact edited release")
                            reason = input_fn("Reason for referee intervention: ").strip()
                            intervention_reason = text_field(reason, 400)
                            log("manual_intervention", reason=intervention_reason, draft=draft)
                        elif decision != "yes":
                            raise PilotStop("GM release not approved")
                        elif autonomous_progression:
                            if preflight is None:
                                raise PilotStop("native preflight rejected; edit with recorded basis or stop")
                            preflight_approved = True
                            log("exact_release_approved", round_id=round_id,
                                release_id=preflight["release_id"])
                    if not isinstance(draft, dict):
                        raise ValueError("invalid GM release draft")
                    args = (scenario, candidate, window, choices, exchange, proposal)
                    if draft.get("kind") == "unilateral" and set(draft) == {"kind", "actions"}:
                        release = (preflight if preflight_approved else support.preflight_release(*args, draft))
                        if not preflight_approved:
                            approve("Release independently authorized terms", release)
                        packets = cycle.authorization_packets(*args, release, release["release_id"])
                        prompt_fn = cycle.authorization_prompt
                        review_fn, confirm_fn = cycle.review_round, cycle.confirm_round
                    elif draft.get("kind") == "settlement" and set(draft) == {"kind", "offer"}:
                        release = (preflight if preflight_approved else support.preflight_release(*args, draft))
                        if not preflight_approved:
                            approve("Release exact settlement terms", release)
                        packets = settlement.consent_packets(*args, release, release["release_id"])
                        prompt_fn = settlement.consent_prompt
                        review_fn, confirm_fn = settlement.review_consent, settlement.confirm
                    else:
                        raise ValueError("invalid GM release kind/fields")
                    authorization_handles = (journal.prepare_authorizations(
                        round_id, draft["kind"], release, release["release_id"],
                        intervention_reason=intervention_reason,
                        recover_speech_only=recover_speech_only) if journal else {})
                    responses = {actor: settlement.validate_consent(
                        packet, invoke("authorization:" + actor, prompt_fn(packet), 1024,
                                       authorization_handles.get(actor)))
                        for actor, packet in packets.items()}
                    receipt = review_fn(*args, release, release["release_id"], responses)
                    log("authorization_review", receipt=receipt)
                    declined = receipt["status"] == "declined"
                    if receipt["status"] != "ready_for_referee_confirmation":
                        if not (declined and nonterminal_refusal):
                            if journal:
                                journal.reject_round(round_id, "Authorization declined.")
                            raise PilotStop("authorization declined; preserve refusal, do not substitute")
                        approve("Confirm exact declined outcome", receipt)
                        native = journal.stage_declined_round(round_id, receipt["confirmation_id"])
                        log("journal_staged_refusal", round_id=round_id, receipt=native)
                        if journal.commit_pending() != "declined":
                            raise ValueError("declined round did not settle exactly")
                        staged = {"checkpoint": read_json(working)}
                        declined_rounds += 1
                        log("refusal_resolved", round_id=round_id, receipt=receipt)
                        display("Exact release declined; no offered action or settlement admitted. "
                                "Review fresh decisions or a legitimate next time boundary.")
                    else:
                        approve("Confirm exact reviewed round", receipt)
                        if journal:
                            native = journal.stage_round(round_id, receipt["confirmation_id"])
                            log("journal_staged_round", round_id=round_id, receipt=native)
                            journal.commit_pending()
                            staged = {"checkpoint": read_json(working)}
                        else:
                            staged = confirm_fn(*args, release, release["release_id"], responses,
                                                receipt["confirmation_id"])
                    row = {"kind": ("declined_" if declined else "") + draft["kind"],
                           "window": window, "choices": choices,
                           "exchange": exchange, "proposal": proposal, "release": release,
                           "approve": release["release_id"], "responses": responses,
                           "confirmation_id": receipt["confirmation_id"]}
                rounds.append(row)
                candidate = staged["checkpoint"]
                runner.verify_checkpoint(scenario, candidate)
                log("detached_round", month=month, round=round_no, row=row,
                    revision=runner.digest(candidate))
                runner.save(output / ("month-%02d-round-%02d-detached.json" % (month, round_no)),
                            candidate)

                # Explicit boundary review: no inference or new events during replay.
                # In the opt-in pacing mode, try the existing native advance
                # after every reviewed round. No independent actor is selected by
                # guesswork or by parsing an exception string.
                action = ("advance" if autonomous_progression else
                          input_fn("Advance review, another round, or stop [advance/round/stop]: ").strip())
                log("boundary_choice", decision=action,
                    **({"route": "native_progression"} if autonomous_progression else {}))
                if action == "stop":
                    raise PilotStop("operator stopped before advance")
                if action == "advance":
                    deferred_speech = None
                    if material_speech_review:
                        speech_review = cycle.speech_review_candidates(
                            scenario, opening, rounds, required_actors=all_actors)
                        display(json.dumps(speech_review, ensure_ascii=False, indent=2))
                        deferred_speech = ([] if autonomous_progression and not speech_review["unconsidered_speech"]
                            else json_input(
                                "Ordinary unconsidered speech to defer to next independent boundary "
                                "[{id,recipient,reason, optional script_safe:true only if no new decision-relevant evidence, "
                                "terms, risk or obligation; or settled_by:confirmation_id only if exactly considered "
                                "by this same-round consent}], exclude other material or uncertain deliveries"))
                        log("speech_disposition_inputs", review=speech_review, deferred=deferred_speech)
                    windows = json_input("Outstanding material response windows [{due_minute,reason}], [] only if none")
                    basis = text_field(input_fn("Basis for safe next interval: ").strip(), 400)
                    log("advance_inputs", response_windows=windows, basis=basis)
                    ferry_manual = None
                    calculation_binding = None
                    if ferry_arm == "H5-D":
                        if ferry_d_source == "model":
                            try:
                                ferry_manual, calculation_binding = calculate_ferry(candidate, month, round_no)
                            except ferry_process.ManualArithmeticError as exc:
                                log("advance_blocked", reason=str(exc))
                                raise PilotStop("model ferry arithmetic rejected; preserve evidence, no advance") from exc
                        else:
                            display(json.dumps(ferry_process.referee_view(scenario, candidate),
                                               ensure_ascii=False, sort_keys=True))
                            source = text_field(input_fn("Record actual manual adjudicator/model and calculation basis: ").strip(), 400)
                            ferry_manual = json_input("Independently calculated ferry result {capacity,moved,queue_after,obstruction_after}")
                            log("ferry_manual_input", source=source, arithmetic=ferry_manual)
                    try:
                        if journal:
                            advance_review = journal.review_advance(
                                opening, required_actors=all_actors,
                                response_windows=windows, basis=basis, ferry_manual=ferry_manual,
                                deferred_speech=deferred_speech)
                        else:
                            advance_review = cycle.review_advance(
                                scenario, opening, rounds, required_actors=all_actors,
                                response_windows=windows, basis=basis, ferry_manual=ferry_manual,
                                deferred_speech=deferred_speech)
                    except ValueError as exc:
                        log("advance_blocked", reason=str(exc))
                        display("Advance blocked: " + str(exc))
                        if isinstance(exc, ferry_process.ManualArithmeticError):
                            raise PilotStop("manual ferry arithmetic rejected; preserve evidence, no advance") from exc
                        if autonomous_progression:
                            if not isinstance(exc, cycle.PendingDecisions):
                                raise PilotStop("native boundary needs explicit referee resolution; no automatic reroute") from exc
                            if round_no == cycle.MAX_ROUNDS:
                                raise PilotStop("bounded round limit reached; preserve unresolved decisions") from exc
                            if exc.revision != runner.digest(candidate):
                                raise PilotStop("pending-decision route does not bind current checkpoint") from exc
                            selected = list(exc.actors)
                            targeted_rounds += 1
                            log("targeted_decision_route", month=month, after_round=round_no,
                                revision=runner.digest(candidate), actors=selected)
                            continue
                    else:
                        if calculation_binding is not None:
                            log("ferry_calculation_reviewed", **calculation_binding,
                                advance_id=advance_review["advance_id"])
                        approve("Confirm next native interval", advance_review)
                        if journal:
                            native = journal.stage_advance(
                                opening, required_actors=all_actors, response_windows=windows,
                                basis=basis, advance_id=advance_review["advance_id"], ferry_manual=ferry_manual,
                                deferred_speech=deferred_speech)
                            log("journal_staged_advance", month=month, receipt=native)
                            journal.commit_pending()
                            state = read_json(working)
                        else:
                            result = cycle.confirm_advance(
                                scenario, opening, rounds, required_actors=all_actors,
                                response_windows=windows, basis=basis,
                                advance_id=advance_review["advance_id"], ferry_manual=ferry_manual,
                                deferred_speech=deferred_speech)
                            state = result["checkpoint"]
                        runner.verify_checkpoint(scenario, state)
                        completed = month
                        runner.save(output / ("month-%02d.json" % month), state)
                        log("committed_interval", month=month, review=advance_review,
                            revision=runner.digest(state))
                        if journal:
                            journal.backup(output / ("month-%02d-pair" % month))
                        break
                elif action != "round":
                    raise PilotStop("unknown boundary choice")
                if round_no == cycle.MAX_ROUNDS:
                    raise PilotStop("bounded round limit reached; preserve evidence")
                selected = json_input("Actors needing a fresh decision (list of IDs)")
            if completed != month:
                raise PilotStop("unresolved boundary")
            if month == 3 and months > 3:
                approve("Month 3 feasibility gate: continue only if scope, authority and replay hold",
                        {"completed": completed, "revision": runner.digest(state)})
    except (PilotStop, EOFError, KeyboardInterrupt) as exc:
        status = "stopped"
        log("stop", reason=str(exc))
    except Exception as exc:
        status = "failed"
        log("stop", reason=str(exc), exception=type(exc).__name__)
        raise
    finally:
        result = {"status": status, "completed_months": completed,
                  "temporal_intent_policy": fd.TEMPORAL_INTENT_POLICY,
                  "backend": backend, "requested_calls": call_number,
                  "last_committed_revision": runner.digest(state),
                  "campaign_terminal": state["minute"] >= scenario["end_minute"],
                  "classification": ("experimental " + ferry_arm + " feasibility, not causal or AAA qualification"
                                     if ferry_arm else "experimental V4-D feasibility, not causal or AAA qualification")}
        if autonomous_progression:
            result["progression_policy"] = cycle.PROGRESSION_POLICY
            result["targeted_decision_rounds"] = targeted_rounds
        if exact_transactions:
            result["exact_transactions"] = tx.POLICY
        if ferry_arm:
            result["ferry_arm"] = ferry_arm
        if faction_dynamics:
            result["classification"] = "experimental AFD.1 feasibility, not H5-D/E or causal/AAA qualification"
            result["faction_dynamics"] = afd.identity()
        if extreme:
            result["classification"] = ("experimental " + treatment_name +
                                        " feasibility, not original H5/AFD.1 or causal/AAA qualification")
            result["role_doctrine"] = treatment
        if nonterminal_refusal:
            result["refusal_policy"] = cycle.REFUSAL_POLICY
            result["resolved_declined_rounds"] = declined_rounds
            result["classification"] += "; NR.1 refusal-capable derivative"
        if independent_occurrences:
            result.update(occurrence_policy=ferry_process.OCCURRENCE_POLICY,
                          reviewed_occurrence_boundaries=reviewed_occurrences,
                          admitted_occurrences=admitted_occurrences)
            result["classification"] += "; IC.1 independent occurrence derivative"
        if ferry_arm == "H5-D" and ferry_d_source == "model":
            result["ferry_d_source"] = "model"
        if consequential_undertakings:
            result["undertaking_policy"] = ferry_undertakings.POLICY
            result["classification"] += "; AFD.2/TP.3a consequential undertaking derivative"
        if headworks_assessment:
            result["headworks_policy"] = ferry_undertakings.HEADWORKS_POLICY
        if simulation_first:
            result.update(simulation_first=sf.identity(), scripted_exchanges=scripted_counts,
                          model_routes=model_route_counts)
            result["classification"] += "; simulation-first Treatment C, not live qualification"
        if journal:
            result.update(persistence="CP.2a", journal_session=journal_session)
            if compact_context:
                result["context_policy"] = gm.COMPACT_POLICY
            try:
                working_state = read_json(working)
                runner.verify_checkpoint(scenario, working_state)
                result.update(working_revision=runner.digest(working_state),
                              working_minute=working_state["minute"])
            except (ValueError, OSError):
                result["working_checkpoint"] = "verification failed"
        runner.save(output / "result.json", result)
        log("result", **result)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True,
                        help="Exact local model ID or operator-attested ChatGPT model label")
    parser.add_argument("--backend", choices=("local", "chatgpt-relay"), default="local")
    parser.add_argument("--base", default="http://127.0.0.1:1234/v1")
    parser.add_argument("--months", type=int, default=6, choices=range(1, MAX_MONTHS + 1))
    parser.add_argument("--persistence", action="store_true",
                        help="Opt-in CP.2a journal and scoped historical recall")
    parser.add_argument("--compact-context", action="store_true",
                        help="CP.2b: deduplicate private GM evidence without dropping records; requires persistence")
    parser.add_argument("--ferry-arm", choices=("H5-D", "H5-E"),
                        help="Opt-in six-month H5 experiment; requires persistence")
    parser.add_argument("--ferry-d-source", choices=("operator", "model"), default="operator",
                        help="H5-D only: obtain arithmetic from a separate private model request instead of operator entry")
    parser.add_argument("--advisory-recovery", action="store_true",
                        help="Persistent H5: explicit staff omission; local only: confirmed malformed-draft speech recovery")
    parser.add_argument("--structured-draft", action="store_true",
                        help="Opt-in local JSON schema for GM release drafts; no automatic fallback")
    parser.add_argument("--material-speech-review", action="store_true",
                        help="Persistent H5 only: explicitly defer ordinary new speech to next decision boundary")
    parser.add_argument("--faction-dynamics", action="store_true",
                        help="Separate AFD.1 NPC policy treatment; requires persistent H5-E and material speech review")
    parser.add_argument("--high-volatility", action="store_true",
                        help="Opt-in extreme GM doctrine; persistent H5-E and material speech review")
    parser.add_argument("--ruthless-npcs", action="store_true",
                        help="Opt-in AFD-R NPC doctrine; requires --faction-dynamics")
    parser.add_argument("--nonterminal-refusal", action="store_true",
                        help="NR.1: resolve valid declined releases without aborting; persistent H5 with material speech review")
    parser.add_argument("--independent-occurrences", action="store_true",
                        help="IC.1: independent external occurrence after elapsed month and funded Towns charter; requires NR.1 H5-E")
    parser.add_argument("--consequential-undertakings", action="store_true",
                        help="AFD.2/TP.3a: consented charter reimbursement and Guild survey; requires IC.1 and AFD.1")
    parser.add_argument("--headworks-assessment", action="store_true",
                        help="TP.1d: separate synthetic Ridge assessment/maintenance derivative; requires consequential undertakings")
    parser.add_argument("--simulation-first", action="store_true",
                        help="Treatment C: execute scoped modeled NPC policy and routine releases; independent inference on exceptions")
    parser.add_argument("--autonomous-progression", action="store_true",
                        help="TP.1e: preflight exact release and route only native unresolved actors; persistent H5-E with material speech review")
    parser.add_argument("--exact-transactions", action="store_true",
                        help="TP.1e.2: explicit packet-bound exact orders and compatible native settlement batches")
    parser.add_argument("--timeout-seconds", type=int, default=120,
                        help="Local request timeout; default 120, relay unaffected")
    parser.add_argument("--source-revision", required=True, help="Record the actual checked-out revision")
    parser.add_argument("--output", required=True, type=Path, help="New PRIVATE output directory")
    args = parser.parse_args(argv)
    result = run(args.model, args.output, base=args.base, months=args.months,
                 source_revision=args.source_revision, backend=args.backend,
                 persistence=args.persistence, timeout_seconds=args.timeout_seconds,
                 ferry_arm=args.ferry_arm, ferry_d_source=args.ferry_d_source,
                 advisory_recovery=args.advisory_recovery, structured_draft=args.structured_draft,
                 material_speech_review=args.material_speech_review, faction_dynamics=args.faction_dynamics,
                 high_volatility=args.high_volatility, ruthless_npcs=args.ruthless_npcs,
                 nonterminal_refusal=args.nonterminal_refusal,
                 independent_occurrences=args.independent_occurrences, compact_context=args.compact_context,
                 consequential_undertakings=args.consequential_undertakings, simulation_first=args.simulation_first,
                 headworks_assessment=args.headworks_assessment,
                 autonomous_progression=args.autonomous_progression, exact_transactions=args.exact_transactions)
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "pilot_horizon" else 1


if __name__ == "__main__":
    raise SystemExit(main())

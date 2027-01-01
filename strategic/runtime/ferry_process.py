"""H5.1 Strait Compact experiment only: one owned queue and latent condition.

No generic process registry, new account authority, event scheduler, or shadow
world state. The scenario holds the frozen tape; only current/due observations
leave the trusted host. H5-D supplies reviewed arithmetic; H5-E computes it.
"""
from copy import deepcopy
from age_runtime.core.persistence import digest
from strategic.runtime.reserve_accounting import _change
from strategic.runtime import establishment, ferry_undertakings as undertakings
from strategic.runtime.communications import text_field


BASE = "da952f20aab550799a6f6fd2695528ad1a7e69d36fcb5b2301fdf814d458ad8c"
OPENING = "d132475a7aaae73013a4d1ff7b38115644701bc3d03badda1e6d779186fcdf9b"
WEATHER = (0, 1, 1, 0, 1, 0)
Q = "ferry_queue"
S = "latent_obstruction"
OWNER = "towns"
REPORTER = "maris"
CAPACITY = 6
ARRIVALS = 4
RECORD = "ferry_maintenance"
MANUAL = "ferry_manual"
OCCURRENCE = establishment.OCCURRENCE_ORIGIN
OCCURRENCE_POLICY = "IC.1"
CHARTER = "ferry_charter"
TREASURY = "towns_treasury"
CHARTER_COST = 10
CHARTER_SLOTS = 2
CHARTER_AUTHORIZATION = ("Spend 10 of the Towns' own discretionary credits on the currently "
                         "offered independent charter, adding up to two service slots this interval; "
                         "actual crossings depend on available cargo. No third-party funds or new rights.")
AUTHORIZATION = ("Allocate the Towns' own routine service crew to channel maintenance "
                 "for this interval; this can displace one available cargo service slot. "
                 "No guaranteed crossing, third-party labor, funds or access.")
RULES = ("Private calculation: available slots=max(0, 6-2*obstruction-weather); "
         "effective capacity=max(0, available slots-maintenance); "
         "moved=min(opening queue, effective capacity); closing queue=opening queue-moved+4; "
         "closing obstruction=clamp(opening obstruction+weather-maintenance,0,3). "
         "Maintenance is 1 only for an accepted current interval allocation. "
         "Weather is 0 normal or 1 rough. Arrivals join after movement. "
         "Maintenance changes subsequent capacity, not completed crossings. "
         "The exact condition and arithmetic are referee-only; never infer cause from a delayed report.")


def derive(base, arm, *, weather=WEATHER, independent_occurrences=False, consequential_undertakings=False, headworks_assessment=False):
    """Separate prospective derivative of the exact frozen source, never edit it."""
    if digest(base) != BASE:
        raise ValueError("H5 requires the exact frozen Strait Compact scenario")
    if arm not in ("H5-D", "H5-E"):
        raise ValueError("unknown H5 ferry arm")
    if type(independent_occurrences) is not bool or (independent_occurrences and arm != "H5-E"):
        raise ValueError("IC.1 requires a separate H5-E derivative")
    if type(consequential_undertakings) is not bool or (consequential_undertakings and not independent_occurrences):
        raise ValueError("AFD.2/TP.3a requires a distinct IC.1 derivative")
    if type(headworks_assessment) is not bool or (headworks_assessment and not consequential_undertakings):
        raise ValueError("TP.1d headworks requires consequential undertakings")
    tape = list(weather)
    if len(tape) != 6 or any(type(w) is not int or w not in (0, 1) for w in tape):
        raise ValueError("H5 requires six precommitted weather inputs")
    s = deepcopy(base)
    s["id"] = "strait-compact-" + arm.lower() + ("" if tuple(tape) == WEATHER else "-probe")
    s["end_minute"] = 48 * s["turn_minutes"]
    s["initial"] = {Q: 6, S: 0}
    s["actors"][OWNER]["visible_keys"] = [Q]
    s["actors"][REPORTER]["visible_keys"] = [Q]
    s["actors"][REPORTER]["report_delay_minutes"] = {Q: s["turn_minutes"]}
    s["stock_accounts"] = {"ferry": {"owner": OWNER, "key": Q, "unit": "lots"}}
    s["ferry_process"] = {"arm": arm, "weather": tape}
    if independent_occurrences:
        s["id"] += "-ic1"
        s["ferry_process"]["occurrence_policy"] = OCCURRENCE_POLICY
        s["initial"][TREASURY] = 30  # exact frozen Towns opening discretionary credits
        s["actors"][OWNER]["visible_keys"].append(TREASURY)
        s["stock_accounts"][TREASURY] = {"owner": OWNER, "key": TREASURY, "unit": "credits"}
        s["action_catalog"] = {CHARTER: {"actors": [OWNER], "description": CHARTER_AUTHORIZATION}}
        s["stock_actions"] = {CHARTER: {"source": TREASURY, "destination": None,
                                         "amount": CHARTER_COST, "purpose": "External ferry charter"}}
    if consequential_undertakings:
        undertakings.extend(s)
        s["action_catalog"][CHARTER]["description"] = charter_authorization(s)
    if headworks_assessment:
        undertakings.extend_headworks(s)
    return s


def charter_authorization(scenario):
    return CHARTER_AUTHORIZATION + (" Share the actual paid charter invoice (month and cost only, no treasury) "
                                    "with Maris when the purchase is completed; no reimbursement is owed."
                                    if undertakings.enabled(scenario) else "")


def opening_extension(opening, scenario):
    if digest(opening) != OPENING or not enabled(scenario):
        raise ValueError("H5 requires the exact frozen Strait Compact opening")
    # Separate reviewed opening batch; 12 original records already fill the
    # existing maximum. No future tape, obstruction truth or private aims here.
    def detail(ident, label, description, audience):
        return {"id": ident, "kind": "administrative_detail", "label": label,
                "description": description, "audience": audience,
                "basis": "Common synthetic H5 opening extension."}
    result = {"details": [
        detail("inc:ferry_service", "Ferry service",
               "The normal ferry service estimate is six cargo lots per month; actual throughput can differ.",
               sorted(scenario["actors"])),
        detail("inc:ferry_crew", "Routine ferry crew",
               "The Towns can allocate their own single routine crew to maintenance each month. "
               "This uses service time; no third-party labor is assumed.", [OWNER]),
        detail("inc:ferry_reporting", "Ferry reports",
               "Maris receives the Towns' queue report one complete month later; no opening report has arrived.",
               [OWNER, REPORTER]),
    ]}
    if occurrence_enabled(scenario):
        result["details"].append(detail("inc:towns_charter_account", "Discretionary treasury",
            "The Towns' opening 30 credits are a tracked discretionary balance, not recurring income. "
            "Use the current account, not the opening figure. A confirmed independent external charter "
            "may be available for a limited period; no purchase is implied by availability.", [OWNER]))
    if undertakings.enabled(scenario):
        result["details"].extend([
            detail("inc:charter_invoice_reporting", "Charter purchase reporting",
                   "For this derivative, exact charter purchases authorize a dated paid invoice report (month and cost only) "
                   "to Maris on completion. No automatic repayment or obligation. A separately consented five-credit "
                   "partial reimbursement is supported once per invoice.", ["maris", OWNER]),
            detail("inc:maris_account", "Tracked Maris account",
                   "The opening 80 credits and 20-credit reserve are author configuration; use the current account.",
                   ["maris"]),
            detail("inc:guild_account", "Tracked Guild account",
                   "The opening 25 credits are a tracked balance; use the current account.", ["guild"]),
            detail("inc:channel_inspection", "Independent channel inspection",
                   "A three-credit Guild-funded independent channel inspection may be agreed with Towns; "
                   "the actual dated finding is shared only with Guild and Towns.", ["guild", OWNER]),
        ])
    if undertakings.headworks_enabled(scenario):
        result["details"].append(detail("inc:ridge_headworks_account", "Headworks assessment authority",
            "Ridge has a tracked opening 55-credit treasury. It can commission one owned headworks assessment for 2 credits using its major undertaking capacity for one month. The actual service condition is not yet measured; any supported repair option is available only after the dated finding.", ["ridge"]))
    return result


def enabled(s):
    return "ferry_process" in s


def occurrence_enabled(s):
    return s.get("ferry_process", {}).get("occurrence_policy") == OCCURRENCE_POLICY


def validate(s):
    if not enabled(s):
        return
    cfg = s["ferry_process"]
    if (not isinstance(cfg, dict) or set(cfg) not in ({"arm", "weather"},
            {"arm", "weather", "occurrence_policy"}, {"arm", "weather", "occurrence_policy", "undertaking_policy"},
            {"arm", "weather", "occurrence_policy", "undertaking_policy", "headworks_policy"})
            or not isinstance(cfg["weather"], list)
            or ("occurrence_policy" in cfg and cfg["occurrence_policy"] != OCCURRENCE_POLICY)
            or ("undertaking_policy" in cfg and not undertakings.enabled(s))
            or ("headworks_policy" in cfg and not undertakings.headworks_enabled(s))):
        raise ValueError("invalid H5 process configuration")
    # Strict scenario-local writer boundary. Reconstruct and pin the original
    # before comparing the whole derivative; no alternative writer, exposed
    # latent condition, extra account or changed source is admitted.
    base = deepcopy(s)
    for name in ("ferry_process", "stock_accounts"):
        base.pop(name, None)
    if occurrence_enabled(s):
        for name in ("action_catalog", "stock_actions"):
            base.pop(name, None)
    base.update(id="strait-compact-s5a-experiment", end_minute=2073601, initial={})
    actors = (OWNER, REPORTER, "guild") if undertakings.enabled(s) else (OWNER, REPORTER)
    if undertakings.headworks_enabled(s):
        actors += ("ridge",)
    for actor in actors:
        profile = base.get("actors", {}).get(actor)
        if not isinstance(profile, dict):
            raise ValueError("H5 requires the frozen owner and report recipient")
        profile.pop("visible_keys", None)
        profile.pop("report_delay_minutes", None)
    if s != derive(base, cfg["arm"], weather=cfg["weather"],
                   independent_occurrences=occurrence_enabled(s), consequential_undertakings=undertakings.enabled(s),
                   headworks_assessment=undertakings.headworks_enabled(s)):
        raise ValueError("H5 scenario differs from the pinned process derivative")


def current_weather(s, state):
    tape = s["ferry_process"]["weather"]
    return tape[state["turn"]] if state["turn"] < len(tape) else None


def _current_records(state, kind):
    return [r for r in state["requests"] if r.get("origin") == kind
            and r["turn"] == state["turn"]]


def allocation(state):
    records = _current_records(state, RECORD)
    if len(records) > 1:
        raise ValueError("conflicting ferry maintenance allocations")
    return records[0] if records else None


def _require_interval(s, state):
    if (not enabled(s) or state["minute"] >= s["end_minute"]
            or state["minute"] != state["turn"] * s["turn_minutes"]
            or current_weather(s, state) is None):
        raise ValueError("no precommitted H5 interval available")


def _receipt_id(value):
    if not isinstance(value, str) or len(value) != 64 or any(c not in "0123456789abcdef" for c in value):
        raise ValueError("exact native review receipt required")
    return value


def require_maintenance(s, state, actor):
    _require_interval(s, state)
    if actor != OWNER or allocation(state) is not None:
        raise ValueError("maintenance requires unallocated Towns crew this interval")


def append_maintenance(s, state, actor, receipt):
    """Trusted cycle/replay only; the cycle validates exact delivered consent."""
    require_maintenance(s, state, actor)
    result = deepcopy(state)
    result["requests"].append({"actor": actor, "action": None, "origin": RECORD,
        "status": "authorized", "turn": state["turn"], "minute": state["minute"],
        "sequence": len(state["requests"]) + 1, "receipt": _receipt_id(receipt)})
    return result


def occurrence_record(state):
    rows = _current_records(state, OCCURRENCE)
    if len(rows) > 1:
        raise ValueError("duplicate independent occurrence boundary")
    return rows[0] if rows else None


def require_occurrence_boundary(s, state):
    _require_interval(s, state)
    if (not occurrence_enabled(s) or state["turn"] < 1 or
            any(r["turn"] == state["turn"] for r in state["requests"])):
        raise ValueError("IC.1 occurrence requires the fresh elapsed month opening")


def validate_occurrence(s, event):
    """One bounded, independent current circumstance; no arbitrary writes."""
    if event is None:
        return None
    if not isinstance(event, dict) or set(event) != {
            "label", "truth", "report", "audience", "basis", "capacity_delta", "charter_offer"}:
        raise ValueError("invalid independent occurrence fields")
    audience = event["audience"]
    delta, offer = event["capacity_delta"], event["charter_offer"]
    if (not isinstance(audience, list) or any(not isinstance(a, str) or a not in s["actors"] for a in audience)
            or len(set(audience)) != len(audience) or type(delta) is not int or not -3 <= delta <= 3
            or type(offer) is not bool or ((delta or offer) and OWNER not in audience)):
        raise ValueError("invalid occurrence scope or bounded material effect")
    if not audience and event["report"] is not None:
        raise ValueError("private occurrence has no actor report")
    return {"label": text_field(event["label"], 80), "truth": text_field(event["truth"], 400),
            "report": text_field(event["report"], 400) if audience else None,
            "audience": sorted(audience), "basis": text_field(event["basis"], 240),
            "capacity_delta": delta, "charter_offer": offer}


def occurrence_receipt(state, packet_id, event):
    body = {"revision": digest(state), "packet_id": _receipt_id(packet_id),
            "occurrence": event, "status": "requires_referee_confirmation"}
    return {**body, "confirmation_id": digest(body)}


def append_occurrence(s, state, event, receipt, packet_id):
    """Private reviewed fact with optional native current-interval input.

    Scoped reports use existing establishment records. A private/no occurrence
    has no disclosed detail; it still binds the single reviewed boundary.
    """
    require_occurrence_boundary(s, state)
    event = validate_occurrence(s, event)
    if receipt != occurrence_receipt(state, packet_id, event)["confirmation_id"]:
        raise ValueError("independent occurrence receipt differs from exact current event")
    if event and event["audience"]:
        result = establishment.append(s, state, {"details": [{
            "id": establishment.OCCURRENCE_PREFIX + str(state["turn"]), "kind": "setting_detail",
            "label": event["label"], "description": event["report"], "audience": event["audience"],
            "basis": "Reviewed independent occurrence; receipt " + receipt}]}, occurrence=True)
        record = result["requests"][-1]
    else:
        result = deepcopy(state)
        record = {"actor": None, "action": None, "turn": state["turn"], "minute": state["minute"],
                  "sequence": len(state["requests"]) + 1, "establishment": {"details": []}}
        result["requests"].append(record)
    record.update(origin=OCCURRENCE, status="reviewed", occurrence=event, receipt=receipt,
                  packet_id=packet_id)
    return result


def charter_allocation(state):
    rows = _current_records(state, CHARTER)
    if len(rows) > 1:
        raise ValueError("duplicate charter allocation")
    return rows[0] if rows else None


def charter_available(s, state):
    if not occurrence_enabled(s) or state["minute"] >= s["end_minute"]:
        return False
    record = occurrence_record(state)
    return bool(record and record["occurrence"] and record["occurrence"]["charter_offer"]
                and charter_allocation(state) is None and state["values"][TREASURY] >= CHARTER_COST)


def require_charter(s, state, actor):
    _require_interval(s, state)
    if actor != OWNER or not charter_available(s, state):
        raise ValueError("charter requires current offer, own Towns funds and unused allocation")


def append_charter(s, state, actor, receipt):
    """Journaled exact authorization; native stock writer spends at advancement."""
    require_charter(s, state, actor)
    result = deepcopy(state)
    result["requests"].append({"actor": actor, "action": CHARTER, "origin": CHARTER,
        "status": "validated_request", "turn": state["turn"], "minute": state["minute"],
        "sequence": len(state["requests"]) + 1, "receipt": _receipt_id(receipt)})
    return result


def preview(s, state):
    """Private prospective calculation only (also validates manual D input)."""
    _require_interval(s, state)
    q, obstruction = state["values"][Q], state["values"][S]
    if type(q) is not int or q < 0 or type(obstruction) is not int or not 0 <= obstruction <= 3:
        raise ValueError("invalid H5 opening condition")
    weather = current_weather(s, state)
    maintenance = allocation(state)
    m = int(maintenance is not None)
    occurrence = occurrence_record(state) if occurrence_enabled(s) else None
    event = occurrence["occurrence"] if occurrence else None
    charter = charter_allocation(state) if occurrence_enabled(s) else None
    delta = event["capacity_delta"] if event else 0
    # Charter provides genuinely additional service independent of routine crew.
    capacity = max(0, max(0, CAPACITY - 2 * obstruction - weather + delta) - m) + (
        CHARTER_SLOTS if charter else 0)
    moved = min(q, capacity)
    return {"opening_minute": state["minute"], "minute": state["minute"] + s["turn_minutes"],
            "queue_before": q, "obstruction_before": obstruction, "weather": weather,
            "maintenance": m, "maintenance_receipt": maintenance["receipt"] if m else None,
            "capacity": capacity, "moved": moved, "arrivals": ARRIVALS,
            "queue_after": q - moved + ARRIVALS,
            "obstruction_after": min(3, max(0, obstruction + weather - m)),
            **({"occurrence_receipt": occurrence["receipt"] if occurrence else None,
                "external_capacity_delta": delta, "charter": bool(charter),
                "charter_receipt": charter["receipt"] if charter else None,
                "charter_cost": CHARTER_COST if charter else 0}
               if occurrence_enabled(s) else {})}


RESULT_FIELDS = ("capacity", "moved", "queue_after", "obstruction_after")


class ManualArithmeticError(ValueError):
    """D did not independently supply the required valid current result."""


def reviewed_preview(s, state, manual=None):
    row = preview(s, state)
    if s["ferry_process"]["arm"] == "H5-D":
        if (not isinstance(manual, dict) or set(manual) != set(RESULT_FIELDS)
                or any(type(manual[k]) is not int or manual[k] != row[k] for k in RESULT_FIELDS)):
            raise ManualArithmeticError("H5-D requires exact independently supplied current interval arithmetic")
        # D supplies these values; verification never substitutes a correction.
        row.update(manual)
    elif manual is not None:
        raise ValueError("H5-E cannot accept manual replacement arithmetic")
    return row


def append_manual(s, state, manual, receipt):
    if not enabled(s) or s["ferry_process"]["arm"] != "H5-D" or _current_records(state, MANUAL):
        raise ValueError("manual ferry ruling unavailable or already recorded")
    reviewed_preview(s, state, manual)
    result = deepcopy(state)
    result["requests"].append({"actor": None, "action": None, "origin": MANUAL,
        "status": "reviewed", "turn": state["turn"], "minute": state["minute"],
        "sequence": len(state["requests"]) + 1, "receipt": _receipt_id(receipt),
        "arithmetic": deepcopy(manual)})
    return result


def resolve(s, state, minute):
    """Single native writer for the process-owned quantity and latent condition."""
    if not enabled(s):
        return
    if occurrence_enabled(s):
        if state["turn"] and occurrence_record(state) is None:
            raise ValueError("IC.1 requires reviewed occurrence boundary before advance")
        charter = charter_allocation(state)
        if charter and charter.get("fulfillment") != "stock_expended":
            raise ValueError("charter cannot add capacity without native stock expenditure")
    manuals = _current_records(state, MANUAL)
    if len(manuals) > 1:
        raise ValueError("conflicting ferry rulings")
    manual = manuals[0] if manuals else None
    row = reviewed_preview(s, state, manual["arithmetic"] if manual else None)
    if minute != row["minute"] or len(state["ferry_results"]) != state["turn"]:
        raise ValueError("ferry process requires one complete interval")
    origin = "ferry:" + str(minute)
    _change(state, minute, origin + ":crossed", Q, -row["moved"])
    _change(state, minute, origin + ":arrival", Q, row["arrivals"])
    _change(state, minute, origin + ":condition", S, row["obstruction_after"] - row["obstruction_before"])
    if state["values"][Q] != row["queue_after"] or state["values"][S] != row["obstruction_after"]:
        raise ValueError("ferry result differs from native ledger")
    state["ferry_results"].append({**row, "manual_receipt": manual["receipt"] if manual else None})


def actor_view(s, state, actor):
    if not enabled(s) or actor != OWNER:
        return {}
    w = current_weather(s, state)
    # Only observable service outcomes and contemporary conditions. No actual
    # obstruction, formulas, seed, future weather or adjudication receipt.
    return {"ferry_service": {"nominal_monthly_lots": CAPACITY,
        "current_conditions": "rough" if w == 1 else "normal" if w == 0 else "not reported",
        "crew_allocated_this_interval": allocation(state) is not None,
        "completed_service": [{"minute": r["minute"], "lots_crossed": r["moved"],
            "new_lots": r["arrivals"], "remaining_lots": r["queue_after"],
            "crew_used": bool(r["maintenance"]),
            **({"charter_used": r["charter"], "charter_credits_spent": r["charter_cost"]}
               if occurrence_enabled(s) else {})} for r in state["ferry_results"]],
        **({"current_external_service_change_lots": (
                occurrence_record(state)["occurrence"]["capacity_delta"]
                if occurrence_record(state) and occurrence_record(state)["occurrence"] else 0),
            "charter_offer": charter_authorization(s) if (
                occurrence_record(state) and occurrence_record(state)["occurrence"] and
                occurrence_record(state)["occurrence"]["charter_offer"]) else None,
            "charter_affordable": state["values"][TREASURY] >= CHARTER_COST,
            "charter_committed_this_interval": bool(charter_allocation(state))}
           if occurrence_enabled(s) else {})}}


def referee_view(s, state):
    if not enabled(s):
        return None
    last = deepcopy(state["ferry_results"][-1]) if state["ferry_results"] else None
    result = {"scope": "REFEREE ONLY; actual hidden state, not actor knowledge",
        "minute": state["minute"], "arm": s["ferry_process"]["arm"],
        "queue": state["values"][Q], "latent_obstruction": state["values"][S],
        "current_weather": current_weather(s, state), "maintenance_authorized": bool(allocation(state)),
        "rules": RULES, "last_committed_result": last}
    if occurrence_enabled(s):
        record = occurrence_record(state)
        result["rules"] += (" IC.1: apply the reviewed external capacity delta to ordinary slots "
                            "before maintenance; add two independent charter slots only when exact "
                            "Towns consent reserves the charter and the native stock debit succeeds. "
                            "Charge 10 credits once at interval end, not on proposal. All external "
                            "service changes and offers expire after the current interval.")
        result.update(occurrence_policy=OCCURRENCE_POLICY,
                      current_occurrence=deepcopy(record["occurrence"]) if record else None,
                      current_towns_treasury=state["values"][TREASURY],
                      charter_available=charter_available(s, state),
                      charter_authorized=bool(charter_allocation(state)))
    if undertakings.enabled(s):
        result["consequential_undertakings"] = undertakings.referee_view(s, state)
    if s["ferry_process"]["arm"] == "H5-E":
        candidates = []
        if last and last["queue_after"] > last["queue_before"]:
            candidates.append("The backlog grew; consider consequential operational constraints and scoped reports.")
        if last and len(state["ferry_results"]) > 1 and last["moved"] < state["ferry_results"][-2]["moved"]:
            candidates.append("Throughput fell compared with the previous completed interval.")
        if state["values"][Q] >= 8:
            candidates.append("The backlog warrants material attention; do not presume a crisis or prescribe a response.")
        result["attention_candidates"] = candidates
    return result

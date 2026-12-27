"""H5.1 Strait Compact experiment only: one owned queue and latent condition.

No generic process registry, new account authority, event scheduler, or shadow
world state. The scenario holds the frozen tape; only current/due observations
leave the trusted host. H5-D supplies reviewed arithmetic; H5-E computes it.
"""
from copy import deepcopy
from age_runtime.core.persistence import digest
from strategic.runtime.reserve_accounting import _change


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


def derive(base, arm, *, weather=WEATHER):
    """Separate prospective derivative of the exact frozen source, never edit it."""
    if digest(base) != BASE:
        raise ValueError("H5 requires the exact frozen Strait Compact scenario")
    if arm not in ("H5-D", "H5-E"):
        raise ValueError("unknown H5 ferry arm")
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
    return s


def opening_extension(opening, scenario):
    if digest(opening) != OPENING or not enabled(scenario):
        raise ValueError("H5 requires the exact frozen Strait Compact opening")
    # Separate reviewed opening batch; 12 original records already fill the
    # existing maximum. No future tape, obstruction truth or private aims here.
    def detail(ident, label, description, audience):
        return {"id": ident, "kind": "administrative_detail", "label": label,
                "description": description, "audience": audience,
                "basis": "Common synthetic H5 opening extension."}
    return {"details": [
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


def enabled(s):
    return "ferry_process" in s


def validate(s):
    if not enabled(s):
        return
    cfg = s["ferry_process"]
    if not isinstance(cfg, dict) or set(cfg) != {"arm", "weather"} or not isinstance(cfg["weather"], list):
        raise ValueError("invalid H5 process configuration")
    # Strict scenario-local writer boundary. Reconstruct and pin the original
    # before comparing the whole derivative; no alternative writer, exposed
    # latent condition, extra account or changed source is admitted.
    base = deepcopy(s)
    for name in ("ferry_process", "stock_accounts"):
        base.pop(name, None)
    base.update(id="strait-compact-s5a-experiment", end_minute=2073601, initial={})
    for actor in (OWNER, REPORTER):
        profile = base.get("actors", {}).get(actor)
        if not isinstance(profile, dict):
            raise ValueError("H5 requires the frozen owner and report recipient")
        profile.pop("visible_keys", None)
        profile.pop("report_delay_minutes", None)
    if s != derive(base, cfg["arm"], weather=cfg["weather"]):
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


def preview(s, state):
    """Private prospective calculation only (also validates manual D input)."""
    _require_interval(s, state)
    q, obstruction = state["values"][Q], state["values"][S]
    if type(q) is not int or q < 0 or type(obstruction) is not int or not 0 <= obstruction <= 3:
        raise ValueError("invalid H5 opening condition")
    weather = current_weather(s, state)
    maintenance = allocation(state)
    m = int(maintenance is not None)
    capacity = max(0, max(0, CAPACITY - 2 * obstruction - weather) - m)
    moved = min(q, capacity)
    return {"opening_minute": state["minute"], "minute": state["minute"] + s["turn_minutes"],
            "queue_before": q, "obstruction_before": obstruction, "weather": weather,
            "maintenance": m, "maintenance_receipt": maintenance["receipt"] if m else None,
            "capacity": capacity, "moved": moved, "arrivals": ARRIVALS,
            "queue_after": q - moved + ARRIVALS,
            "obstruction_after": min(3, max(0, obstruction + weather - m))}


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
            "crew_used": bool(r["maintenance"])} for r in state["ferry_results"]]}}


def referee_view(s, state):
    if not enabled(s):
        return None
    last = deepcopy(state["ferry_results"][-1]) if state["ferry_results"] else None
    result = {"scope": "REFEREE ONLY; actual hidden state, not actor knowledge",
        "minute": state["minute"], "arm": s["ferry_process"]["arm"],
        "queue": state["values"][Q], "latent_obstruction": state["values"][S],
        "current_weather": current_weather(s, state), "maintenance_authorized": bool(allocation(state)),
        "rules": RULES, "last_committed_result": last}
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

"""Scenario-local causal clocks and DXD Encounter Tension.

No generic expression evaluator or model-authored mutations. Effects are
limited to declared flags and observations; hidden clocks stay private.
"""
from datetime import datetime
from random import Random

def eligible(state, spec):
    return (all(f in state["flags"] for f in spec.get("requires_flags", []))
            and not any(f in state["flags"] for f in spec.get("excludes_flags", []))
            and (not spec.get("locations") or state["location"] in spec["locations"]))

def clock_eligible(state, cfg):
    """Only explicitly personal execution requires a capable actor."""
    from age_runtime.core import dxd_injury
    actor = cfg.get("personal_actor")
    return (eligible(state, cfg)
            and (actor is None or not dxd_injury.incapacitated(
                state["npcs"][actor].get("injury"))))


def validate_scope(spec, locations, *, flag_keys=("requires_flags", "excludes_flags")):
    if "locations" in spec:
        scope = spec["locations"]
        if not isinstance(scope, list) or not scope or any(
                not isinstance(location, str) or location not in locations for location in scope):
            raise ValueError("invalid event location scope")
    for key in flag_keys:
        if key in spec:
            flags = spec[key]
            if not isinstance(flags, list) or any(not isinstance(f, str) or not f.strip() for f in flags):
                raise ValueError("invalid event flag scope")
            if len(set(flags)) != len(flags):
                raise ValueError("duplicate event flag")
    if set(spec.get(flag_keys[0], [])) & set(spec.get(flag_keys[1], [])):
        raise ValueError("contradictory event flag scope")


def validate_dated(rules):
    locations = set(rules["locations"])
    start, end = datetime.fromisoformat(rules["start"]), datetime.fromisoformat(rules["end"])
    ids = set()
    for event in rules.get("events", []):
        eid = event.get("id")
        if not isinstance(eid, str) or not eid.strip() or eid in ids:
            raise ValueError("invalid or duplicate dated event identity")
        ids.add(eid)
        try:
            at = datetime.fromisoformat(event["at"])
            if not start <= at <= end:
                raise ValueError("dated event outside scenario horizon")
        except (TypeError, KeyError) as exc:
            raise ValueError("invalid dated event time") from exc
        validate_scope(event, locations, flag_keys=("visible_requires", "visible_excludes"))
        if "grant" in event and (not isinstance(event["grant"], list) or any(
                not isinstance(f, str) or not f.strip() for f in event["grant"])):
            raise ValueError("invalid dated event grants")
        if "observation" in event and (not isinstance(event["observation"], str) or not event["observation"].strip()):
            raise ValueError("invalid dated event observation")
        if "interrupt_activity" in event and type(event["interrupt_activity"]) is not bool:
            raise ValueError("invalid dated event interruption")


def validate(rules):
    from age_runtime.mythos import fear_cascades
    fear_cascades.validate(rules)
    if "timed_clock_observation_policy" in rules and (
            rules["timed_clock_observation_policy"] != "anchored_v1"
            or not rules.get("activity") or not rules.get("spatial")
            or not rules.get("event_clocks")):
        raise ValueError("invalid timed clock observation policy")
    locations = set(rules["locations"])
    actions = {a["id"] for a in rules["actions"]}
    for key, cfg in rules.get("event_clocks", {}).items():
        validate_scope(cfg, locations)
        validate_scope(cfg.get("visibility", {}), locations)
        if "personal_actor" in cfg:
            actor = cfg["personal_actor"]
            if not isinstance(actor, str) or actor not in rules.get("native_npc_injury", []):
                raise ValueError("personal Event Clock requires selected consequential NPC")
        if type(cfg["segments"]) is not int or cfg["segments"] <= 0 or not cfg.get("source") or not cfg.get("name"):
            raise ValueError("invalid Event Clock")
        if not cfg.get("triggers") and not cfg.get("interval_seconds"):
            raise ValueError("Event Clock needs a trigger")
        if "interval_seconds" in cfg and (type(cfg["interval_seconds"]) is not int or cfg["interval_seconds"] <= 0):
            raise ValueError("invalid Event Clock interval")
        for trigger in cfg.get("triggers", []):
            if trigger["action"] not in actions or trigger.get("outcome", "any") not in ("any", "success", "failure") or type(trigger["marks"]) is not int or trigger["marks"] <= 0:
                raise ValueError("invalid Event Clock trigger")
        if not cfg.get("grant"):
            raise ValueError("Event Clock needs consequence")
    if "clock_response_windows" in rules:
        keys = rules["clock_response_windows"]
        clocks = rules.get("event_clocks", {})
        if (not isinstance(keys, list) or not keys
                or any(not isinstance(key, str) or key not in clocks for key in keys)
                or len(set(keys)) != len(keys)):
            raise ValueError("invalid reviewed clock response windows")
        for key in keys:
            cfg = clocks[key]
            if (not cfg.get("interval_seconds") or not isinstance(cfg.get("observation"), str)
                    or not cfg["observation"].strip() or not cfg.get("visibility", {}).get("locations")):
                raise ValueError("response window requires timed, locally observable consequence")
    ids = set()
    for entry in rules.get("encounter_table", []):
        validate_scope(entry, locations)
        if entry["id"] in ids or type(entry["weight"]) is not int or entry["weight"] <= 0 or not entry.get("locations") or not set(entry["locations"]) <= locations or not entry.get("observation"):
            raise ValueError("invalid encounter entry")
        ids.add(entry["id"])
    if rules.get("encounter_table") and not rules.get("encounter_exposure_locations"):
        raise ValueError("encounter table needs exposure scope")
    if not set(rules.get("encounter_exposure_locations", [])) <= locations:
        raise ValueError("invalid encounter exposure location")

def initial(rules):
    validate(rules)
    return {"clocks": {key: {"marks": 0, "resolved": False, "seconds": 0}
                       for key in rules.get("event_clocks", {})},
            "encounter": {"dice": 0, "seconds": 0, "checks": [], "seen": []},
            "ledger": []}

def mark(state, key, cfg, amount, *, in_transit=False):
    data = state["narrative_events"]
    clock = data["clocks"][key]
    if clock["resolved"] or not amount:
        return
    clock["marks"] = min(cfg["segments"], clock["marks"] + amount)
    data["ledger"].append({"clock": key, "at": state["time"], "marks": clock["marks"]})
    if clock["marks"] == cfg["segments"]:
        clock["resolved"] = True
        for f in cfg["grant"]:
            if f not in state["flags"]:
                state["flags"].append(f)
        visibility = cfg.get("visibility", {})
        if (cfg.get("observation") and eligible(state, visibility)
                and not (in_transit and visibility.get("locations"))):
            state["observations"].append(cfg["observation"])
            return True
    return False

def timing_adjustment(state, rules, request):
    """GM-only adjustment of uncommitted, hidden, purely timed pressure.

    Preserve elapsed progress, mark thresholds, flags and all authored effects.
    A bounded offset to the next timed mark is consumed by ordinary time.
    """
    if not rules.get("gm_proposals") or state.get("ending"):
        raise ValueError("dramatic timing unavailable")
    if not isinstance(request, dict) or set(request) != {"clock", "seconds", "basis"}:
        raise ValueError("invalid timing adjustment fields")
    key, delta, basis = request["clock"], request["seconds"], request["basis"]
    if not isinstance(key, str) or type(delta) is not int or not delta:
        raise ValueError("invalid timing adjustment")
    if not isinstance(basis, str) or not basis.strip() or len(basis) > 240 or any(ord(c) < 32 for c in basis):
        raise ValueError("invalid timing basis")
    cfg = rules.get("event_clocks", {}).get(key)
    if not cfg or not cfg.get("interval_seconds") or cfg.get("visible") or cfg.get("triggers") or cfg.get("personal_actor"):
        raise ValueError("clock is not eligible for dramatic timing")
    data = state["narrative_events"]
    clock = data["clocks"][key]
    if clock["resolved"] or not clock_eligible(state, cfg):
        raise ValueError("clock is not active")
    if any(e.get("timing_lock") == key for e in data["ledger"]):
        raise ValueError("clock timing already established")
    if any(e.get("adjustment") == key for e in data["ledger"]):
        raise ValueError("clock already adjusted")
    interval = cfg["interval_seconds"]
    if abs(delta) > interval // 2:
        raise ValueError("adjustment exceeds half an interval")
    remaining = interval - clock["seconds"]
    if remaining + delta <= 0:
        raise ValueError("adjustment must preserve future resolution")
    clock["timing_offset"] = delta
    data["ledger"].append({"adjustment": key, "at": state["time"], "seconds": delta, "basis": basis})


def lock_timing(state, rules, request):
    """Record an established timing constraint before communicating it.

    The lock preserves the current schedule; it is not a new wall-clock
    promise or a guarantee that the clock remains eligible.
    """
    if not rules.get("gm_proposals") or state.get("ending"):
        raise ValueError("timing lock unavailable")
    if not isinstance(request, dict) or set(request) != {"clock", "basis"}:
        raise ValueError("invalid timing lock fields")
    key, basis = request["clock"], request["basis"]
    if not isinstance(key, str) or not isinstance(basis, str) or not basis.strip() or len(basis) > 240 or any(ord(c) < 32 for c in basis):
        raise ValueError("invalid timing lock")
    cfg = rules.get("event_clocks", {}).get(key)
    if not cfg or not cfg.get("interval_seconds"):
        raise ValueError("unknown timed clock")
    data = state["narrative_events"]
    if data["clocks"][key]["resolved"] or any(e.get("timing_lock") == key for e in data["ledger"]):
        raise ValueError("clock resolved or already locked")
    data["ledger"].append({"timing_lock": key, "at": state["time"], "basis": basis})


def seconds_to_mark(clock, cfg):
    return cfg["interval_seconds"] - clock["seconds"] + clock.get("timing_offset", 0)


def advance_time(state, rules, seconds, *, in_transit=False):
    """Advance all same-boundary clocks; report reviewed visible resolutions."""
    if "narrative_events" not in state:
        return
    # Snapshot eligibility before applying any same-boundary consequence.
    due = [(key, cfg) for key, cfg in rules.get("event_clocks", {}).items()
           if not state["narrative_events"]["clocks"][key]["resolved"]
           and cfg.get("interval_seconds") and clock_eligible(state, cfg)]
    response = False
    for key, cfg in due:
        clock = state["narrative_events"]["clocks"][key]
        remaining = seconds_to_mark(clock, cfg)
        if seconds < remaining:
            clock["seconds"] += seconds
            continue
        excess = seconds - remaining
        clock.pop("timing_offset", None)
        marks, clock["seconds"] = divmod(excess, cfg["interval_seconds"])
        # The departure node is an anchor for movement, not a witness location.
        # Apply the source-bound observation policy only; clock progress and
        # world consequences are unchanged, including legacy replay.
        observed = mark(state, key, cfg, marks + 1, in_transit=(
            in_transit and rules.get("timed_clock_observation_policy") == "anchored_v1"))
        if observed and key in rules.get("clock_response_windows", ()):
            response = True
    return response

def next_boundary(state, rules):
    """Seconds to next eligible timed mark, or None."""
    values = []
    for key, cfg in rules.get("event_clocks", {}).items():
        clock = state["narrative_events"]["clocks"][key]
        if not clock["resolved"] and cfg.get("interval_seconds") and clock_eligible(state, cfg):
            values.append(seconds_to_mark(clock, cfg))
    return min(values) if values else None

def encounter_check(state, rules, kind):
    e = state["narrative_events"]["encounter"]
    rng = Random(f"{state['seed']}:encounter:{len(e['checks'])}")
    rolls = [rng.randint(1, 6) for _ in range(e["dice"])]
    severity = max(0, rolls.count(1) - rolls.count(6))
    candidates = [x for x in rules["encounter_table"] if x["id"] not in e["seen"] and eligible(state, x)]
    selected = None
    if severity and candidates:
        selected = rng.choices(candidates, weights=[x["weight"] for x in candidates], k=1)[0]
        e["seen"].append(selected["id"])
        for flag in selected.get("grant", []):
            if flag not in state["flags"]:
                state["flags"].append(flag)
        state["observations"].append(selected["observation"])
    e["checks"].append({"at": state["time"], "kind": kind, "rolls": rolls,
                        "severity": severity, "event": selected["id"] if selected else None})
    # Native Overflow leaves half; Trigger consumes the rolled pool.
    e["dice"] = e["dice"] // 2 if kind == "overflow" else 0

def complete_action(state, rules, action, success, local_seconds):
    if "narrative_events" not in state:
        return
    # Like timed clocks, evaluate eligibility against one pre-mark snapshot.
    due = [(key, cfg) for key, cfg in rules.get("event_clocks", {}).items()
           if clock_eligible(state, cfg)]
    for key, cfg in due:
        amount = sum(t["marks"] for t in cfg.get("triggers", [])
                     if t["action"] == action["id"] and t.get("outcome", "any") in
                     ("any", "success" if success else "failure"))
        mark(state, key, cfg, amount)
    if "activity" not in rules:
        advance_exposure(state, rules, local_seconds, action.get("activity", "active"))
    if exposed(state, rules) and action.get("encounter_trigger"):
        encounter_check(state, rules, "trigger")


def exposed(state, rules):
    return bool(rules.get("encounter_table") and
                state["location"] in rules.get("encounter_exposure_locations", []))


def exposure_boundary(state, rules, mode):
    """Next elapsed-time exposure increment, independent of action completion."""
    if not exposed(state, rules) or mode in ("rest", "sleep", "travel", "incapacitated"):
        return None
    return 1800 - state["narrative_events"]["encounter"]["seconds"]


def advance_exposure(state, rules, seconds, mode):
    if exposure_boundary(state, rules, mode) is None:
        return
    e = state["narrative_events"]["encounter"]
    count, e["seconds"] = divmod(e["seconds"] + seconds, 1800)
    for _ in range(count):
        e["dice"] += 1
        if e["dice"] >= 6:
            encounter_check(state, rules, "overflow")

def projection(state, rules):
    data = state["narrative_events"]
    return {"clocks": [{"id": key, "name": cfg["name"], "segments": cfg["segments"],
                        "marks": data["clocks"][key]["marks"], "resolved": data["clocks"][key]["resolved"]}
                       for key, cfg in rules.get("event_clocks", {}).items()
                       if cfg.get("visible") and eligible(state, cfg.get("visibility", {}))],
            "encounter_dice": data["encounter"]["dice"]}

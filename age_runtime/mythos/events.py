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


def effective_interval(cfg, clock):
    """A prospective adjustment changes the remaining deadline, not elapsed work."""
    return cfg.get("interval_seconds", 0) + clock.get("timing_fiat", {}).get("delta_seconds", 0)


def timing_limits(state, cfg, clock):
    """Only opted-in, private, active, unresolved one-mark clocks are flexible."""
    if (not cfg.get("dramatic_timing") or clock["resolved"] or clock.get("timing_fiat")
            or not clock_eligible(state, cfg)):
        return None
    remaining = effective_interval(cfg, clock) - clock["seconds"]
    # Keep at least one minute before any future consequence. Never fire now.
    lower = max(-cfg["dramatic_timing"]["advance_seconds"], 60 - remaining)
    upper = cfg["dramatic_timing"]["delay_seconds"]
    if lower > upper:
        return None
    return {"min_delta_seconds": lower, "max_delta_seconds": upper}


def adjust_timing(state, rules, request, text):
    """GM Fiat within a reviewed window, recorded by ordinary establishment replay."""
    if not isinstance(request, dict) or set(request) != {"clock", "delta_seconds", "basis"}:
        raise ValueError("invalid dramatic timing request")
    key, delta = request["clock"], request["delta_seconds"]
    if not isinstance(key, str) or type(delta) is not int or not delta:
        raise ValueError("invalid dramatic timing adjustment")
    cfg = rules.get("event_clocks", {}).get(key)
    clock = state.get("narrative_events", {}).get("clocks", {}).get(key)
    limits = timing_limits(state, cfg, clock) if cfg and clock else None
    if limits is None or not limits["min_delta_seconds"] <= delta <= limits["max_delta_seconds"]:
        raise ValueError("dramatic timing unavailable or outside reviewed window")
    basis = text(request["basis"], 240)
    clock["timing_fiat"] = {"delta_seconds": delta, "basis": basis,
                            "at": state["time"], "turn": state["turn"]}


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
        if "dramatic_timing" in cfg:
            policy = cfg["dramatic_timing"]
            if (not isinstance(policy, dict) or set(policy) != {"advance_seconds", "delay_seconds"}
                    or any(type(v) is not int or not 0 <= v <= 3600 for v in policy.values())
                    or not any(policy.values()) or cfg["segments"] != 1 or cfg.get("visible")
                    or cfg.get("triggers") or not cfg.get("interval_seconds")
                    or not cfg.get("requires_flags") or cfg.get("locations")):
                raise ValueError("invalid private dramatic timing policy")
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

def mark(state, key, cfg, amount):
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
        if cfg.get("observation") and eligible(state, cfg.get("visibility", {})):
            state["observations"].append(cfg["observation"])

def advance_time(state, rules, seconds):
    """Only time elapsed while eligible counts; no retroactive marks."""
    if "narrative_events" not in state:
        return
    # Snapshot eligibility before applying any same-boundary consequence.
    due = [(key, cfg) for key, cfg in rules.get("event_clocks", {}).items()
           if not state["narrative_events"]["clocks"][key]["resolved"]
           and cfg.get("interval_seconds") and clock_eligible(state, cfg)]
    for key, cfg in due:
        clock = state["narrative_events"]["clocks"][key]
        marks, clock["seconds"] = divmod(clock["seconds"] + seconds, effective_interval(cfg, clock))
        mark(state, key, cfg, marks)

def next_boundary(state, rules):
    """Seconds to next eligible timed mark, or None."""
    values = []
    for key, cfg in rules.get("event_clocks", {}).items():
        clock = state["narrative_events"]["clocks"][key]
        if not clock["resolved"] and cfg.get("interval_seconds") and clock_eligible(state, cfg):
            values.append(effective_interval(cfg, clock) - clock["seconds"])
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

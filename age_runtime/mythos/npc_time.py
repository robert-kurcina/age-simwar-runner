"""Major NPC activity on the existing fictional clock; no independent scheduler."""
from datetime import datetime, timedelta
import copy
import hashlib
import json
from age_runtime.core import dxd_character, dxd_conditions, dxd_morale

def initialize(state, rules):
    cfg = rules.get("npc_temporal")
    if rules.get("npc_abstract_recovery"):
        if cfg or not rules.get("interpersonal_duress") or rules.get("activity"):
            raise ValueError("abstract recovery requires non-detailed Concern model")
        state["npc_activity_history"] = []
        for npc in state["npcs"].values():
            npc["activity_plan"] = None
        return
    if not cfg:
        return
    if "selective" in cfg and type(cfg["selective"]) is not bool:
        raise ValueError("invalid selective NPC temporal policy")
    if "reconcile" in cfg and (cfg["reconcile"] is not True or not cfg.get("selective") or not rules.get("npc_lifecycle")):
        raise ValueError("NPC reconciliation requires selective lifecycle")
    if not rules.get("activity") or set(cfg["initial_awake_seconds"]) != set(state["npcs"]):
        raise ValueError("NPC temporal coverage mismatch")
    for nid, npc in state["npcs"].items():
        property_rules = rules["dxd"]["body_profiles"][nid].get("property_rules", "legacy")
        npc["activity"] = dxd_conditions.activity_initial(npc["dxd_attributes"], cfg["initial_awake_seconds"][nid],
            property_rules=property_rules,
            infatigible=(dxd_character.current_trait_level(
                {"skills": npc.get("skills", {}), "traits": npc.get("dxd_traits", {})}, "v-Infatigible")
                if property_rules == dxd_character.CURRENT_HUMAN_RULES else 0))
        if cfg.get("selective"):
            npc["activity_accounted_until"] = state["time"]
            npc["wakefulness_lower_bound"] = False
            npc["activity_epoch"] = None
        npc["morale"] = dxd_morale.initial()
        npc["activity_plan"] = None
        if rules.get("npc_lifecycle"):
            npc["daily_schedule"] = []
            npc["last_awaken_attempt"] = None
            npc["morning_until"] = None
    state["npc_activity_history"] = []
    if cfg.get("reconcile"):
        for nid in state["npcs"]:
            seal_accounting(state, nid)

def record(state, rules, request, npc_available, text):
    if rules.get("npc_abstract_recovery"):
        return record_abstract_rest(state, rules, request, npc_available, text)
    if not rules.get("npc_temporal") or not isinstance(request, dict) or set(request) != {"npc", "mode", "safe", "minutes", "basis"}:
        raise ValueError("invalid NPC activity")
    nid, mode, safe, minutes = (request[k] for k in ("npc", "mode", "safe", "minutes"))
    if (not isinstance(nid, str) or nid not in state["npcs"]
            or state["npcs"][nid]["location"] != state["location"]
            or not npc_available(state, rules, {"npc": nid, "location": state["location"]})):
        raise ValueError("NPC activity requires available local participant")
    if mode == "active":
        from age_runtime.mythos import npc_morale
        npc_morale.require_new_work(state, rules, nid)
    if mode not in (("active", "quiet", "rest", "low_energy", "restorative") if rules.get("npc_lifecycle") else ("active", "quiet", "rest", "low_energy")) or type(safe) is not bool or (safe and mode == "active"):
        raise ValueError("unsupported NPC activity mode or safety")
    if type(minutes) is not int or not 1 <= minutes <= (480 if rules.get("npc_lifecycle") else 60):
        raise ValueError("NPC activity interval outside supported bounds")
    until = datetime.fromisoformat(state["time"]) + timedelta(minutes=minutes)
    if until > datetime.fromisoformat(rules["end"]):
        raise ValueError("NPC activity exceeds horizon")
    npc = state["npcs"][nid]
    if npc["activity_plan"] is not None or committed_event(state, nid):
        raise ValueError("NPC activity already planned; interrupt through interaction")
    if len(state["npc_activity_history"]) >= 256:
        raise ValueError("NPC activity record limit")
    event = {"npc": nid, "mode": mode, "safe": safe, "at": state["time"],
             "until": until.isoformat(), "location": state["location"],
             "basis": text(request["basis"], 240), "turn": state["turn"]}
    npc["activity_plan"] = copy.deepcopy(event)
    state["npc_activity_history"].append(event)

def lifecycle(state, rules, request, npc_available, text):
    if not rules.get("npc_lifecycle") or not isinstance(request, dict):
        raise ValueError("NPC lifecycle unavailable")
    op = request.get("operation")
    if op == "reconcile":
        return reconcile(state, rules, request, npc_available, text)
    fields = {"operation", "npc", "basis"}
    if op == "schedule":
        fields |= {"windows"}
    elif op == "duress":
        fields |= {"minutes", "interval_minutes"}
    elif op not in ("sleep", "awaken", "end_activity"):
        raise ValueError("unsupported NPC lifecycle operation")
    if set(request) != fields:
        raise ValueError("invalid NPC lifecycle fields")
    nid = request["npc"]
    if not isinstance(nid, str) or nid not in state["npcs"]:
        raise ValueError("unknown NPC")
    npc = state["npcs"][nid]
    from age_runtime.core import dxd_injury
    if dxd_injury.incapacitated(npc.get("injury")):
        raise ValueError("physical incapacity prevents NPC lifecycle activity")
    location, clock = npc["location"], npc["activity"]
    if location is None:
        raise ValueError("NPC lifecycle requires established anchor")
    now = datetime.fromisoformat(state["time"])
    basis = text(request["basis"], 240)
    history = state["npc_activity_history"]
    if len(history) >= 256:
        raise ValueError("NPC activity record limit")
    entry = {"npc": nid, "operation": op, "at": state["time"], "location": location,
             "basis": basis, "turn": state["turn"]}
    if op == "awaken":
        # An actual local attempt, not a remote command to become awake.
        if location != state["location"] or clock["status"] != "asleep" or clock["sleep_seconds"] < 3600:
            raise ValueError("awakening requires local sleeping NPC and minimum sleep")
        previous = npc["last_awaken_attempt"]
        if previous and (now - datetime.fromisoformat(previous)).total_seconds() < 60:
            raise ValueError("awakening checks require one minute between attempts")
        before = dxd_conditions.degrees(npc["concerns"])["stress"]
        npc["last_awaken_attempt"] = state["time"]
        seed = f"{state['seed']}:npc:{nid}"
        if npc.get("activity_epoch") is not None:
            seed += f":interval:{npc['activity_epoch']}"
        woke = dxd_conditions.wake(npc["concerns"], clock, npc["dxd_attributes"],
                                   seed=seed, forced=True)
        entry["woke"] = woke
        if woke:
            if "activity_accounted_until" in npc:
                npc["wakefulness_lower_bound"] = False
            mark_morning(npc, now)
            dxd_morale.calm(npc["morale"], stress_degrees_removed=before-dxd_conditions.degrees(npc["concerns"])["stress"])
    else:
        if not npc_available(state, rules, {"npc": nid, "location": location}):
            raise ValueError("NPC lifecycle requires available anchored NPC")
        if op == "sleep":
            interrupt(state, nid, reason="voluntary_sleep")
            if "activity_accounted_until" in npc:
                begin_accounted_interval(npc, now)
            dxd_conditions.begin_sleep(npc["concerns"], clock, npc["dxd_attributes"])
            npc["morning_until"] = None
            npc["last_awaken_attempt"] = None
            entry["required_sleep_seconds"] = clock["required_sleep_seconds"]
        elif op == "end_activity":
            if npc["activity_plan"] is None:
                raise ValueError("no explicit activity to end")
            interrupt(state, nid, reason="activity_ended")
        elif op == "schedule":
            windows = request["windows"]
            if not isinstance(windows, list) or len(windows) > 4:
                raise ValueError("schedule requires zero to four daily windows")
            validated = []
            for w in windows:
                if not isinstance(w, dict) or set(w) != {"start_minute", "end_minute", "mode", "label"}:
                    raise ValueError("invalid schedule window")
                start, end = w["start_minute"], w["end_minute"]
                if type(start) is not int or type(end) is not int or not 0 <= start < end <= 1440 or end-start > 720:
                    raise ValueError("invalid same-day occupational window")
                if w["mode"] not in ("active", "low_energy"):
                    raise ValueError("occupational mode must be active or low_energy")
                if any(start < v["end_minute"] and end > v["start_minute"] for v in validated):
                    raise ValueError("overlapping occupational windows")
                validated.append({"start_minute": start, "end_minute": end, "mode": w["mode"],
                                  "label": text(w["label"], 120), "location": location})
            npc["daily_schedule"] = sorted(validated, key=lambda v: v["start_minute"])
            entry["windows"] = copy.deepcopy(npc["daily_schedule"])
        else:
            minutes, interval = request["minutes"], request["interval_minutes"]
            if type(minutes) is not int or not 1 <= minutes <= 480 or type(interval) is not int or interval not in (1, 10, 60):
                raise ValueError("invalid sustained environmental Stress interval")
            if npc["activity_plan"] or committed_event(state, nid):
                raise ValueError("NPC already has an explicit activity")
            until = now + timedelta(minutes=minutes)
            if until > datetime.fromisoformat(rules["end"]):
                raise ValueError("activity exceeds scenario horizon")
            entry.update(mode="active", safe=False, until=until.isoformat(),
                         stress_interval_seconds=interval*60)
            npc["activity_plan"] = copy.deepcopy(entry)
            npc["activity_plan"]["exposure_seconds"] = 0
    history.append(entry)
    if rules["npc_temporal"].get("reconcile") and npc.get("activity_accounted_until") == state["time"]:
        seal_accounting(state, nid)

def mark_morning(npc, at):
    if "morning_until" in npc:
        from age_runtime.core import dxd
        minutes = max(1, 10 + dxd.attribute_dm(npc["dxd_attributes"]["FOR"]))
        npc["morning_until"] = (at + timedelta(minutes=minutes)).isoformat()

def occupational_window(npc, at):
    minute = at.hour*60 + at.minute
    return next((w for w in npc.get("daily_schedule", []) if w["location"] == npc["location"]
                 and w["start_minute"] <= minute < w["end_minute"]), None)

def committed_event(state, nid):
    """Any scheduled event occupies the actor, not only native examination work."""
    return next((e for e in state.get("timed_detail_events", [])
                 if e["npc"] == nid and e["status"] == "scheduled"), None)


def pending_work(state, nid):
    return next((e for e in state.get("timed_detail_events", [])
                 if e["npc"] == nid and e.get("authority") in ("npc_native_test", "npc_crisis_response", "medical_treatment")
                 and e["status"] == "scheduled" and "work_seconds" in e), None)

def interrupt_work(state, nid, at, reason):
    task = pending_work(state, nid)
    if task:
        task.update(status="interrupted", interrupted_at=at, interruption=reason)
        if "task_history" in task:
            task["task_history"].append({"operation": "interrupt", "at": at, "reason": reason, "work_seconds": task["work_seconds"]})

def interrupt(state, nid, reason="interaction"):
    interrupt_work(state, nid, state["time"], reason)
    if nid in state["npcs"] and "activity_plan" in state["npcs"][nid]:
        npc = state["npcs"][nid]
        npc["activity_plan"] = None
        clock = npc.get("activity")
        if clock and clock["status"] == "awake":
            clock["remainder"].clear()
            clock["activity"] = "active"

def record_abstract_rest(state, rules, request, npc_available, text):
    """Prospective, grounded rest; never recover merely because days passed."""
    from age_runtime.mythos.epistemic import conversation_available
    if not isinstance(request, dict) or set(request) != {"npc", "mode", "safe", "minutes", "basis"}:
        raise ValueError("invalid abstract NPC rest")
    nid, mode, safe, minutes = (request[k] for k in ("npc", "mode", "safe", "minutes"))
    if not isinstance(nid, str) or not conversation_available(state, rules, nid, npc_available):
        raise ValueError("abstract rest requires current authored encounter")
    if mode not in ("quiet", "rest") or type(safe) is not bool:
        raise ValueError("abstract recovery requires grounded quiet or rest")
    if type(minutes) is not int or not 1 <= minutes <= 480:
        raise ValueError("invalid abstract rest interval")
    until = datetime.fromisoformat(state["time"]) + timedelta(minutes=minutes)
    if until > datetime.fromisoformat(rules["end"]):
        raise ValueError("NPC rest exceeds horizon")
    npc = state["npcs"][nid]
    if npc["activity_plan"] is not None:
        raise ValueError("NPC activity already planned")
    if len(state["npc_activity_history"]) >= 256:
        raise ValueError("NPC activity record limit")
    event = {"npc": nid, "mode": mode, "safe": safe, "at": state["time"],
             "until": until.isoformat(), "location": npc["location"],
             "basis": text(request["basis"], 240), "turn": state["turn"]}
    npc["activity_plan"] = copy.deepcopy(event)
    state["npc_activity_history"].append(event)


def advance_abstract(state, rules, start, end, engaged=None):
    """Apply only elapsed overlap of explicit rest plans on coarse actions."""
    if not rules.get("npc_abstract_recovery"):
        return
    for nid, npc in sorted(state["npcs"].items()):
        plan = npc["activity_plan"]
        if plan is None:
            continue
        if (nid == engaged or npc["location"] != plan["location"]
                or start >= datetime.fromisoformat(plan["until"])):
            npc["activity_plan"] = None
            continue
        stop = min(end, datetime.fromisoformat(plan["until"]))
        begin = max(start, datetime.fromisoformat(plan["at"]),
                    datetime.fromisoformat(plan.get("accounted_until", plan["at"])))
        if stop > begin:
            before = plan.get("rested_seconds", 0)
            after = before + int((stop - begin).total_seconds())
            dxd_conditions.recover_rest_overlap(npc["concerns"], before, after, safe=plan["safe"])
            plan["rested_seconds"] = after
            plan["accounted_until"] = stop.isoformat()
        if end >= datetime.fromisoformat(plan["until"]):
            npc["activity_plan"] = None


def selective_participants(state, engaged=None):
    """Derive the active subset from existing commitments, not an actor scheduler."""
    active = {nid for nid, npc in state["npcs"].items()
              if npc.get("activity_plan") or npc.get("activity", {}).get("status") == "asleep"
              or npc.get("activity", {}).get("pending_sleep_seconds") is not None}
    active.update(e["npc"] for e in state.get("npc_travel", []) if e["status"] == "traveling")
    active.update(e["npc"] for e in state.get("timed_detail_events", [])
                  if e["status"] == "scheduled" and e.get("authority") in
                  ("npc_native_test", "npc_crisis_response", "medical_treatment") and "work_seconds" in e)
    if engaged is not None:
        active.add(engaged)
    return active


def begin_accounted_interval(npc, cursor):
    """A gap is unknown, not continuous activity or awarded sleep.

    Track a conservative lower bound on continuous wakefulness if the gap
    could contain a mechanically meaningful sleep episode (minimum one hour).
    This does not recover any Concern, clear an actual pending sleep, or
    assert that sleep occurred. Subsequent observed sleep restores exactness.
    """
    clock = npc["activity"]
    gap = (cursor - datetime.fromisoformat(npc["activity_accounted_until"])).total_seconds()
    if gap <= 0:
        return
    if clock["status"] != "awake" or clock["pending_sleep_seconds"] is not None:
        raise ValueError("unaccounted interval overlaps committed sleep")
    npc["wakefulness_lower_bound"] = True
    clock["remainder"].clear()
    # Never reuse a random sleep check identity after starting a new bound.
    if gap >= 3600:
        clock["awake_seconds"] = 0
        clock["overdue_seconds"] = 0
        npc["activity_epoch"] = cursor.isoformat()
    npc["activity_accounted_until"] = cursor.isoformat()


def accounting_guard(state, nid):
    """Digest native material state and actor-linked adjudication receipts.

    This is a conservative invalidation token, not a second state store.
    The GM must still establish the actual elapsed circumstances. Descriptive
    facts and testimony do not themselves constitute physiological accounting.
    """
    npc = state["npcs"][nid]
    material = {k: npc.get(k) for k in ("location", "concerns", "morale", "injury",
                                        "dxd_attributes", "dxd_traits", "skills", "favor")}
    clock = npc["activity"]
    material["clock"] = {k: clock[k] for k in ("awake_seconds", "status", "checks",
                                                "sleep_episode", "pending_sleep_seconds")}
    for key in ("npc_social_tests", "timed_detail_events", "npc_travel"):
        material[key] = [e for e in state.get(key, [])
                         if nid in (e.get("npc"), e.get("target"))]
    return hashlib.sha256(json.dumps(material, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def seal_accounting(state, nid):
    state["npcs"][nid]["activity_reconciliation_guard"] = accounting_guard(state, nid)


def reconcile(state, rules, request, npc_available, text):
    """Materialize one confirmed ordinary tail interval, adjudicated now.

    Not a historical action runner. No past Tests, recovery across committed
    activity, relocation or injury healing. Full native sleep recovery is a
    current seeded resolution of an established unmodeled sleep episode.
    """
    if (not rules.get("npc_temporal", {}).get("reconcile")
            or set(request) != {"operation", "npc", "mode", "minutes", "safe", "basis"}):
        raise ValueError("selective reconciliation unavailable or invalid fields")
    nid, mode, minutes, safe = (request[k] for k in ("npc", "mode", "minutes", "safe"))
    if (not isinstance(nid, str) or nid not in state["npcs"]
            or mode not in ("active", "rest", "sleep") or type(minutes) is not int
            or not 1 <= minutes <= 1440 or type(safe) is not bool
            or (mode == "active" and safe) or (mode == "sleep" and not safe)):
        raise ValueError("invalid grounded reconciliation interval")
    npc = state["npcs"][nid]
    clock = npc["activity"]
    now = datetime.fromisoformat(state["time"])
    start = now - timedelta(minutes=minutes)
    anchor = datetime.fromisoformat(npc["activity_accounted_until"])
    basis = text(request["basis"], 240)
    history = state["npc_activity_history"]
    if (start < anchor or now <= anchor or len(history) >= 256 or npc["location"] is None
            or clock["status"] != "awake" or clock["pending_sleep_seconds"] is not None
            or npc["activity_plan"] or committed_event(state, nid)
            or nid in selective_participants(state)
            or not npc_available(state, rules, {"npc": nid, "location": npc["location"]})):
        raise ValueError("reconciliation requires unaccounted time and available uncommitted NPC")
    if npc.get("activity_reconciliation_guard") != accounting_guard(state, nid):
        raise ValueError("material state changed since accounting; use prospective authority or earlier branch")
    # All validation and native resolution occur on copies before publication.
    working = copy.deepcopy(npc)
    c, concerns, attrs = working["activity"], working["concerns"], working["dxd_attributes"]
    before = {k: concerns[k] for k in ("fatigue", "stress", "weariness")}
    stress_degree = dxd_conditions.degrees(concerns)["stress"]
    begin_accounted_interval(working, start)
    seed = f"{state['seed']}:npc:{nid}"
    if working["activity_epoch"] is not None:
        seed += f":interval:{working['activity_epoch']}"
    if mode == "sleep":
        # Natural full sleep only. No hypothetical early awakening Test.
        if minutes * 60 != dxd_conditions.required_sleep(concerns, attrs):
            raise ValueError("confirmed full sleep must match native required duration")
        dxd_conditions.begin_sleep(concerns, c, attrs)
        dxd_conditions.advance_activity(concerns, c, minutes * 60, "sleep", seed=seed, attributes=attrs)
        dxd_conditions.wake(concerns, c, attrs, seed=seed)
        working["wakefulness_lower_bound"] = False
        mark_morning(working, now)
        working["last_awaken_attempt"] = None
    else:
        checks = len(c["checks"])
        actual = dxd_conditions.advance_activity(concerns, c, minutes * 60, mode, safe=safe,
                                                  seed=seed, attributes=attrs)
        if actual != minutes * 60 or len(c["checks"]) != checks or c["pending_sleep_seconds"] is not None:
            raise ValueError("interval requires historical sleep adjudication; branch before it or use prospective authority")
    dxd_morale.calm(working["morale"], safe=mode == "rest" and safe,
                    stress_degrees_removed=stress_degree - dxd_conditions.degrees(concerns)["stress"])
    working["activity_accounted_until"] = state["time"]
    state["npcs"][nid] = working
    seal_accounting(state, nid)
    history.append({"npc": nid, "operation": "reconcile", "mode": mode, "safe": safe,
                    "from": start.isoformat(), "at": state["time"], "location": npc["location"],
                    "basis": basis, "turn": state["turn"], "previous_accounted_until": anchor.isoformat(),
                    "concern_before": before,
                    "concern_after": {k: concerns[k] for k in before},
                    "authority": "current_resolution_of_established_interval"})


def next_boundary(state, cursor, finish):
    from age_runtime.core import dxd_injury
    for npc in state["npcs"].values():
        if dxd_injury.incapacitated(npc.get("injury")):
            continue
        plan = npc.get("activity_plan")
        if plan:
            end = datetime.fromisoformat(plan["until"])
            if cursor < end < finish:
                finish = end
        selective = "activity_accounted_until" in npc
        if "daily_schedule" not in npc and not selective:
            continue
        clock = npc["activity"]
        if clock["status"] == "asleep":
            wake = cursor + timedelta(seconds=clock["required_sleep_seconds"]-clock["sleep_seconds"])
            if cursor < wake < finish:
                finish = wake
        elif clock["pending_sleep_seconds"]:
            onset = cursor + timedelta(seconds=clock["pending_sleep_seconds"])
            if cursor < onset < finish:
                finish = onset
        if selective:
            continue  # Ordinary agenda windows are not simulation boundaries.
        midnight = cursor.replace(hour=0, minute=0, second=0, microsecond=0)
        for day in (midnight, midnight + timedelta(days=1)):
            for w in npc["daily_schedule"]:
                for minute in (w["start_minute"], w["end_minute"]):
                    boundary = day + timedelta(minutes=minute)
                    if cursor < boundary < finish:
                        finish = boundary
    return finish

def advance(state, rules, seconds, engaged=None):
    if not rules.get("npc_temporal") or not seconds:
        return
    # Legacy mode assumes continuous wakefulness. Selective mode advances
    # only established activity and never grants recovery from silence.
    end = datetime.fromisoformat(state["time"])
    from age_runtime.core import dxd_injury
    selective = rules["npc_temporal"].get("selective", False)
    actors = selective_participants(state, engaged) if selective else state["npcs"]
    for nid in sorted(actors):
        npc = state["npcs"][nid]
        if dxd_injury.incapacitated(npc.get("injury")):
            continue
        clock, concerns, attrs = npc["activity"], npc["concerns"], npc["dxd_attributes"]
        seed = f"{state['seed']}:npc:{nid}"
        prior_accounted = npc.get("activity_accounted_until")
        remaining = seconds
        while remaining:
            cursor = end - timedelta(seconds=remaining)
            if selective:
                plan = npc["activity_plan"]
                if plan and (npc["location"] != plan["location"] or cursor >= datetime.fromisoformat(plan["until"])):
                    npc["activity_plan"] = None
                if (clock["status"] == "awake" and clock["pending_sleep_seconds"] is None
                        and not npc["activity_plan"] and nid != engaged and not pending_work(state, nid)
                        and not any(e["npc"] == nid and e["status"] == "traveling" for e in state.get("npc_travel", []))):
                    break  # The remainder of ordinary life is unmodeled.
                begin_accounted_interval(npc, cursor)
                seed = f"{state['seed']}:npc:{nid}"
                if npc["activity_epoch"] is not None:
                    seed += f":interval:{npc['activity_epoch']}"
            before = dxd_conditions.degrees(concerns)["stress"]
            if clock["status"] == "asleep":
                interrupt_work(state, nid, (end - timedelta(seconds=remaining)).isoformat(), "sleep")
                span = min(remaining, clock["required_sleep_seconds"] - clock["sleep_seconds"])
                dxd_conditions.advance_activity(concerns, clock, span, "sleep", seed=seed, attributes=attrs)
                remaining -= span
                if selective:
                    npc["activity_accounted_until"] = (end - timedelta(seconds=remaining)).isoformat()
                if clock["sleep_seconds"] >= clock["required_sleep_seconds"]:
                    dxd_conditions.wake(concerns, clock, attrs, seed=seed)
                    mark_morning(npc, end - timedelta(seconds=remaining))
                    if selective:
                        npc["wakefulness_lower_bound"] = False
                dxd_morale.calm(npc["morale"], stress_degrees_removed=before-dxd_conditions.degrees(concerns)["stress"])
                continue
            plan = npc["activity_plan"]
            cursor = end - timedelta(seconds=remaining)
            if plan and (npc["location"] != plan["location"] or cursor >= datetime.fromisoformat(plan["until"])):
                npc["activity_plan"] = plan = None
            span = min(remaining, int((datetime.fromisoformat(plan["until"])-cursor).total_seconds())) if plan else remaining
            traveling = next((e for e in state.get("npc_travel", []) if e["npc"] == nid and e["status"] == "traveling"), None)
            task = pending_work(state, nid)
            window = None if selective else occupational_window(npc, cursor)
            mode, safe = (plan["mode"], plan["safe"]) if plan else (
                "travel" if traveling else "active" if task or nid == engaged else window["mode"] if window else "active", False)
            exposure = plan.get("stress_interval_seconds") if plan else None
            if exposure:
                span = min(span, exposure - plan["exposure_seconds"] % exposure)
            if traveling and rules.get("npc_lifecycle"):
                span = min(span, 600 - traveling.get("walk_seconds", 0) % 600)
            if task and (mode != "active" or npc["location"] != task["location"]):
                interrupt_work(state, nid, cursor.isoformat(), "activity_changed")
                task = None
            actual = dxd_conditions.advance_activity(concerns, clock, span, mode, safe=safe, seed=seed, attributes=attrs)
            if task:
                task["work_seconds"] += actual
            if exposure:
                prior = plan["exposure_seconds"]
                plan["exposure_seconds"] += actual
                dxd_conditions.add(concerns, stress=plan["exposure_seconds"]//exposure-prior//exposure)
                dxd_conditions.refresh_sleep_limit(concerns, clock, attrs)
            if traveling and rules.get("npc_lifecycle"):
                prior = traveling.get("walk_seconds", 0)
                traveling["walk_seconds"] = prior + actual
                dxd_conditions.add(concerns, fatigue=traveling["walk_seconds"]//600-prior//600)
                dxd_conditions.refresh_sleep_limit(concerns, clock, attrs)
            remaining -= actual
            if selective:
                npc["activity_accounted_until"] = (end - timedelta(seconds=remaining)).isoformat()
            dxd_morale.calm(npc["morale"], safe=safe, stress_degrees_removed=before-dxd_conditions.degrees(concerns)["stress"])
            if clock["pending_sleep_seconds"] == 0:
                npc["activity_plan"] = None
                dxd_conditions.begin_sleep(concerns, clock, attrs)
                if "morning_until" in npc:
                    npc["morning_until"] = None
                    npc["last_awaken_attempt"] = None
                interrupt_work(state, nid, (end - timedelta(seconds=remaining)).isoformat(), "involuntary_sleep")
                if traveling:
                    traveling["status"] = "interrupted"
                    traveling["resolved_at"] = (end - timedelta(seconds=remaining)).isoformat()
            elif actual != span:
                raise ValueError("unexpected NPC activity interruption")
        if npc["activity_plan"] and end >= datetime.fromisoformat(npc["activity_plan"]["until"]):
            npc["activity_plan"] = None
        if rules["npc_temporal"].get("reconcile") and npc["activity_accounted_until"] != prior_accounted:
            seal_accounting(state, nid)

def accounting_context(state, nid):
    npc = state["npcs"][nid]
    if "activity_accounted_until" not in npc:
        return {}
    return {"accounted_until": npc["activity_accounted_until"],
            "wakefulness": ("unaccounted_interval" if npc["activity_accounted_until"] != state["time"] else
                            "lower_bound" if npc["wakefulness_lower_bound"] else "accounted")}


def projection(state, participants):
    return {nid: {"activity": copy.deepcopy(state["npcs"][nid]["activity"]),
                  "plan": copy.deepcopy(state["npcs"][nid]["activity_plan"]),
                  "morale": copy.deepcopy(state["npcs"][nid]["morale"]),
                  **accounting_context(state, nid),
                  **({"schedule": copy.deepcopy(state["npcs"][nid]["daily_schedule"]),
                      "morning_until": state["npcs"][nid]["morning_until"],
                      "current_occupation": copy.deepcopy(occupational_window(state["npcs"][nid], datetime.fromisoformat(state["time"]))) if state["npcs"][nid]["activity"]["status"] == "awake" and not state["npcs"][nid]["activity_plan"] and not pending_work(state, nid) and not any(e["npc"] == nid and e["status"] == "traveling" for e in state.get("npc_travel", [])) else None,
                      "location": state["npcs"][nid]["location"]} if "daily_schedule" in state["npcs"][nid] else {})}
            for nid in sorted(participants) if "activity" in state["npcs"][nid]}

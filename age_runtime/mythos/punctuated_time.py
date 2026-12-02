"""Punctuated Narrative X0a: one logical, stationary elapsed interval.

No new calendar, event simulation, or automatic routine provisioning. The
existing native temporal processor owns all material consequences.
"""
from datetime import datetime
from age_runtime.core import dxd_conditions, dxd_hitpoints, dxd_injury
from age_runtime.mythos import fear_behavior, pacing


def execute(state, rules, request, advance, ending):
    if (not isinstance(request, dict) or set(request) != {"kind", "minutes", "basis"}
            or request["kind"] != "punctuate" or type(request["minutes"]) is not int
            or not 1 <= request["minutes"] <= 1440):
        raise ValueError("invalid punctuated interval")
    basis = request["basis"]
    if (not isinstance(basis, str) or not basis.strip() or len(basis) > 600
            or any(ord(c) < 32 for c in basis)):
        raise ValueError("punctuated interval requires GM basis")
    pc = state["dxd"]
    clock = pc.get("activity")
    if (not rules.get("narrative_establishment") or not clock or "pacing" not in state
            or state["ending"] or state.get("pending_morale")
            or dxd_hitpoints.incapacitated(pc) or clock["status"] != "awake"
            or fear_behavior.constrained(state, rules)):
        raise ValueError("punctuated interval unavailable")
    if state["pacing"]["current"] is not None:
        raise ValueError("close current Spotlight before punctuating")
    start = datetime.fromisoformat(state["time"])
    deadline = datetime.fromisoformat(rules["end"])
    seconds = min(request["minutes"] * 60, int((deadline - start).total_seconds()))
    if seconds <= 0:
        raise ValueError("no time remaining")
    # Same native activity as ordinary waiting, but no synthetic wait
    # actions, action triggers, Tests, scene instances or player turns.
    # Explicit authored interruptions and native incapacity remain binding.
    # GM must not skip a known material decision or unresolved urgent hazard.
    reason = advance(state, rules, seconds, "low_energy", interruptible=True)
    elapsed = int((datetime.fromisoformat(state["time"]) - start).total_seconds())
    if elapsed <= 0 and reason is None:
        raise ValueError("punctuated interval did not advance")
    if reason == "character_death" or (pc.get("injury") and
            dxd_injury.projection(pc["injury"])["status"] == "dead"):
        reason = "character_death"
    elif reason is None and state["time"] >= rules["end"]:
        reason = "horizon"
    elif reason is None:
        reason = "duration_reached"
    record = {"started": start.isoformat(), "ended": state["time"],
              "location": state["location"], "turn": state["turn"],
              "requested_seconds": request["minutes"] * 60,
              "elapsed_seconds": elapsed, "basis": basis.strip(),
              "stop": reason}
    state.setdefault("punctuated_intervals", []).append(record)
    if "routine_source" in state:
        state["routine_source"] = None
    dxd_conditions.refresh_sleep_limit(pc["concerns"], clock, pc["attributes"])
    pacing.reconcile_scene(state, rules)
    if reason in ("character_death", "horizon"):
        state["ending"] = ending(state, rules,
                                 "character_death" if reason == "character_death" else "limit",
                                 "punctuate")

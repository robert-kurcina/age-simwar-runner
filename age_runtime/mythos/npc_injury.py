"""Opt-in consequential NPC Injury authority; no independent casualty ledger."""
from datetime import timedelta
from age_runtime.core import dxd_injury


def initialize(state, rules):
    ids = rules.get("native_npc_injury", [])
    if not isinstance(ids, list) or any(not isinstance(n, str) for n in ids) or len(set(ids)) != len(ids):
        raise ValueError("invalid consequential NPC Injury selection")
    if ids and not (rules.get("native_injury_lifecycle") and rules.get("npc_temporal")):
        raise ValueError("NPC Injury requires native lifecycle and shared clock")
    for nid in ids:
        npc = state["npcs"].get(nid)
        if not npc or "body" not in npc or "concerns" not in npc:
            raise ValueError("NPC Injury requires native body and Concerns")
        if npc["body"]["physical"]["bodypoints"] is None:
            raise ValueError("NPC Injury requires explicit Bodypoint adjustment")
        npc["injury"] = dxd_injury.initial(
            npc["body"]["physical"]["bodypoints"], npc["dxd_attributes"]["SIZ"],
            npc["concerns"]["capacity"]["recovery_rate"],
            accounting=rules.get("injury_accounting", "legacy"))


def validate_beat(state, cfg, spec):
    effect = spec.get("npc_injury_on_dof")
    if effect is None:
        return
    if (not isinstance(effect, dict) or set(effect) != {"npc", "injury"}
            or not isinstance(effect["npc"], str)
            or type(effect["injury"]) is not int or effect["injury"] < 1):
        raise ValueError("invalid reviewed NPC Injury effect")
    npc = state["npcs"].get(effect["npc"], {})
    if ("injury" not in npc or npc["location"] != cfg["location"]
            or dxd_injury.incapacitated(npc["injury"])
            or any(e["npc"] == effect["npc"] and e["status"] == "traveling"
                   for e in state.get("npc_travel", []))):
        raise ValueError("NPC Injury target unavailable")


def stop_activity(state, nid):
    from age_runtime.mythos import npc_time
    npc = state["npcs"][nid]
    npc_time.interrupt(state, nid, reason="physical_incapacity")
    if "offscreen_since" in npc:
        npc["offscreen_since"] = None
    for event in state.get("npc_travel", []):
        if event["npc"] == nid and event["status"] == "traveling":
            event.update(status="interrupted", resolved_at=state["time"])
    for event in state.get("timed_detail_events", []):
        if event["npc"] == nid and event["status"] == "scheduled":
            event.update(status="cancelled", cancelled_at=state["time"],
                         cancellation_basis="Physical incapacity")


def apply_beat(state, cfg, spec, result):
    effect = spec.get("npc_injury_on_dof")
    if effect is None or result["passed"] or not result["dof"]:
        return
    validate_beat(state, cfg, spec)
    nid = effect["npc"]
    injury = state["npcs"][nid]["injury"]
    dxd_injury.apply(injury, effect["injury"])
    if dxd_injury.incapacitated(injury):
        stop_activity(state, nid)


def next_boundary(state, cursor, finish):
    for npc in state["npcs"].values():
        span = dxd_injury.next_boundary(npc.get("injury"))
        if span is not None:
            finish = min(finish, cursor + timedelta(seconds=span))
    return finish


def advance(state, seconds):
    for npc in state["npcs"].values():
        if "injury" in npc:
            dxd_injury.advance(npc["injury"], seconds)


def projection(state):
    return {nid: {"location": npc["location"], **dxd_injury.projection(npc["injury"])}
            for nid, npc in sorted(state["npcs"].items()) if "injury" in npc}

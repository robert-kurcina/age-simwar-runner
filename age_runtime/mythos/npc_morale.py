"""Prospective local Major NPC Morale; reuse native actor pools and task state.

No general combat scheduler or independent NPC simulation. The trusted GM
identifies the actual trigger, action and context before the actor's Test.
"""
from datetime import datetime

from age_runtime.core import dxd, dxd_conditions, dxd_injury, dxd_modifiers, dxd_morale
from age_runtime.mythos import gm_facts, npc_time

POLICY = "local_major_v1"


def enabled(rules):
    return rules.get("npc_morale_policy") == POLICY


def validate_policy(rules):
    if (not enabled(rules) or rules.get("setting") != "Fear!"
            or not all(rules.get(k) for k in ("narrative_establishment", "npc_temporal",
                                             "npc_agency", "npc_task_continuity"))):
        raise ValueError("invalid reviewed local NPC Morale policy")


def latest(state, nid):
    events = state["npcs"][nid].get("morale", {}).get("events", [])
    return next((e for e in reversed(events) if e.get("authority") == POLICY), None)


def interrupted_now(state, rules, nid):
    if not enabled(rules):
        return False
    return any(event.get("authority") == POLICY and event["at"] == state["time"]
               and not event["passed"] and event["context"] == "combat"
               and event["lost_actions"]
               for event in state["npcs"][nid].get("morale", {}).get("events", []))


def idle_seconds_remaining(state, rules, nid):
    if not enabled(rules):
        return 0
    now = datetime.fromisoformat(state["time"])
    return max([0] + [
        10 * event["idle_combat_turns"] - int((now - datetime.fromisoformat(event["at"])).total_seconds())
        for event in state["npcs"][nid].get("morale", {}).get("events", [])
        if event.get("authority") == POLICY and event["idle_combat_turns"]
    ])


def require_new_work(state, rules, nid):
    # No new work at the same committed boundary following a lost Action.
    # This does not block speech, being targeted, or a retreat. Exact
    # Initiative handoff and subsequent lost Actions remain GM authority.
    if interrupted_now(state, rules, nid):
        raise ValueError("NPC lost Action: resolve actual Initiative handoff before new work")
    if idle_seconds_remaining(state, rules, nid):
        raise ValueError("NPC Shock idle interval not elapsed")


def record(state, rules, request, npc_available, text):
    if (not enabled(rules) or not isinstance(request, dict)
            or set(request) != {"npc", "fact", "kind", "trigger", "context",
                                "intended_action", "basis"}):
        raise ValueError("invalid reviewed NPC Morale request")
    nid = request["npc"]
    if not isinstance(nid, str) or nid not in state["npcs"]:
        raise ValueError("unknown Major NPC")
    npc = state["npcs"][nid]
    if (not npc.get("morale") or not npc.get("concerns") or not npc.get("activity")
            or npc["location"] != state["location"]
            or not npc_available(state, rules, {"npc": nid, "location": state["location"]})):
        raise ValueError("Morale requires available local native Major NPC")
    kind, trigger, context = request["kind"], request["trigger"], request["context"]
    if (not isinstance(kind, str) or not isinstance(trigger, str)
            or context not in ("combat", "safety", "peril")
            or (context == "safety" and kind == "bravery" and trigger == "harm")):
        raise ValueError("invalid NPC Morale circumstance")
    spec = dxd_morale.specification(kind, trigger)
    intention = text(request["intended_action"], 240)
    basis = text(request["basis"], 240)
    fact = request["fact"]
    if not isinstance(fact, str):
        raise ValueError("Morale requires actor-known trigger fact")
    evidence = next((f for f in gm_facts.projection(state)
                     if f["id"] == fact and nid in f["known_by"]
                     and f["location"] == npc["location"]
                     and "superseded_by" not in f), None)
    if evidence is None:
        raise ValueError("Morale requires current local actor-known trigger fact")
    events = npc["morale"]["events"]
    now = datetime.fromisoformat(state["time"])
    # Actual native ten-second interval is conservative, not a claim that
    # game turns and Combat Turns are identical. No reroll via new fact ID.
    if any(e.get("authority") == POLICY and (e["fact"] == fact and e["kind"] == kind
            or (e["kind"] == kind and
                (now - datetime.fromisoformat(e["at"])).total_seconds() < 10))
           for e in events):
        raise ValueError("NPC Morale trigger already resolved or within ten seconds")
    if "Grit" in npc["skills"]:
        spec["skill"] = "Grit"
    gathered = dxd_modifiers.gather(npc["dxd_attributes"], npc["skills"],
                                    npc["dxd_traits"], spec, player=False)
    mods = dxd_modifiers.totals(gathered)
    concern = dxd_conditions.penalty_dice(npc["concerns"], decision=True)
    injury = dxd_injury.penalty_dice(npc["injury"]) if "injury" in npc else 0
    nervous = 1 if npc["morale"]["fear"] == 1 else 0
    # Fear! has no PML/Favor in the current source. Do not spend or emulate
    # the older NPC-agency trial's Favor pool. No support in this pilot.
    args = {"tn": spec["tn"], "dm": mods["dm"] + spec["fixed_dm"],
            "bonus": mods["bonus"], "penalty": mods["penalty"] + concern + injury + nervous}
    event = f"npc-morale:{nid}:{kind}:{fact}"
    result = dxd.test(f"{state['seed']}:{event}", **args)
    reaction = dxd_morale.apply(npc["morale"], npc["concerns"],
        kind=kind, trigger=trigger, result=result, event=event, turn=state["turn"],
        grit=npc["skills"].get("Grit", 0))
    lost = (1 if kind == "bravery" else 1 + result["dof"] if kind == "shock" else 0) if not result["passed"] and context == "combat" else 0
    idle_turns = 1 + result["dof"] if not result["passed"] and kind == "shock" and context == "safety" else 0
    # Interrupt existing committed work, not the NPC's underlying goal.
    # No fabricated movement, injury, elapsed time, or successful task.
    task = npc_time.pending_work(state, nid)
    plan = npc.get("activity_plan")
    interrupt = bool(lost or idle_turns or
                     (not result["passed"] and kind == "fear" and npc["morale"]["fear"] >= 2 and context != "safety"))
    if interrupt:
        npc_time.interrupt(state, nid, reason="npc_morale")
    reaction.update(authority=POLICY, fact=fact, at=state["time"], context=context,
                    intended_action=intention, basis=basis, inputs=args,
                    gathered=gathered, result=result, condition_penalty=concern,
                    injury_penalty=injury, nervous_penalty=nervous,
                    lost_actions=lost, idle_combat_turns=idle_turns,
                    initiative_handoff_due=bool(lost and kind == "bravery"),
                    interrupted_task=task["id"] if interrupt and task else None,
                    interrupted_activity=bool(interrupt and plan))
    dxd_conditions.refresh_sleep_limit(npc["concerns"], npc["activity"], npc["dxd_attributes"])


def projection(state, rules):
    if not enabled(rules):
        return None
    return {nid: {"fear": npc["morale"]["fear"], "stress": npc["concerns"]["stress"],
                  "latest": event, "new_work_blocked_at_boundary": interrupted_now(state, rules, nid),
                  "shock_idle_seconds_remaining": idle_seconds_remaining(state, rules, nid)}
            for nid, npc in state["npcs"].items()
            if (event := latest(state, nid)) is not None and npc["location"] == state["location"]}

"""Reviewed medical care using the existing timed event queue.

Legacy bandaging remains pinned to historical profiles. A separately reviewed
Medic case resolves an actual caregiver Test and its once-per-accident effect.
"""
from datetime import datetime, timedelta
from age_runtime.core import dxd_injury, dxd_hitpoints
from random import Random


def pending(state):
    return next((e for e in state.get("timed_detail_events", [])
                 if e.get("authority") in ("medical_bandage", "medical_treatment") and e["status"] == "scheduled"), None)


def eligible(state, rules, nid, location, npc_available):
    npc = state["npcs"][nid]
    return (npc["location"] == location and state["location"] == location
            and npc_available(state, rules, {"npc": nid, "location": location})
            and not npc.get("activity_plan"))


def schedule(state, rules, request, npc_available, text):
    cfg = rules.get("medical_bandaging")
    injury = state["dxd"].get("injury")
    if not cfg or not injury or state["ending"] or not isinstance(request, dict) or set(request) != {"npc", "basis"}:
        raise ValueError("medical bandaging unavailable")
    nid = request["npc"]
    if not isinstance(nid, str) or nid not in cfg["caregivers"]:
        raise ValueError("caregiver not reviewed")
    pool = state["dxd"].get("hitpoints")
    if (not injury["injury"] and not (pool and pool["current"] < pool["capacity"])) or dxd_injury.projection(injury)["status"] == "dead":
        raise ValueError("no treatable living patient")
    if not eligible(state, rules, nid, state["location"], npc_available):
        raise ValueError("caregiver unavailable")
    ledger = state["timed_detail_events"]
    if pending(state) or len(ledger) >= 64 or any(e["npc"] == nid and e["status"] == "scheduled" for e in ledger):
        raise ValueError("conflicting treatment or caregiver commitment")
    if state["medical_supplies"].get(nid, 0) < 1:
        raise ValueError("no reviewed bandage supply")
    due = datetime.fromisoformat(state["time"]) + timedelta(minutes=10)
    if due > datetime.fromisoformat(rules["end"]):
        raise ValueError("treatment exceeds scenario horizon")
    basis = text(request["basis"], 240)
    # Consume at commencement; an interrupted application does not refund it.
    state["medical_supplies"][nid] -= 1
    ledger.append({"id": f"medical:{len(ledger)}", "npc": nid, "object": None,
                   "permission": None, "authority": "medical_bandage",
                   "location": state["location"], "scheduled_at": state["time"],
                   "due": due.isoformat(), "status": "scheduled", "basis": basis})


def interrupt_unavailable(state, rules, npc_available, *, engaged=None, moving=False):
    event = pending(state)
    if event and (moving or engaged == event["npc"] or not eligible(state, rules, event["npc"], event["location"], npc_available)
                  or dxd_injury.projection(state["dxd"]["injury"])["status"] == "dead"):
        event.update(status="interrupted", interrupted_at=state["time"])


def resolve(state, rules, event, npc_available):
    injury = state["dxd"]["injury"]
    if not eligible(state, rules, event["npc"], event["location"], npc_available) or dxd_injury.projection(injury)["status"] == "dead":
        event["status"] = "prerequisite_unmet"
        return
    before = injury["injury"]
    injury["injury"] = max(0, before - 1)
    # Dying remains latched until Bodypoints reach zero, per dedicated rule.
    if injury["injury"] <= injury["capacity"]:
        injury["dying_seconds"] = 0
        injury["dying_latched"] = False
    pool = state["dxd"].get("hitpoints")
    if pool:
        restored = dxd_hitpoints.recover(pool, Random(f"{state['seed']}:{event['id']}:bandage").randint(1, 6))
        event["hitpoints_restored"] = restored
    event.update(status="completed", bodypoints_restored=before - injury["injury"])
    state["observations"].append("Bandaging has restored one Bodypoint." if before else "Bandaging is complete.")


def validate_treatment(rules):
    from age_runtime.core import dxd
    cfg = rules.get("medical_treatment")
    fields = {"caregiver", "location", "incident", "expected_injury", "minutes", "tn"}
    if (not isinstance(cfg, dict) or set(cfg) != fields
            or rules.get("medical_bandaging") or rules.get("setting") != "Fear!"
            or not all(rules.get(k) for k in ("native_injury_lifecycle", "native_hitpoints",
                        "npc_temporal", "narrative_establishment"))
            or not isinstance(cfg["caregiver"], str) or cfg["caregiver"] not in rules["npcs"]
            or cfg["location"] not in rules["locations"]
            or not isinstance(cfg["incident"], str) or not cfg["incident"].startswith("fact:")
            or type(cfg["expected_injury"]) is not int or cfg["expected_injury"] < 1
            or type(cfg["minutes"]) is not int or not 1 <= cfg["minutes"] <= 30
            or type(cfg["tn"]) is not int or cfg["tn"] not in dxd.STANDARD_TNS):
        raise ValueError("invalid reviewed Medic case")


def schedule_treatment(state, rules, request, npc_available, text):
    """One source-reviewed accident, not a universal wound diagnosis API."""
    from age_runtime.mythos import gm_facts
    cfg = rules.get("medical_treatment")
    if (not cfg or state["ending"] or not isinstance(request, dict)
            or set(request) != {"npc", "fact", "basis"}
            or request["npc"] != cfg["caregiver"]
            or state["location"] != cfg["location"]):
        raise ValueError("reviewed Medic treatment unavailable")
    nid = cfg["caregiver"]
    pc, npc = state["dxd"], state["npcs"][nid]
    # Require the actual failed, fall-bearing native action, not a new label
    # assigned by the GM to a previously treated or unrelated injury.
    action = "native:" + cfg["incident"]
    if (pc["injury"]["injury"] != cfg["expected_injury"]
            or dxd_injury.projection(pc["injury"])["status"] == "dead"
            or not any(t["action"] == action and not t["result"]["passed"] for t in pc["tests"])
            or not any(isinstance(h, dict) and h.get("narrative", {}).get("kind") == "native_adjudication"
                       and h["narrative"].get("fact") == cfg["incident"]
                       and h["narrative"].get("on_failure", {}).get("fall") for h in state["history"])):
        raise ValueError("reviewed accident injury not established")
    fact = next((f for f in gm_facts.projection(state) if f["id"] == request["fact"]), None)
    if (not fact or "superseded_by" in fact or fact["location"] != state["location"]
            or not {"pc", nid} <= set(fact["known_by"]) or fact["at"] != state["time"]
            or fact["turn"] != state["turn"]):
        raise ValueError("treatment requires current local mutually known care and consent fact")
    if (not eligible(state, rules, nid, state["location"], npc_available)
            or npc.get("morale", {}).get("fear", 0) >= 2
            or type(npc.get("skills", {}).get("Medic")) is not int or npc["skills"]["Medic"] < 1):
        raise ValueError("reviewed Medic unavailable")
    ledger = state["timed_detail_events"]
    if (pending(state) or len(ledger) >= 64
            or any(e.get("authority") == "medical_treatment" for e in ledger)
            or any(e["npc"] == nid and e["status"] == "scheduled" for e in ledger)
            or state["medical_supplies"].get(nid, 0) != 1):
        raise ValueError("reviewed single application unavailable")
    due = datetime.fromisoformat(state["time"]) + timedelta(minutes=cfg["minutes"])
    if due > datetime.fromisoformat(rules["end"]):
        raise ValueError("treatment exceeds scenario horizon")
    basis = text(request["basis"], 240)
    state["medical_supplies"][nid] -= 1
    ledger.append({"id": "medical:medic", "npc": nid, "object": None, "permission": None,
                   "authority": "medical_treatment", "location": state["location"],
                   "incident": cfg["incident"], "fact": fact["id"], "basis": basis,
                   "scheduled_at": state["time"], "due": due.isoformat(), "status": "scheduled",
                   "work_seconds": 0})


def resolve_treatment(state, rules, event, npc_available):
    from age_runtime.core import dxd, dxd_conditions, dxd_modifiers
    from age_runtime.mythos import gm_facts
    cfg = rules["medical_treatment"]
    nid = event["npc"]
    pc, npc = state["dxd"], state["npcs"][nid]
    injury = pc["injury"]
    fact = next((f for f in gm_facts.projection(state) if f["id"] == event["fact"]), None)
    if (event["work_seconds"] != cfg["minutes"] * 60
            or not eligible(state, rules, nid, event["location"], npc_available)
            or npc.get("morale", {}).get("fear", 0) >= 2
            or not fact or "superseded_by" in fact
            or injury["injury"] != cfg["expected_injury"]
            or dxd_injury.projection(injury)["status"] == "dead"):
        event["status"] = "prerequisite_unmet"
        return
    gathered = dxd_modifiers.gather(npc["dxd_attributes"], npc["skills"], npc["dxd_traits"],
                                   {"attribute": "KNO", "skill": "Medic"}, player=False)
    args = dxd_modifiers.totals(gathered)
    args["penalty"] += dxd_conditions.penalty_dice(npc["concerns"], decision=True)
    args["penalty"] += dxd_injury.penalty_dice(npc["injury"])
    args["penalty"] += int(npc.get("morale", {}).get("fear", 0) >= 1)
    args["tn"] = cfg["tn"]
    result = dxd.test(f"{state['seed']}:medic:{cfg['incident']}:{nid}", **args)
    event.update(status="completed", test={"inputs": args, "gathered": gathered, "result": result},
                 bodypoints_restored=0, hitpoints_restored=0)
    if not result["passed"]:
        state["observations"].append("The physician's reviewed treatment did not restore Bodypoints or Hitpoints.")
        return
    level = npc["skills"]["Medic"]
    amount = min(injury["injury"], level * injury["capacity"] // 10)
    injury["injury"] -= amount
    injury.pop("recuperation", None)
    if injury["injury"] <= injury["capacity"]:
        injury["dying_seconds"] = 0
        injury["dying_latched"] = False
    die = Random(f"{state['seed']}:medic-recovery:{cfg['incident']}:{nid}").randint(1, 6)
    hp = dxd_hitpoints.recover(pc["hitpoints"], die + level)
    event.update(bodypoints_restored=amount, hitpoints_restored=hp, recovery_die=die)
    from age_runtime.mythos import epistemic_shock
    if amount or hp:
        epistemic_shock.clear_fazed_on_recovery(state)
    state["observations"].append(f"Successful Medic treatment restored {amount} Bodypoints and {hp} Hitpoints.")


def awaken(state, rules, request, npc_available, text):
    """Reviewed present caregiver attempts to rouse a subdued patient."""
    if not rules.get("native_awakening") or state["ending"] or not isinstance(request, dict) or set(request) != {"npc", "basis"}:
        raise ValueError("assisted awakening unavailable")
    nid = request["npc"]
    if not isinstance(nid, str) or nid not in rules.get("medical_bandaging", {}).get("caregivers", {}):
        raise ValueError("caregiver not reviewed")
    if not eligible(state, rules, nid, state["location"], npc_available):
        raise ValueError("caregiver unavailable")
    if any(e["npc"] == nid and e["status"] == "scheduled" for e in state.get("timed_detail_events", [])):
        raise ValueError("caregiver has conflicting commitment")
    basis = text(request["basis"], 240)
    pc = state["dxd"]
    if not pc.get("hitpoints", {}).get("unconscious"):
        raise ValueError("patient not unconscious")
    result = dxd_hitpoints.assisted_awaken(pc, state["seed"])
    pc["hitpoints"]["awakening_checks"][-1].update(npc=nid, basis=basis, at=state["time"])
    state["observations"].append("You regain consciousness with assistance." if result["passed"] else "An attempt to rouse you was unsuccessful.")

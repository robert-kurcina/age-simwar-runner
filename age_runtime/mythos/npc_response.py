"""Reviewed NPC intervention into an existing timed world outcome.

Uses the shared task queue, native Test and clock; no arbitrary flag grants.
"""
import re
from datetime import datetime, timedelta

from age_runtime.core import dxd
from age_runtime.mythos import crucible_drive, events, gm_facts, npc_agency, npc_time


def validate(rules):
    if "npc_crisis_responses" not in rules:
        return
    profiles = rules["npc_crisis_responses"]
    if (not crucible_drive.enabled(rules) or not rules.get("npc_task_continuity")
            or not rules.get("npc_agency") or not isinstance(profiles, dict) or not profiles):
        raise ValueError("invalid NPC crisis response profile")
    for key, spec in profiles.items():
        if (not isinstance(key, str) or not isinstance(spec, dict)
                or set(spec) != {"npc", "clock", "location", "minutes", "test", "award", "intent"}
                or not isinstance(spec["npc"], str) or spec["npc"] not in rules["crucible_drives"]
                or not isinstance(spec["location"], str) or spec["location"] not in rules["locations"]
                or not isinstance(spec["clock"], str)
                or type(spec["minutes"]) is not int or not 1 <= spec["minutes"] <= 30
                or spec["award"] not in ("Leadership", "Duty", "Heroism")
                or not isinstance(spec["intent"], str) or not spec["intent"].strip()):
            raise ValueError("invalid reviewed NPC crisis response")
        clock = rules["event_clocks"].get(spec["clock"], {})
        if (clock.get("segments") != 1 or not clock.get("interval_seconds")
                or not clock.get("observation") or clock.get("locations")
                or clock.get("visibility", {}).get("locations") != [spec["location"]]
                or not clock.get("requires_flags") or not clock.get("excludes_flags")):
            raise ValueError("response requires reviewed single-stage local crisis clock")
        test = spec["test"]
        if (not isinstance(test, dict) or set(test) != {"attribute", "skill", "tn", "decision"}
                or test["attribute"] not in ("PRE", "INT", "KNO", "POW", "REF", "STR", "FOR")
                or not isinstance(test["skill"], str) or type(test["tn"]) is not int
                or not 1 <= test["tn"] <= max(dxd.STANDARD_TNS) or type(test["decision"]) is not bool):
            raise ValueError("invalid reviewed response Test")


def available(state, rules, spec, npc_available):
    actor, key, loc = spec["npc"], spec["clock"], spec["location"]
    clock = state["narrative_events"]["clocks"][key]
    return (not clock["resolved"] and events.clock_eligible(state, rules["event_clocks"][key])
            and state["npcs"][actor]["location"] == loc
            and npc_available(state, rules, {"npc": actor, "location": loc}))


def schedule(state, rules, request, npc_available, text):
    fields = {"id", "response", "fact", "basis"}
    if not isinstance(request, dict) or set(request) not in (fields, fields | {"objective"}):
        raise ValueError("invalid NPC crisis response request")
    eid, key, fact = (request[k] for k in ("id", "response", "fact"))
    if not isinstance(eid, str) or not re.fullmatch(r"evt:[a-z][a-z0-9_]{0,63}", eid) or not isinstance(key, str) or not isinstance(fact, str):
        raise ValueError("invalid NPC crisis response identity")
    spec = rules.get("npc_crisis_responses", {}).get(key)
    if not spec or not available(state, rules, spec, npc_available):
        raise ValueError("NPC crisis response not available")
    actor, loc = spec["npc"], spec["location"]
    from age_runtime.mythos import npc_morale
    npc_morale.require_new_work(state, rules, actor)
    npc = state["npcs"][actor]
    if spec["test"]["skill"] not in npc["skills"] or spec["test"]["attribute"] not in npc["dxd_attributes"]:
        raise ValueError("response requires owned native Skill and Attribute")
    evidence = next((e for e in gm_facts.projection(state, actor=actor) if e["id"] == fact
                     and e["location"] == loc and "superseded_by" not in e), None)
    if evidence is None:
        raise ValueError("response requires actor-known current local evidence")
    # The GM must affirm that this evidence actually concerns this crisis.
    ledger = state["timed_detail_events"]
    target = "clock:" + spec["clock"]
    if (len(ledger) >= 64 or npc.get("activity_plan") or any(e["id"] == eid
            or (e.get("authority") == "npc_crisis_response" and e["npc"] == actor and e["object"] == target)
            or (e["status"] == "scheduled" and (e["npc"] == actor or e["object"] == target)) for e in ledger)):
        raise ValueError("duplicate response or conflicting activity")
    objective = npc_agency.objective_link(state, actor, request)
    due = datetime.fromisoformat(state["time"]) + timedelta(minutes=spec["minutes"])
    if due > datetime.fromisoformat(rules["end"]):
        raise ValueError("response exceeds scenario horizon")
    ledger.append({"id": eid, "response": key, "npc": actor, "object": target,
                   "permission": None, "authority": "npc_crisis_response", "location": loc,
                   "scheduled_at": state["time"], "due": due.isoformat(), "status": "scheduled",
                   "basis": text(request["basis"], 240), "fact": fact, "work_seconds": 0, **objective})


def resolve(state, rules, entry, npc_available):
    spec = rules["npc_crisis_responses"][entry["response"]]
    if entry["work_seconds"] != spec["minutes"] * 60 or not available(state, rules, spec, npc_available):
        entry.update(status="prerequisite_unmet", assessment="The intervention did not complete before circumstances changed.")
        return False
    actor, key = spec["npc"], spec["clock"]
    inputs, audit = npc_agency.modifiers(state, rules, actor, spec["test"], "important")
    args = dict(inputs, tn=spec["test"]["tn"])
    result = dxd.test(f"{state['seed']}:npc-response:{actor}:{key}", **args)
    state["npcs"][actor]["favor"] -= inputs["favor"]
    entry.update(status="completed", test={"inputs": args, "resource_audit": audit, "result": result})
    if not result["passed"]:
        entry["assessment"] = "The intervention failed; independent rescue efforts may continue."
        return False
    clock = state["narrative_events"]["clocks"][key]
    clock["seconds"] = 0
    clock.pop("timing_offset", None)
    observed = events.mark(state, key, rules["event_clocks"][key], 1)
    entry.update(resolved_clock=key, assessment="Your intervention succeeded. " + rules["event_clocks"][key]["observation"])
    return bool(observed and key in rules.get("clock_response_windows", ()))


def award(state, rules, request):
    actor, eid, category = (request[k] for k in ("npc", "event", "award"))
    entry = next((e for e in state.get("timed_detail_events", []) if e["id"] == eid
                  and e.get("authority") == "npc_crisis_response" and e["npc"] == actor
                  and e["status"] == "completed" and e.get("resolved_clock")
                  and e.get("test", {}).get("result", {}).get("passed")), None)
    spec = rules.get("npc_crisis_responses", {}).get(entry["response"]) if entry else None
    if not spec or category != spec["award"] or any(e.get("event") == eid for e in state.get("crucible_xp", [])):
        raise ValueError("award requires distinct completed reviewed NPC accomplishment")
    state.setdefault("crucible_xp", []).append({"npc": actor, "event": eid, "category": category,
        "assignments": [], "significance": "accomplishment", "xp": 10, "accomplishment": entry["assessment"],
        "at": state["time"], "turn": state["turn"]})

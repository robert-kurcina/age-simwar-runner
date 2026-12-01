"""Read-only pre-proposal review; no dramatic score or execution authority."""
import copy

from age_runtime.mythos import agreements, establishment, npc_agency
from age_runtime.core import dxd_injury

QUESTIONS = (
    ("anticipation", "What earned uncertainty or impending consequence can the player anticipate?"),
    ("investment", "Which established person, obligation or player-confirmed goal matters here?"),
    ("pressure", "What independent development can change the situation through existing authority?"),
    ("recontextualization", "Does new evidence legitimately change the meaning of an earlier encounter?"),
    ("opportunity", "What feasible intervention, refusal or alternative could materially change events?"),
    ("consequence", "What actual cost, gain, loss or residual condition follows the proposed operation?"),
    ("contrast", "Would relief, ordinary humanity or quiet observation serve better than further escalation?"),
)


def projection(state, rules, packet):
    if state.get("ending"):
        return None
    ref = packet["referee"]
    public = packet["player_surface"]
    flags = set(state["flags"])
    pressures = []
    live = state.get("narrative_events", {}).get("clocks", {})
    for key, spec in rules.get("event_clocks", {}).items():
        clock = live.get(key)
        if (not clock or clock["resolved"] or not spec.get("interval_seconds")
                or not set(spec.get("requires_flags", [])) <= flags
                or set(spec.get("excludes_flags", [])) & flags):
            continue
        from age_runtime.mythos.events import clock_eligible
        if not clock_eligible(state, spec):
            continue
        remaining = ((spec["segments"] - clock["marks"]) * spec["interval_seconds"]
                     - clock["seconds"])
        pressures.append({"clock": key, "seconds_remaining_if_eligible": remaining,
                          "source": spec["source"]})
    pressures.sort(key=lambda p: (p["seconds_remaining_if_eligible"], p["clock"]))
    participants = {p["id"] for p in ref.get("participants", [])}
    goals = npc_agency.project(state)
    actors = []
    for nid, npc in sorted(state["npcs"].items()):
        active = [g for g in goals.values() if g["npc"] == nid
                  and g["status"] in ("active", "deferred")]
        if nid not in participants and not active:
            continue
        actors.append({"npc": nid, "local": npc["location"] == state["location"] and not any(
                           e["npc"] == nid and e["status"] == "traveling"
                           for e in state.get("npc_travel", [])),
                       "location": npc["location"],
                       "incapacitated": dxd_injury.incapacitated(npc.get("injury")),
                       "objectives": [npc_agency.objective_context(state, g) for g in active[:4]],
                       "journeys": [{"destination": e["destination"], "status": e["status"],
                                     "objective": e.get("objective"), "due": e["due"],
                                     **({"source": {"kind": "journey", "id": i}}
                                        if e["status"] in ("completed", "interrupted") else {})}
                                    for i, e in enumerate(state.get("npc_travel", []), 1)
                                    if e["npc"] == nid][-3:]})
    threads = [t for t in ref.get("mystery_graph", {}).get("threads", [])
               if t["status"] == "encountered"]
    commitments = [a for a in agreements.project(state).values()
                   if a["kind"] == "commitment" and a["npc"] in participants]
    memory = ref.get("contextual_memory", {})
    result = {
        "stage": "before_consequential_proposal",
        "revision": public["revision"],
        "questions": [{"dimension": k, "question": q} for k, q in QUESTIONS],
        "player_confirmed_objectives": list(establishment.pc_objectives(state).values())[-4:],
        "recent_player_evidence": public.get("discoveries", [])[-4:] + public.get("observations", [])[-4:],
        "encountered_threads": threads[:4],
        "commitments": commitments[-4:],
        "active_pressures": pressures[:4],
        "actors": actors[:8],
        "memory_references": {k: [e["id"] for e in memory.get(k, [])][:6]
                              for k in ("player_recollections", "private_continuity")},
        "procedure": [
            "Before consequential proposals, review only relevant dimensions; do not perform seven mandatory checks on routine turns.",
            "Choose an NPC objective and method from actor-owned evidence, capability, access and time. Reassess after committed outcome; never invent completed work.",
            "Preserve player intent. Prefer supported ordinary execution; disclose material trade-offs, feasible alternatives or actual limits instead of silently replacing the goal.",
            "Use existing proposal, establishment and native Test operations; verify results before rendering. A dramatic candidate is not permission or a committed event.",
            "Retain uncertainty, prevention, refusal, withdrawal, relief and independent actor decisions. No compulsory climax, PC emotion, guaranteed victory or scripted loss."
        ],
        "authority": "GM only. Private pressure and actor evidence are not player perception. No new state, dice, mechanical effect or authority."
    }
    return copy.deepcopy(result)

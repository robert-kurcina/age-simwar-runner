"""Trusted GM awards for completed Core Book VII accomplishments.

Facts establish evidence, not semantic eligibility; the GM reviews distinct contributions.
Use the existing PC XP pool and NPC Crucible feedback, not a new progression system.
"""
import copy
from age_runtime.mythos import crucible_drive

VALUES = {"Discovery": 10, "Goal": 10, "Heroism": 10, "Duty": 10,
          "Leadership": 10, "Insight": 50, "Challenge": 10}
ELEMENTS = ("Ally", "Settlement", "Tragedy", "Denizen Type", "Creature", "Phenomenon", "Invention", "Other")
GUIDANCE = (
    "Recognize earned XP during play. Establish adventure_xp with actor, category, fact, accomplishment; "
    "Discovery also requires element (Ally, Settlement, Tragedy, Denizen Type, Creature, Phenomenon, Invention, Other), "
    "once per element category per game session. Goal, Heroism, Duty, Leadership each 10 for a distinct completed "
    "contribution under danger; Insight 50 for exceptional ingenuity executed. For a qualifying failed PC Test use "
    "category Challenge and test (one-based index) instead of fact; actual Degree of Failure required. "
    "Review actual accomplishment and actor-known evidence, not intention; credit distinct contributions once, including "
    "across existing Crucible awards. Award Character Emphasis through its existing native operation. "
    "Other Core awards still need their appropriate authority."
)


def enabled(rules):
    return bool(rules.get("narrative_establishment"))


def session(state):
    return state["dxd"].get("drama", {}).get("session", 0)


def record(state, rules, request):
    if not enabled(rules) or not isinstance(request, dict):
        raise ValueError("adventure XP unavailable")
    actor, category = request.get("actor"), request.get("category")
    if not isinstance(actor, str) or not isinstance(category, str) or category not in VALUES:
        raise ValueError("invalid adventure XP actor or category")
    if actor != "pc" and (not crucible_drive.enabled(rules) or actor not in rules.get("crucible_drives", {})):
        raise ValueError("NPC XP requires XP-driven Crucible actor")
    fields = {"actor", "category", "accomplishment", "test" if category == "Challenge" else "fact"}
    if category == "Discovery":
        fields.add("element")
    accomplishment = request.get("accomplishment")
    if set(request) != fields or not isinstance(accomplishment, str) or not accomplishment.strip() or len(accomplishment) > 600 or any(ord(c) < 32 for c in accomplishment):
        raise ValueError("invalid adventure XP fields")
    ledger = state["dxd"].get("adventure_awards", []) if actor == "pc" else [e for e in state.get("crucible_xp", []) if e["npc"] == actor]
    if category == "Challenge":
        index = request["test"]
        tests = state["dxd"]["tests"]
        if actor != "pc" or type(index) is not int or not 1 <= index <= len(tests):
            raise ValueError("Challenge requires committed PC Test")
        if any(e.get("test") == index for e in state["dxd"].get("epistemic_shock", [])):
            raise ValueError("Epistemic Shock Test already accounted for")
        if not challenge_candidate(tests[index - 1], index, accounted_tests(state)):
            raise ValueError("Challenge requires distinct failed Test with Degree of Failure")
    else:
        fact = request["fact"]
        if not isinstance(fact, str) or not any(e["id"] == fact and actor in e["known_by"] for e in state.get("gm_facts", [])):
            raise ValueError("award requires committed actor-known fact")
        if category == "Discovery":
            if request["element"] not in ELEMENTS or any(e.get("category") == category and e.get("element") == request["element"] and e.get("session") == session(state) for e in ledger):
                raise ValueError("Discovery requires new element category this session")
        if any(e.get("fact") == fact for e in ledger):
            raise ValueError("duplicate accomplishment evidence; establish distinct contribution")
    entry = {**copy.deepcopy(request), "xp": VALUES[category], "at": state["time"], "turn": state["turn"], "session": session(state)}
    if actor == "pc":
        pc = state["dxd"]
        pc.setdefault("adventure_awards", []).append(entry)
        pc["xp"] = pc.get("xp", 0) + entry["xp"]
    else:
        entry.pop("actor")
        entry.update(npc=actor, assignments=[], significance="accomplishment")
        state.setdefault("crucible_xp", []).append(entry)


def player_projection(state):
    pc = state["dxd"]
    # No GM evidence ID or other actor's private rewards in the player surface.
    return {"total": pc.get("xp", 0), "awards": [{k: copy.deepcopy(e[k]) for k in ("category", "xp", "accomplishment", "at")} for e in pc.get("adventure_awards", [])]}


REVIEW_GUIDANCE = (
    "After a consequential resolution and before completing its Spotlight or Scene, review actual "
    "accomplishments and unresolved award opportunities. Goal, Heroism, Duty and Leadership are "
    "each 10 XP for distinct contributions during danger; Discovery is 10 once per element category "
    "per actual game session; Insight is 50 only after exceptional planning is executed. A noteworthy "
    "failed Test with DoF qualifies for Challenge 10 once per Test, not per miss or Degree. "
    "Use actor-known completed facts or actual Test receipts with the existing adventure_xp operation. "
    "The listed evidence is a review aid, not automatic eligibility: do not award intention, ordinary "
    "transactions, mere recaps, kills, or relabeled versions of one accomplishment. "
    "Review existing Emphasis and Drama through their own operations; allow legitimate zero awards. "
    "Resolve supported awards while establishment is available. Participation belongs to actual session "
    "end, not fictional time or Spotlight closure; other categories require separate authority. "
    "No fixed XP target or extra Test to manufacture eligibility."
)


def accounted_tests(state):
    pc = state["dxd"]
    return {e["test"] for e in pc.get("adventure_awards", []) + pc.get("epistemic_shock", [])
            if "test" in e}


def challenge_candidate(test, index, accounted):
    result = test["result"]
    return not result["passed"] and result.get("dof", 0) >= 1 and index not in accounted


def review(state, rules, *, limit=6):
    """Bounded, read-only GM evidence at actual resolution boundaries.

    Candidate means mechanically reviewable, not semantically earned.
    No pending review state, no award, no additional model call.
    """
    from age_runtime.mythos import pacing
    if not enabled(rules) or state.get("ending") or state.get("pending_morale"):
        return None
    pc = state["dxd"]
    focus = pacing.current(state) if "pacing" in state else None
    accounted = accounted_tests(state)
    pending = []
    for i, test in enumerate(pc["tests"], 1):
        if not challenge_candidate(test, i, accounted):
            continue
        row = {"test": i, "action": test["action"], "turn": test["turn"],
               "dof": test["result"]["dof"], "margin": test["result"]["margin"]}
        context = test.get("drama_context")
        if focus and context and context.get("spotlight") == focus["id"]:
            row["current_spotlight"] = True
        pending.append(row)
    # Recent first for immediate review, with oldest backlog retained so
    # a long Adventure does not permanently hide earlier unawarded Tests.
    if len(pending) > limit:
        recent = pending[-(limit - limit // 2):]
        selected = list(reversed(recent)) + pending[:limit // 2]
    else:
        selected = list(reversed(pending))
    used_facts = {e["fact"] for e in pc.get("adventure_awards", []) if "fact" in e}
    recent_facts = [
        {"id": f["id"], "turn": f["turn"], "description": f["description"][:160]}
        for f in state.get("gm_facts", [])
        if "pc" in f["known_by"] and f["id"] not in used_facts
    ][-limit:]
    discoveries = sorted({e["element"] for e in pc.get("adventure_awards", [])
                          if e["category"] == "Discovery" and e["session"] == session(state)})
    return {
        "guidance": REVIEW_GUIDANCE,
        "spotlight": focus["id"] if focus else None,
        "unaccounted_dof_tests": selected,
        "unaccounted_dof_count": len(pending),
        "recent_pc_known_uncredited_facts": recent_facts,
        "discovery_categories_credited_this_session": discoveries,
    }

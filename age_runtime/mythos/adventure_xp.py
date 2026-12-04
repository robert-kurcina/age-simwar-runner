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
        result = tests[index - 1]["result"]
        if result["passed"] or result.get("dof", 0) < 1 or any(e.get("test") == index for e in ledger):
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

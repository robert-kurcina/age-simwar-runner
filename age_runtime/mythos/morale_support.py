"""GM-reviewed companion contributions to an already eligible Morale Test.

Native authority: vault-sarnalen PR 216, merge 9352cd69c80e7e056228c7df575cd377ecb7059c,
Book VII Morale Bonuses and Book IV Leadership X / Rally Others.
The scenario names applicable sources; no passive aura or new Morale trigger.
"""


def validate(rules):
    for action in rules["actions"]:
        hazard = action.get("morale_success", {})
        if "support" not in hazard:
            continue
        support = hazard["support"]
        if (not isinstance(support, dict) or not support
                or set(support) - {"friend", "leader", "rally"}
                or any(not isinstance(nid, str) or nid not in rules["npcs"]
                       for nid in support.values())):
            raise ValueError("invalid reviewed Morale support")
        if "rally" in support:
            profile = rules["dxd"].get("character_profiles", {}).get(support["rally"], {})
            if not leadership(profile.get("proficiencies", {}).get("skills", {})):
                raise ValueError("Rally Others requires owned Leadership")


def leadership(skills):
    value = skills.get("Leadership", 0)
    level = value.get("level", 0) if isinstance(value, dict) else value
    return level if type(level) is int and level > 0 else 0


def gather(state, rules, hazard, npc_available):
    """Recheck actual presence at the Test boundary, not at action admission.

    Co-location is a conservative narrative proxy; the reviewed declaration
    establishes perceptibility, friendship/leadership and actual encouragement.
    Missing or unavailable sources contribute nothing. One person may qualify
    in both categories. Rally Others is a distinct fixed DM, not another die.
    """
    records = []
    for role, nid in sorted(hazard.get("support", {}).items()):
        npc = state["npcs"][nid]
        if (npc["location"] != state["location"]
                or not npc_available(state, rules, {"npc": nid, "location": state["location"]})
                or npc.get("morale", {}).get("fear", 0) >= 2):
            continue
        level = leadership(npc.get("skills", {}))
        if role == "rally" and not level:
            continue
        records.append({"role": role, "npc": nid, "dm": level if role == "rally" else 0,
                        "bonus": 0 if role == "rally" else 1})
    return records

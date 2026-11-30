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


# Narrow action-bound pilot. The manuscript does not settle the persistence
# of the lowered floor or the precise Index Minutes interpretation.
# Use the positive Index of the duration on the native R10 scale
# (Index 0 = 10 minutes). No floor relief persists beyond the interaction.
from random import Random
from age_runtime.core import dxd_conditions, dxd_morale
from age_runtime.core.dxd_character import SCALARS
from age_runtime.mythos import pacing


def support_level(skills, skill):
    value = skills.get(skill, 0)
    level = value.get("level", 0) if isinstance(value, dict) else value
    return level if type(level) is int and level > 0 else 0


def validate_recovery(rules):
    for action in rules["actions"]:
        if "ameliorative" not in action:
            continue
        spec = action["ameliorative"]
        if (not isinstance(spec, dict) or set(spec) != {"skill"}
                or spec["skill"] not in ("Leadership", "Discipline", "Banter", "Manners", "Wise")
                or action.get("npc") not in rules["npcs"]
                or not rules.get("activity") or not rules.get("npc_temporal")
                or action.get("activity") != "quiet" or action.get("repeatable")
                or "test" in action or action.get("morale_success")
                or pacing.duration(action) < 60):
            raise ValueError("invalid reviewed ameliorative activity")
        profile = rules["dxd"].get("character_profiles", {}).get(action["npc"], {})
        if not support_level(profile.get("proficiencies", {}).get("skills", {}), spec["skill"]):
            raise ValueError("ameliorative activity requires owned native Skill")


def apply_recovery(state, action):
    """One completed, welcomed, authored episode; never change intrinsic floor.

    The action itself is the explicit player acceptance; the authored NPC
    offer establishes willingness, not a blanket permission to touch.
    Duration-derived Stress relief is a provisional R10 interpretation.
    """
    spec = action["ameliorative"]
    npc = state["npcs"][action["npc"]]
    if not support_level(npc["skills"], spec["skill"]):
        raise ValueError("ameliorative Skill unavailable")
    seconds = action["local_seconds"]
    minutes = seconds / 60
    index = max(0, min(enumerate((10, *SCALARS)), key=lambda pair: (abs(pair[1]-minutes), -pair[0]))[0])
    pc = state["dxd"]
    concerns = pc["concerns"]
    before = dxd_conditions.degrees(concerns)["stress"]
    old = concerns["stress"]
    floor = concerns.get("min_stress", 0)
    roll = Random(f"{state['seed']}:ameliorative:{state['turn']}:{action['id']}").randint(1, 6)
    during_floor = max(0, floor - roll)
    during_stress = max(during_floor, old - index)
    # Restore the persistent floor at the end of this action. Never remove
    # a Trait, erase other floor contributions, or create new Weariness.
    concerns["stress"] = max(floor, during_stress)
    dxd_morale.calm(pc["morale"], stress_degrees_removed=before-dxd_conditions.degrees(concerns)["stress"])
    return {"source": action["npc"], "skill": spec["skill"], "seconds": seconds,
            "floor_relief_roll": roll, "temporary_floor": during_floor,
            "temporary_stress": during_stress, "stress_removed": old-concerns["stress"],
            "persistent_floor": floor, "duration_index": index}

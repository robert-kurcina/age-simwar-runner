"""Reviewed Book VIII unarmored hard-ground fall arithmetic (D2a).

GM establishes net height after mitigation and attention. No attack Test,
armor, soft surfaces, hit locations or tactical Delay implementation.
"""
from random import Random

from age_runtime.core import dxd, dxd_conditions, dxd_hitpoints, dxd_injury


def validate(pc, spec):
    if (not isinstance(spec, dict) or set(spec) not in ({"height_index", "attentive", "unarmored_hard_ground"},
                                 {"height_index", "attentive", "unarmored_hard_ground", "stun_alert_v1"})
            or ("stun_alert_v1" in spec and spec["stun_alert_v1"] is not True)
            or type(spec["height_index"]) is not int or not -9 <= spec["height_index"] <= 13
            or type(spec["attentive"]) is not bool or spec["unarmored_hard_ground"] is not True
            or pc.get("injury", {}).get("accounting") != "cumulative_v1"
            or not pc.get("hitpoints") or dxd_hitpoints.incapacitated(pc)):
        raise ValueError("fall requires cumulative Injury and reviewed unarmored hard-ground exposure")


def calculate(pc, spec, seed):
    """Compute one Damage die, then effective HP and resolved Injury.

    Half HP is half ORIGINAL capacity minus prior loss. The Book VII
    half-original-HP Injury is included once; positive FOR DM reduces total
    Injury once. The collision die is not an attack Damage Test base die.
    """
    validate(pc, spec)
    hp = pc["hitpoints"]
    index = spec["height_index"]
    effective = max(0, hp["current"] - (hp["capacity"] + 1) // 2) if spec["attentive"] else 0
    momentum = pc["attributes"]["SIZ"] + index if index > -9 else 0
    die = Random(seed).randint(1, 6) if index > -9 else None
    damage = max(0, die + momentum) if die is not None else 0
    absorbed = min(effective, damage)
    bonus_injury = int(2 * damage >= hp["capacity"])
    injury = max(0, damage - absorbed + bonus_injury - max(0, dxd.attribute_dm(pc["attributes"]["FOR"])))
    return {"height_index": index, "attentive": spec["attentive"], "momentum": momentum,
            "die": die, "damage": damage, "effective_hitpoints": effective,
            "hitpoint_loss": absorbed, "half_hp_injury": bonus_injury, "bodypoint_loss": injury,
            "delay_due": 1 + momentum // 3 if momentum >= 1 else 0,
            "stun_alert_due": momentum >= 1 and injury > 0 and absorbed == effective}


def apply(pc, spec, seed):
    result = calculate(pc, spec, seed)
    if result["hitpoint_loss"]:
        dxd_hitpoints.lose(pc["hitpoints"], result["hitpoint_loss"])
    if result["bodypoint_loss"]:
        dxd_injury.apply(pc["injury"], result["bodypoint_loss"])
        if 2 * result["bodypoint_loss"] >= pc["injury"]["capacity"]:
            dxd_conditions.add(pc["concerns"], weariness=1)
    # Reuse supported actual-zero-HP Stun authority; reduced effective HP is
    # not equivalent to exhausting the full pool. Explicitly flag that gap.
    if spec.get("stun_alert_v1"):
        # Two or more Delay imply zero effective HP after the impact.
        # Do not retroactively change Damage allocation or spend ordinary HP.
        result["stun_alert_due"] = bool(result["stun_alert_due"] or
                                        (result["delay_due"] >= 2 and result["bodypoint_loss"]))
        if result["stun_alert_due"] and not dxd_hitpoints.incapacitated(pc):
            pc["hitpoints"]["rest_seconds"] = 0
            if pc["hitpoints"].get("stun_pending"):
                result["stun_alert_already_pending"] = True
            else:
                result["stun_alert"] = dxd_hitpoints.stun_resistance(pc, f"{seed}:alert", effective_zero=True)
        return result
    if result["stun_alert_due"] and not dxd_hitpoints.incapacitated(pc):
        if pc["hitpoints"]["current"] == 0 and not pc["hitpoints"].get("stun_pending"):
            result["stun_alert"] = dxd_hitpoints.stun_resistance(pc, f"{seed}:alert")
        else:
            result["stun_alert_unresolved"] = True
    return result

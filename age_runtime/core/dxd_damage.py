"""Book VII ordinary confirmed-Hit Damage arithmetic, separate from combat authority.

Core 3f17748e5689634b347c22e1e72119128e7c8951, Book VII
SL_7105_amount_of_damage and SL_7119_hitpoints_bodypoints. Unopposed
Attacker Damage Test only. No hit, equipment, actor, expenditure, Injury
lifecycle, Morale, or initiative authority is established by these functions.
"""
from age_runtime.core import dxd


def effective_armor(armor_rating, impact, *, flex, energy):
    dxd._int(armor_rating, "Armor Rating", 0)
    dxd._int(impact, "Impact")
    if type(flex) is not bool or type(energy) is not bool:
        raise ValueError("explicit armor and Damage type required")
    if energy or not armor_rating:
        return 0
    return max(0, armor_rating - impact) if impact >= 0 or not flex else armor_rating


def unopposed(seed, *, rating_dice, rating_dm, armor_rating, impact,
              flex, energy, muscle_powered, str_dm,
              attacker_fixed=0, defender_fixed=0, extra_base=0,
              bonus=0, nonconcern_penalty=0, favor=0):
    """Calculate one ordinary Damage Test after a confirmed Hit.

    Inputs must be gathered from actual applicable sources, not guessed
    from an attack description. Rating dice and any extra Base dice are
    separate from the ordinary two. Extra Base/Bonus may include the
    reviewed Hit carry-overs and chosen DoS benefits. Favor eligibility,
    player consent and debit are caller responsibilities. No Concern
    penalty input; any other modifier must have explicit rule authority.
    Physical armor is bypassed by Energy; special resistance is not AR
    and must be resolved before invoking this ordinary helper.
    """
    for label, value in (("Rating dice", rating_dice), ("extra Base dice", extra_base),
                         ("Bonus dice", bonus), ("non-Concern Penalty dice", nonconcern_penalty),
                         ("Favor dice", favor)):
        dxd._int(value, label, 0)
    for label, value in (("Rating DM", rating_dm), ("STR DM", str_dm),
                         ("attacker fixed DM", attacker_fixed), ("defender fixed DM", defender_fixed)):
        dxd._int(value, label)
    if type(muscle_powered) is not bool:
        raise ValueError("explicit muscle-powered status required")
    ar = effective_armor(armor_rating, impact, flex=flex, energy=energy)
    base = 2 + rating_dice + extra_base
    strength = str_dm if muscle_powered else 0
    inputs = {"base": base, "favor": favor, "bonus": bonus,
              "penalty": nonconcern_penalty, "dm": rating_dm + strength + attacker_fixed,
              "tn": 7 + ar + defender_fixed}
    result = dxd.test(seed, **inputs)
    damage = max(0, result["margin"]) if result["passed"] else 0
    # _roll orders Base dice first, including Favor. Modifier dice do
    # not become Base dice when kept. Count raw Base sixes even if discarded.
    base_sixes = sum(n == 6 for n in result["active"]["dice"][:base + favor])
    carry = base_sixes if result["passed"] and ar == 0 else 0
    return {"inputs": inputs, "result": result, "effective_armor": ar,
            "strength_dm": strength, "damage": damage,
            "base_sixes": base_sixes, "carry_over_injury": carry}


def ordinary_allocation(*, damage, carry_over_injury, remaining_hp, for_dm):
    """Whole-body, conscious and undistracted defender; no Hit Locations.

    Uses remaining HP before the attack, not original capacity, and the
    minimum-three-Damage condition for extra Injury. Combine overflow,
    additional Injury and carry-overs before applying positive FOR once.
    Pure arithmetic: caller must separately resolve actual state,
    applicable Morale, temporary effects, and special Damage rules.
    """
    for label, value in (("Damage", damage), ("carry-over Injury", carry_over_injury),
                         ("remaining HP", remaining_hp)):
        dxd._int(value, label, 0)
    dxd._int(for_dm, "FOR DM")
    hp_loss = min(remaining_hp, damage)
    overflow = damage - hp_loss
    half_hp = int(damage >= 3 and 2 * damage >= remaining_hp)
    total = overflow + half_hp + carry_over_injury
    mitigation = min(total, max(0, for_dm))
    return {"damage": damage, "hitpoint_loss": hp_loss,
            "remaining_hitpoints": remaining_hp - hp_loss,
            "overflow_injury": overflow, "half_hp_injury": half_hp,
            "carry_over_injury": carry_over_injury,
            "for_reduction": mitigation, "bodypoint_loss": total - mitigation}

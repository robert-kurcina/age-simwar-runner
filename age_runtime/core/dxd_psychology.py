"""DXD Book IV Insane X and a bounded paired Psychology Disability.

Only Paranoid is mechanically supported here. Other Disabilities require
their own source-backed rules. This is fictional character state, not diagnosis.
"""
from age_runtime.core import dxd_conditions

# Reviewed Book IV Psychology Disability identities for the initial Fear! pilot.
# Other bracketed Traits are not implicitly Psychology Disabilities.
INTRINSIC_TYPES = {"Addict", "Emotional", "Bond", "Phobia", "Paranoid",
                   "Doubt", "Selfless", "Stubborn", "Coward", "Cautious",
                   "Reliance", "Solitary"}


def initialize_intrinsic(concerns, traits):
    """Opt-in initial floor, one point per distinct owned Psychology Trait."""
    from age_runtime.core.dxd_progression import level
    identities = []
    for name, value in traits.items():
        if name.startswith("[") and name.endswith("]"):
            kind = name[1:-1].split(" > ", 1)[0]
            if kind in INTRINSIC_TYPES:
                level(value)
                identities.append(name)
    concerns["intrinsic_psychology"] = sorted(identities)
    concerns["min_stress"] = len(identities)
    dxd_conditions.add(concerns, stress=max(0, concerns["min_stress"] - concerns["stress"]))


def refresh_intrinsic(concerns, traits):
    """Update only the intrinsic contribution; do not erase other floors."""
    if "intrinsic_psychology" not in concerns:
        return
    previous = len(concerns["intrinsic_psychology"])
    other = max(0, concerns["min_stress"] - previous)
    initialize_intrinsic(concerns, traits)
    concerns["min_stress"] += other
    dxd_conditions.add(concerns, stress=max(0, concerns["min_stress"] - concerns["stress"]))


def acquire(morale, concerns, *, revelation, understood, destabilized, disability, turn):
    if understood is not True or destabilized is not True:
        raise ValueError("cosmic acquisition requires comprehension and destabilization")
    if not isinstance(revelation, str) or not revelation.strip():
        raise ValueError("revelation required")
    if disability != "Paranoid":
        raise ValueError("unsupported paired Psychology Disability")
    if any(r["revelation"] == revelation for r in morale["revelations"]):
        raise ValueError("revelation already acquired")
    traits = morale.setdefault("psychology", {})
    level = traits.get(disability, 0)
    if level >= 3:
        raise ValueError("paired Disability limit reached")
    traits[disability] = level + 1
    morale["revelations"].append({"revelation": revelation, "disability": disability, "turn": turn})
    morale["fear"] = max(4, morale["fear"])
    # One minStress per Psychology Disability, not per level or Insane X.
    if "intrinsic_psychology" in concerns:
        # The same Paranoid Trait may already exist in the native sheet.
        if level == 0 and "[Paranoid]" not in concerns["intrinsic_psychology"]:
            concerns["min_stress"] += 1
    else:
        concerns["min_stress"] = len(traits)
    if concerns["stress"] < concerns["min_stress"]:
        dxd_conditions.add(concerns, stress=concerns["min_stress"] - concerns["stress"])

def effects(morale, context):
    """Paranoid: -XD first meeting regarding friendliness, -3X trusting others.
    Context is authored explicitly; never penalize every social Test.
    """
    level = morale.get("psychology", {}).get("Paranoid", 0)
    if context == "first_friendliness":
        return {"dm": 0, "penalty": level}
    if context == "trust_decision":
        return {"dm": -3 * level, "penalty": 0}
    if context is not None:
        raise ValueError("unknown Psychology context")
    return {"dm": 0, "penalty": 0}

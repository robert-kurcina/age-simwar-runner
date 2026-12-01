"""Bounded temporary magic overlays; no independent activation authority.

The reviewed Book VI Read Magic description grants temporary Blacktongue
literacy (4 + DoS + Excess Mana) and v-Magic DoS. The self/item Link,
zero-DoS duration and overlapping native v-Magic semantics need review before
activation. This module only models a successfully authorized, positive-DoS
effect supplied by a future resolver. It never changes base skills or traits.
"""
from copy import deepcopy
from datetime import datetime, timedelta
from age_runtime.core import dxd, dxd_progression


def read_magic_effect(*, at, dos, excess_mana=0):
    dxd._int(dos, "positive Read Magic DoS", 1)
    dxd._int(excess_mana, "Excess Mana", 0)
    start = datetime.fromisoformat(at)
    return {"spell": "Read Magic", "start": start.isoformat(),
            "expires": (start + timedelta(minutes=dos + excess_mana)).isoformat(),
            "skills": {"Read > Blacktongue": 4 + dos + excess_mana},
            "traits": {"v-Magic": dos}}


def active_effects(effects, at):
    now = datetime.fromisoformat(at)
    return deepcopy([e for e in effects
                     if datetime.fromisoformat(e["start"]) <= now < datetime.fromisoformat(e["expires"])
                     and e.get("shell", {}).get("current", 1) > 0])


def next_boundary(effects, cursor, boundary):
    return min([boundary] + [datetime.fromisoformat(e["expires"]) for e in effects
                            if e.get("shell", {}).get("current", 1) > 0
                            and cursor < datetime.fromisoformat(e["expires"]) < boundary])


def capability_overlay(skills, traits, effects, at):
    """Read-only capability floors; not a new native Test modifier authority.

    Pending source decision on stacking, an overlay must not weaken or add to
    an existing stronger capability. Do not apply this projection to Tests.
    """
    effective = {"skills": deepcopy(skills), "traits": deepcopy(traits)}
    for effect in active_effects(effects, at):
        for group in ("skills", "traits"):
            for key, value in effect[group].items():
                dxd._int(value, "temporary capability", 1)
                base = effective[group].get(key, 0)
                if not base or value > dxd_progression.level(base):
                    effective[group][key] = value
    return effective


def protection_shell(*, at, prayer_passed):
    """Baseline effect after a separately authorized successful Prayer Test.

    Book VI Protection: 10 Bodypoints, AR 10, Duration 10 minutes.
    No inferred Deity, Prayer, DoS allocation, another-target Link, Excess
    Mana or successful invocation. This is not a public action constructor.
    """
    if prayer_passed is not True:
        raise ValueError("Protection requires successful Prayer")
    start = datetime.fromisoformat(at)
    return {"spell": "Protection", "start": start.isoformat(),
            "expires": (start + timedelta(minutes=10)).isoformat(),
            "skills": {}, "traits": {},
            "shell": {"capacity": 10, "current": 10, "armor_rating": 10}}


def shell_damage(effect, *, at, resolved_bodypoint_damage):
    """Reduce a shell by already adjudicated Bodypoint Damage.

    Not a Damage Test, protection interception rule or overflow allocation.
    Report any excess separately for the caller's native adjudication.
    """
    dxd._int(resolved_bodypoint_damage, "resolved shell Bodypoint Damage", 0)
    if effect.get("spell") != "Protection" or not active_effects([effect], at):
        raise ValueError("active Protection shell required")
    shell = effect["shell"]
    current = dxd._int(shell["current"], "current shell Bodypoints", 1)
    capacity = dxd._int(shell["capacity"], "shell capacity", 1)
    if current > capacity:
        raise ValueError("shell exceeds capacity")
    loss = min(current, resolved_bodypoint_damage)
    after = deepcopy(effect)
    after["shell"]["current"] = current - loss
    return {"effect": after, "loss": loss, "excess": resolved_bodypoint_damage - loss,
            "dissipated": loss == current}


def float_effect(*, at):
    """Baseline self-Float effect after ordinary reviewed invocation."""
    start = datetime.fromisoformat(at)
    return {"spell": "Float", "start": start.isoformat(),
            "expires": (start + timedelta(seconds=60)).isoformat(),
            "skills": {}, "traits": {}, "movement": {"feet_per_turn": 10, "siz": 12}}

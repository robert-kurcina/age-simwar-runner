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
                     if datetime.fromisoformat(e["start"]) <= now < datetime.fromisoformat(e["expires"])])


def next_boundary(effects, cursor, boundary):
    return min([boundary] + [datetime.fromisoformat(e["expires"]) for e in effects
                            if cursor < datetime.fromisoformat(e["expires"]) < boundary])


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

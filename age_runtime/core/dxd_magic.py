"""Bounded native Sarna Len resource arithmetic, not casting authority.

Books III and VI (reviewed Book VI blob d0d3dc73e83f88a3af7f057329870dc5dc41d687).
Caller must establish connectivity, ownership, exhalation, VSE, time, effect
eligibility and all consequences before committing a magical use.
"""
from age_runtime.core import dxd, dxd_character


def initial_manapool(attributes, *, zucked=0):
    dxd.validate_attributes(attributes)
    dxd._int(zucked, "Zucked", 0)
    maximum = max(0, dxd_character.manapool_index(attributes["ZED"], attributes["SIZ"]) - zucked)
    return {"maximum": maximum, "current": maximum}


def _pool(pool):
    maximum = dxd._int(pool["maximum"], "capacity", 0)
    current = dxd._int(pool["current"], "current mana", 0)
    if current > maximum:
        raise ValueError("mana exceeds capacity")
    return current


def quote_use(living, connected_dead, *, living_cost, dead_costs=None,
              zedsurge=0, vse=False, can_exhale=True, living_only=False):
    """Pure quote for a new use; no activation, debit or automatic authority.

    Connected sources must already be reviewed by the caller. Nitcache,
    Cellburn execution, sustained effects and exceptional costs are excluded.
    """
    current = _pool(living)
    if any(type(x) is not bool for x in (vse, can_exhale, living_only)):
        raise ValueError("invalid activation conditions")
    dxd._int(living_cost, "living cost", 1)
    dxd._int(zedsurge, "Zedsurge", 0)
    dead_costs = {} if dead_costs is None else dead_costs
    dead = {key: _pool(value) for key, value in connected_dead.items()}
    if not can_exhale or living_cost > current:
        raise ValueError("living ignition or expenditure unavailable")
    if set(dead_costs) - set(dead):
        raise ValueError("unconnected mana source")
    for key, cost in dead_costs.items():
        dxd._int(cost, "dead cost", 0)
        if cost > dead[key]:
            raise ValueError("insufficient dead mana")
    if living_only and any(dead_costs.values()):
        raise ValueError("effect requires living mana")
    available = max([current, *dead.values()])
    total = living_cost + sum(dead_costs.values())
    if total > available:
        raise ValueError("use exceeds Available Mana Index")
    if living_cost > 1 and not vse:
        raise ValueError("additional personal living mana requires VSE")
    return {"available": available, "total": total, "fatigue": total,
            "cellburn": max(0, living_cost - 1 - zedsurge),
            "living_after": current - living_cost,
            "dead_after": {key: value - dead_costs.get(key, 0) for key, value in dead.items()},
            "execution_supported": False}


def recovery_quote(living, siz, before_seconds, after_seconds):
    """Newly completed ten-minute intervals of continuous non-use.

    Caller owns elapsed interval accounting and resets it on living mana use.
    """
    current = _pool(living)
    dxd._int(siz, "SIZ")
    dxd._int(before_seconds, "before seconds", 0)
    dxd._int(after_seconds, "after seconds", before_seconds)
    return min(living["maximum"], current + max(1, siz) *
               (after_seconds // 600 - before_seconds // 600))

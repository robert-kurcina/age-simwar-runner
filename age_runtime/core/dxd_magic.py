"""Bounded native Sarna Len resource arithmetic, not casting authority.

Books III and VI (reviewed Book VI blob d0d3dc73e83f88a3af7f057329870dc5dc41d687).
Caller must establish connectivity, ownership, exhalation, VSE, time, effect
eligibility and all consequences before committing a magical use.
"""
from copy import deepcopy
from age_runtime.core import dxd, dxd_character, dxd_conditions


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


def invoke_ordinary(living, connected_dead, concerns, rads, *, base_ap, spell_level,
                    flow, living_cost, dead_costs=None, zedsurge=0, vse=False,
                    can_exhale=True, reviewed_extra_cost=0, living_only=False):
    """Atomic candidate transition for reviewed ordinary invocation only.

    Inputs are authoritative snapshots supplied by a future session caller.
    No Cellburn, special Rad modifiers, held spells or effect resolution.
    AP/Delay returned as obligations, not a tactical clock or successful cast.
    The caller must validate spell ownership, applicable extra costs, actual
    AP/time, conditions, and authorization before adopting this result.
    """
    for label, value, minimum in (("base AP", base_ap, 0),
                                  ("Spell Level", spell_level, 1),
                                  ("Flow", flow, 0),
                                  ("reviewed extra cost", reviewed_extra_cost, 0),
                                  ("Rads", rads, 0)):
        dxd._int(value, label, minimum)
    if flow > min(base_ap, spell_level):
        raise ValueError("Flow exceeds ordinary substitution allowance")
    quote = quote_use(living, connected_dead, living_cost=living_cost,
                      dead_costs=dead_costs, zedsurge=zedsurge, vse=vse,
                      can_exhale=can_exhale, living_only=living_only)
    if quote["total"] != 1 + flow + reviewed_extra_cost:
        raise ValueError("payment differs from reviewed invocation cost")
    if quote["cellburn"]:
        raise ValueError("Cellburn execution not supported by ordinary invocation")
    # Work on copies; validation or concern errors never debit caller inputs.
    after_living = deepcopy(living)
    after_living["current"] = quote["living_after"]
    after_dead = deepcopy(connected_dead)
    for key, current in quote["dead_after"].items():
        after_dead[key]["current"] = current
    after_concerns = deepcopy(concerns)
    dxd_conditions.add(after_concerns, fatigue=quote["fatigue"])
    return {"living": after_living, "dead": after_dead,
            "concerns": after_concerns, "rads": rads + living_cost,
            "ap": base_ap - flow, "delay": base_ap - flow == 0,
            "payment": {"living": living_cost, "dead": dict(dead_costs or {}),
                        "total": quote["total"], "fatigue": quote["fatigue"],
                        "rads": living_cost, "cellburn": 0},
            "nonuse_seconds": 0, "effect_resolved": False}


def advance_nonuse(living, siz, nonuse_seconds, elapsed_seconds):
    """Pure transition for an actual uninterrupted period without living use."""
    dxd._int(nonuse_seconds, "non-use seconds", 0)
    dxd._int(elapsed_seconds, "elapsed seconds", 0)
    after = nonuse_seconds + elapsed_seconds
    pool = deepcopy(living)
    pool["current"] = recovery_quote(living, siz, nonuse_seconds, after)
    return {"living": pool, "nonuse_seconds": after}

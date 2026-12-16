"""Experimental referee helpers for the combined Harbor Compact trial.

Not a native action scheduler or an authority to commit world state.
Reconstruct from the experiment trace; never expose unopened cue IDs in briefs.
"""
from dataclasses import dataclass, field


def draw_wings(seed, pool, count):
    remaining = list(pool)
    if len(set(remaining)) != len(remaining) or not 0 <= count <= len(remaining):
        raise ValueError("invalid cue pool or count")
    result = []
    for _ in range(count):
        seed = (1664525 * seed + 1013904223) & 0xffffffff
        result.append(remaining.pop(seed % len(remaining)))
    return result


@dataclass
class Initiative:
    actors: tuple = ("meridian", "haven")
    balance: int = -2
    limit: int = 6
    tie: str = "meridian"
    used: dict = field(default_factory=dict)
    passed: set = field(default_factory=set)

    def __post_init__(self):
        if len(self.actors) != 2 or len(set(self.actors)) != 2 or self.tie not in self.actors:
            raise ValueError("two primary competitors required")
        if type(self.balance) is not int or type(self.limit) is not int or self.limit < 1 or abs(self.balance) > self.limit:
            raise ValueError("invalid initiative bounds")
        self.used = {actor: set() for actor in self.actors}

    def available(self, actor):
        return {"negotiating", "operations"} - self.used[actor]

    def priority(self):
        preferred = self.actors[0] if self.balance > 0 else self.actors[1] if self.balance < 0 else self.tie
        other = self.actors[1] if preferred == self.actors[0] else self.actors[0]
        for actor in (preferred, other):
            if actor not in self.passed and self.available(actor):
                return actor
        return None

    def spend(self, actor, leads):
        leads = tuple(leads)
        if actor != self.priority() or actor is None:
            raise ValueError("actor lacks initiative")
        if not leads or len(set(leads)) != len(leads) or not set(leads) <= self.available(actor):
            raise ValueError("unavailable management capacity")
        before = self.balance
        cost = 1 + len(leads)
        # Saturation limits accumulated scheduling advantage, not material power.
        # Cost is paid even for a failed undertaking; never grants extra leads.
        after = before + (-cost if actor == self.actors[0] else cost)
        self.balance = max(-self.limit, min(self.limit, after))
        self.used[actor].update(leads)
        return {"actor": actor, "leads": list(leads), "cost": cost, "before": before, "after": self.balance}

    def pass_turn(self, actor):
        if actor is None or actor != self.priority():
            raise ValueError("actor lacks initiative")
        self.passed.add(actor)

    def next_week(self, occupied=None):
        # A continuing undertaking still occupies the relevant lead.
        occupied = occupied or {}
        if set(occupied) - set(self.actors) or any(not set(v) <= {"negotiating", "operations"} for v in occupied.values()):
            raise ValueError("invalid continuing occupancy")
        self.used = {actor: set(occupied.get(actor, ())) for actor in self.actors}
        self.passed.clear()


def visible_basis(observation, basis):
    """Reject missing evidence identifiers; semantic interpretation remains GM work."""
    if not basis or not isinstance(basis, (tuple, list)) or any(not isinstance(v, str) for v in basis):
        raise ValueError("a material option requires scoped evidence")
    known = set(observation.get("established_context", {}))
    if not set(basis) <= known:
        raise ValueError("option cites unavailable fact")
    return True


def opening_for_trial(opening, replacements):
    from copy import deepcopy
    result = deepcopy(opening)
    details = result["details"]
    ids = {d["id"] for d in details}
    if set(replacements) - ids:
        raise ValueError("unknown opening replacement")
    for d in details:
        if d["id"] in replacements:
            d["description"] = replacements[d["id"]]
        if not 0 < len(d["description"]) <= 400:
            raise ValueError("invalid description length")
    return result

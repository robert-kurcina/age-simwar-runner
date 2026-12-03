"""AGE automatic Inspiration policy for bounded DXD Tests."""
from fractions import Fraction
from math import comb
from age_runtime.core import dxd

def probability(*, tn=7, dm=0, base=2, bonus=0, penalty=0, favor=0,
                narrative=False, adversity=0, adversity_dice=0, npc_dm=0,
                npc_extra_base=0, npc_bonus=0, npc_penalty=0):
    """Exact distribution via face-count DP, not exponential roll enumeration."""
    count, net = dxd._pool(base, bonus, penalty, favor)
    if narrative:
        tn += adversity + 3 * adversity_dice + dxd.narrative_npc_dm(
            fixed=npc_dm, extra_base=npc_extra_base, bonus=npc_bonus, penalty=npc_penalty)
    n = count + abs(net)
    target = tn - dm
    if target <= count:
        return Fraction(1)
    if target > 6 * count:
        return Fraction(0)
    faces = range(6, 0, -1) if net > 0 else range(1, 7)
    states = {(0, 0): 1}
    for face in faces:
        next_states = {}
        for (used, score), ways in states.items():
            for k in range(n - used + 1):
                key = (used + k, score + face * min(k, max(0, count - used)))
                next_states[key] = next_states.get(key, 0) + ways * comb(n - used, k)
        states = next_states
    return Fraction(sum(ways for (used, score), ways in states.items()
                        if used == n and score >= target), 6 ** n)

def eligible(chance, *, turn, last_turn, consequence, maximum, extra_base):
    if consequence not in ("routine", "meaningful", "irreversible"):
        raise ValueError("unknown consequence class")
    return (consequence != "routine"
            and (last_turn is None or turn - last_turn >= 3)
            and extra_base < maximum
            and (chance <= Fraction(33, 100)
                 or consequence == "irreversible" and chance <= Fraction(67, 100)))

def applicable_dm(entries, tags):
    return min(3, sum(1 for entry in entries if entry["tag"] in tags))

def opposed_probability(**args):
    """Exact opposed probability, including native dice cancellation and ties."""
    ac, an = dxd._pool(2 + dxd._int(args.get("active_drama", 0), "Drama dice", 0), args.get("active_bonus", 0), args.get("active_penalty", 0), args.get("active_favor", 0))
    tc, tn = dxd._pool(2, args.get("target_bonus", 0), args.get("target_penalty", 0), args.get("target_favor", 0))
    ac, an, tc, tn = dxd._flatten_opposed(ac, an, tc, tn, flatten=args.get("flatten", True))
    active_raw, target_raw = args["active_raw"], args["target_raw"]
    active_dm = dxd.attribute_dm(active_raw) + args.get("active_dm", 0)
    target_dm = dxd.attribute_dm(target_raw) + args.get("target_dm", 0)
    wins_tie = dxd.active_wins_tie(active_raw=active_raw, target_raw=target_raw,
                                   active_is_pc=args.get("active_is_pc", False),
                                   target_is_pc=args.get("target_is_pc", False),
                                   active_player_controlled=args.get("active_player_controlled"),
                                   target_player_controlled=args.get("target_player_controlled"))
    chance = Fraction(0)
    for score in range(tc + target_dm, 6 * tc + target_dm + 1):
        pool = {"base": tc, "dm": target_dm, "bonus": max(0, tn), "penalty": max(0, -tn)}
        mass = probability(tn=score, **pool) - probability(tn=score + 1, **pool)
        chance += mass * probability(tn=score + int(not wins_tie), base=ac,
                                    dm=active_dm, bonus=max(0, an), penalty=max(0, -an))
    return chance

"""Current-location adjudication validity, using existing flags and history.

A reviewed scenario may distinguish persistent knowledge from contextual
rulings that cease to be current after movement or an authored world change.
No computed geometry or extra mutable ledger.
"""
def validate(rules):
    cfg = rules.get("contextual_flags", {})
    if not isinstance(cfg, dict) or set(cfg) - set(rules["locations"]):
        raise ValueError("invalid contextual flag locations")
    seen = set()
    for loc, flags in cfg.items():
        if (not isinstance(flags, list) or not flags or any(not isinstance(f, str) or not f for f in flags)
                or len(set(flags)) != len(flags) or seen.intersection(flags)):
            raise ValueError("invalid contextual flags")
        seen.update(flags)
    for event in rules.get("events", []):
        if "invalidate_context" in event:
            locs = event["invalidate_context"]
            if not isinstance(locs, list) or not locs or set(locs) - set(cfg):
                raise ValueError("invalid context invalidation")


def invalidate(state, rules, location):
    flags = rules.get("contextual_flags", {}).get(location, [])
    if flags:
        state["flags"][:] = [f for f in state["flags"] if f not in flags]


def relocate(state, rules, location):
    if location != state["location"]:
        invalidate(state, rules, state["location"])
        state["location"] = location

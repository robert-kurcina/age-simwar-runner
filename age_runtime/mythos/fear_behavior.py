"""Opt-in narrative-scale native Fear constraints; no invented movement or harm."""
from datetime import datetime
from age_runtime.mythos import spatial


def validate(rules):
    cfg = rules.get("compulsory_fear")
    if cfg is None:
        return
    if (not isinstance(cfg, dict) or not {"safety"} <= set(cfg) or set(cfg) - {"safety", "nervous_all_tests"}
            or ("nervous_all_tests" in cfg and cfg["nervous_all_tests"] is not True)
            or not rules.get("spatial") or not rules.get("activity")
            or not isinstance(cfg["safety"], dict) or not cfg["safety"]):
        raise ValueError("compulsory Fear requires reviewed spatial Safety and activity")
    for node, spec in cfg["safety"].items():
        if (node not in rules["spatial"]["nodes"] or not isinstance(spec, dict)
                or set(spec) - {"requires_flags", "excludes_flags"}
                or any(not isinstance(v, list) or any(not isinstance(f, str) or not f for f in v)
                       for v in spec.values())):
            raise ValueError("invalid Fear Safety declaration")


def safe(state, rules, location=None):
    cfg = rules.get("compulsory_fear", {}).get("safety", {})
    spec = cfg.get(location or state["location"])
    return (spec is not None and all(f in state["flags"] for f in spec.get("requires_flags", []))
            and not any(f in state["flags"] for f in spec.get("excludes_flags", [])))


def constrained(state, rules):
    return bool(rules.get("compulsory_fear") and state["dxd"]["morale"]["fear"] >= 2
                and not safe(state, rules))


def retreat_routes(state, rules):
    if not constrained(state, rules):
        return []
    remaining = (datetime.fromisoformat(rules["end"]) - datetime.fromisoformat(state["time"])).total_seconds()
    return [trip for trip in spatial.reachable(rules["spatial"], state)
            if safe(state, rules, trip["destination"]) and trip["seconds"] <= remaining]


def restrict(state, rules, candidates):
    if not constrained(state, rules):
        return candidates
    permitted = {"move:" + t["destination"] for t in retreat_routes(state, rules)}
    if permitted:
        return [dict(a, label="Withdraw to " + a["location"]) for a in candidates if a["id"] in permitted]
    # No reachable Safety: advance a bounded interval, without recovery, injury
    # or a fabricated escape. Independent Events may open a real route.
    seconds = min(60, int((datetime.fromisoformat(rules["end"]) - datetime.fromisoformat(state["time"])).total_seconds()))
    loc = state["location"]
    return [{"id": "fear:await_safety", "label": "Await an opportunity to reach Safety",
             "location": loc, "duration_seconds": seconds, "local_seconds": seconds,
             "interval_seconds": 60, "activity": "active", "repeatable": True,
             "route": {"nodes": [loc], "seconds": 0, "minutes": 0, "terrain": []}}] if seconds > 0 else []


def projection(state, rules):
    if not rules.get("compulsory_fear"):
        return None
    return {"tokens": state["dxd"]["morale"]["fear"], "at_safety": safe(state, rules),
            "withdrawal_required": constrained(state, rules),
            "reachable_safety": [r["destination"] for r in retreat_routes(state, rules)]}


def calm_at_safety(state, rules):
    if rules.get("compulsory_fear") and safe(state, rules):
        state["dxd"]["morale"]["fear"] = 0

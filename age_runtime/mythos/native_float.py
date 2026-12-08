"""Bounded self-Float crossing over a reviewed, safely landable route.

Book VI Float: 2 AP, Level 1, self without Link, 60 seconds, SIZ 12
10 feet per 10-second Turn. Pilot intentionally covers SIZ 12 only.
No free flight, arbitrary relocation, other target or midair state.
"""
from datetime import datetime, timedelta
from age_runtime.core import dxd_magic, dxd_magic_effects, dxd_hitpoints
from age_runtime.mythos import fear_behavior


def validate(rules):
    if "native_float" not in rules:
        return
    cfg = rules["native_float"]
    if (rules.get("native_magic") is not True or not rules.get("spatial")
            or not isinstance(cfg, dict) or set(cfg) != {"invocation_seconds", "routes"}
            or type(cfg["invocation_seconds"]) is not int or not 1 <= cfg["invocation_seconds"] <= 10
            or not isinstance(cfg["routes"], dict) or not cfg["routes"]):
        raise ValueError("invalid reviewed Float configuration")
    nodes = rules["spatial"]["nodes"]
    for key, route in cfg["routes"].items():
        if (not isinstance(key, str) or not key or not isinstance(route, dict)
                or set(route) != {"from", "to", "feet", "requires_flags", "excludes_flags"}
                or route["from"] not in nodes or route["to"] not in nodes
                or route["from"] == route["to"] or type(route["feet"]) is not int
                or not 1 <= route["feet"] <= 60
                or any(not isinstance(route[k], list) or any(not isinstance(f, str) or not f for f in route[k])
                       for k in ("requires_flags", "excludes_flags"))
                or not route["requires_flags"]):
            raise ValueError("invalid bounded Float route")
        # Source review must establish clearance and safe landing throughout
        # the entire path, including safe abort back to the origin anchor.


def supports_spell(rules, spell):
    """Reviewed profile support, not current eligibility or target knowledge."""
    return (bool(rules.get("native_float", {}).get("routes"))
            and isinstance(spell, dict) and spell.get("name") == "Float"
            and spell.get("level") == 1 and spell.get("ap") == 2)


def available(state, rules, key):
    cfg = rules.get("native_float", {})
    pc = state["dxd"]
    route = cfg.get("routes", {}).get(key) if isinstance(key, str) else None
    if (not route or state["ending"] or state.get("pending_morale")
            or dxd_hitpoints.incapacitated(pc) or fear_behavior.constrained(state, rules)
            or pc.get("activity", {}).get("status") != "awake"
            or pc["attributes"]["SIZ"] != 12
            or pc.get("magic", {}).get("living", {}).get("current", 0) < 1
            or route["from"] != state["location"]
            or not route_open(state, route)):
        return False
    spells = state.get("character_profiles", {}).get("pc", {}).get("utilities", {}).get("spells", [])
    return (any(supports_spell(rules, s) for s in spells)
            and not any(e["spell"] == "Float" for e in dxd_magic_effects.active_effects(
                pc["magic"].get("effects", []), state["time"]))
            and datetime.fromisoformat(state["time"]) + timedelta(
                seconds=cfg["invocation_seconds"] + route["feet"]) <= datetime.fromisoformat(rules["end"]))


def route_open(state, route):
    return (all(f in state["flags"] for f in route["requires_flags"])
            and not any(f in state["flags"] for f in route["excludes_flags"]))


def execute(state, rules, request, advance):
    if (not isinstance(request, dict) or set(request) != {"kind", "route"}
            or request["kind"] != "float_crossing" or not available(state, rules, request["route"])):
        raise ValueError("Float crossing unavailable")
    cfg = rules["native_float"]
    route = cfg["routes"][request["route"]]
    pc = state["dxd"]
    magic = pc["magic"]
    paid = dxd_magic.invoke_ordinary(magic["living"], {}, pc["concerns"], magic["rads"],
                                     base_ap=2, spell_level=1, flow=0, living_cost=1)
    magic.update(living=paid["living"], rads=paid["rads"], nonuse_seconds=0)
    pc["concerns"] = paid["concerns"]
    started = state["time"]
    reason = advance(state, rules, cfg["invocation_seconds"], "active", interruptible=True)
    departure = state["time"]
    effect = None
    if not reason:
        effect = dxd_magic_effects.float_effect(at=departure)
        magic.setdefault("effects", []).append(effect)
        if route_open(state, route):
            reason = advance(state, rules, route["feet"], "travel", interruptible=True,
                             travel_exclusions=route["excludes_flags"])
        else:
            reason = "route_closed"
    completed = not reason and route_open(state, route) and state["location"] == route["from"]
    if completed:
        from age_runtime.mythos import contextual_flags
        contextual_flags.relocate(state, rules, route["to"])
        state["transitions"].append({"turn": state["turn"], "start": departure,
            "arrival": state["time"], "nodes": [route["from"], route["to"]],
            "seconds": route["feet"], "minutes": route["feet"] / 60, "terrain": ["Float"]})
    # The authored pilot only admits paths with a safe origin abort;
    # no assertion of arbitrary midair survival or automatic safe landing.
    # End the effect early on landing/abort; no reuse without new support.
    if effect is not None:
        effect["expires"] = state["time"]
    entry = {"spell": "Float", "route": request["route"], "started": started,
             "at": state["time"], "payment": paid["payment"], "completed": bool(completed)}
    if not completed:
        entry["interruption"] = reason or "route_closed"
    magic.setdefault("uses", []).append(entry)
    return entry

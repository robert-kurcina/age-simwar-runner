"""Bounded Dispel Magic against a reviewed ordinary environmental Spell.

Book VI 5771–5811: 3 AP, Level 1, ZED OR, no casting Test. The pilot
matches original target mana plus level surcharge, including ignition.
No sustained effects, Interrupt, enchantments, unknown cost or Flow.
Source-authored flags establish actual detection, range and access.
"""
from copy import deepcopy
from datetime import datetime, timedelta
from age_runtime.core import dxd_magic, dxd_magic_effects, dxd_hitpoints
from age_runtime.mythos import fear_behavior


def validate(rules):
    if "native_dispel" not in rules:
        return
    cfg = rules["native_dispel"]
    if (rules.get("native_magic") is not True or not isinstance(cfg, dict)
            or set(cfg) != {"invocation_seconds", "targets"}
            or type(cfg["invocation_seconds"]) is not int or not 1 <= cfg["invocation_seconds"] <= 10
            or not isinstance(cfg["targets"], dict) or not cfg["targets"]):
        raise ValueError("invalid reviewed Dispel configuration")
    for key, spec in cfg["targets"].items():
        if (not isinstance(key, str) or not key or not isinstance(spec, dict)
                or set(spec) != {"location", "spell", "level", "mana", "start", "expires", "requires_flags", "excludes_flags", "removed_flag"}
                or spec["location"] not in rules["locations"]
                or any(not isinstance(spec[k], str) or not spec[k] for k in ("spell", "removed_flag"))
                or any(not isinstance(spec[k], list) or any(not isinstance(f, str) or not f for f in spec[k])
                       for k in ("requires_flags", "excludes_flags"))
                or not spec["requires_flags"]
                or spec["removed_flag"] in spec["requires_flags"]
                or datetime.fromisoformat(spec["start"]) >= datetime.fromisoformat(spec["expires"])):
            raise ValueError("invalid reviewed Dispel target")
        dxd_magic_effects.dispel_quote(target_level=spec["level"], target_mana=spec["mana"])


def target_effect(state, spec):
    return {"spell": spec["spell"], "level": spec["level"], "mana": spec["mana"],
            "start": spec["start"], "expires": spec["expires"],
            "skills": {}, "traits": {}}


def target_open(state, spec):
    return (state["location"] == spec["location"]
            and spec["removed_flag"] not in state["flags"]
            and all(f in state["flags"] for f in spec["requires_flags"])
            and not any(f in state["flags"] for f in spec["excludes_flags"])
            and bool(dxd_magic_effects.active_effects([target_effect(state, spec)], state["time"])))


def available(state, rules, key):
    pc = state["dxd"]
    cfg = rules.get("native_dispel", {})
    spec = cfg.get("targets", {}).get(key) if isinstance(key, str) else None
    if (not spec or state["ending"] or state.get("pending_morale")
            or dxd_hitpoints.incapacitated(pc) or fear_behavior.constrained(state, rules)
            or pc.get("activity", {}).get("status") != "awake"
            or not target_open(state, spec)):
        return False
    spells = state.get("character_profiles", {}).get("pc", {}).get("utilities", {}).get("spells", [])
    if not any(isinstance(s, dict) and s.get("name") == "Dispel Magic"
               and s.get("level") == 1 and s.get("ap") == 3 for s in spells):
        return False
    # Pilot: ordinary personal Living Mana, no Cellburn, no external stores.
    # VSE and Zedsurge are reviewed for this exact authored ordinary action.
    quote = dxd_magic_effects.dispel_quote(target_level=spec["level"], target_mana=spec["mana"])
    total = quote["total"]
    # Limit pilot to 2 mana; a reviewed VSE and one Zedsurge suffice.
    return (total == 2 and pc.get("magic", {}).get("living", {}).get("current", 0) >= total
            and type(pc.get("traits", {}).get("v-Zedsurge")) is int and pc["traits"]["v-Zedsurge"] >= 1
            and datetime.fromisoformat(state["time"]) + timedelta(seconds=cfg["invocation_seconds"]) <
                datetime.fromisoformat(spec["expires"])
            and datetime.fromisoformat(state["time"]) + timedelta(seconds=cfg["invocation_seconds"]) <=
                datetime.fromisoformat(rules["end"]))


def execute(state, rules, request, advance):
    if (not isinstance(request, dict) or set(request) != {"kind", "target"}
            or request["kind"] != "dispel_magic" or not available(state, rules, request["target"])):
        raise ValueError("Dispel unavailable")
    cfg = rules["native_dispel"]
    spec = cfg["targets"][request["target"]]
    pc = state["dxd"]
    magic = pc["magic"]
    total = dxd_magic_effects.dispel_quote(target_level=spec["level"], target_mana=spec["mana"])["total"]
    paid = dxd_magic.invoke_ordinary(magic["living"], {}, pc["concerns"], magic["rads"],
                                     base_ap=3, spell_level=1, flow=0, living_cost=total,
                                     reviewed_extra_cost=total - 1, zedsurge=pc["traits"]["v-Zedsurge"], vse=True)
    magic.update(living=paid["living"], rads=paid["rads"], nonuse_seconds=0)
    pc["concerns"] = paid["concerns"]
    started = state["time"]
    reason = advance(state, rules, cfg["invocation_seconds"], "active", interruptible=True)
    completed = not reason and target_open(state, spec)
    entry = {"spell": "Dispel Magic", "target": request["target"], "started": started,
             "at": state["time"], "payment": paid["payment"], "completed": bool(completed)}
    if completed:
        entry["removed"] = dxd_magic_effects.dispel_effect(target_effect(state, spec),
                                                           at=state["time"], payment=total)
        state["flags"].append(spec["removed_flag"])
    else:
        entry["interruption"] = reason or "target_unavailable"
    magic.setdefault("uses", []).append(entry)
    return entry

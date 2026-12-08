"""Reviewed bounded Identify pilot; no generic spell or arbitrary discovery authority.

Book VI Identify (blob d0d3dc73e83f88a3af7f057329870dc5dc41d687,
lines 6719–6748): Touch, held small nonliving object, 2 AP, Delay 10 s,
no Prayer/Link/Weave/Sanity Test. Ordinary ignition only.
"""
from copy import deepcopy
from datetime import datetime
from age_runtime.core import dxd_magic, dxd_hitpoints
from age_runtime.mythos import establishment, object_actions, fear_behavior


def validate(rules):
    if "native_identify" not in rules:
        return
    cfg = rules["native_identify"]
    if (rules.get("native_magic") is not True or not rules.get("narrative_establishment")
            or not rules.get("narrative_custody") or not rules.get("consequential_objects")
            or not isinstance(cfg, dict) or set(cfg) != {"invocation_seconds", "objects"}
            or type(cfg["invocation_seconds"]) is not int
            or not 1 <= cfg["invocation_seconds"] <= 10
            or not isinstance(cfg["objects"], dict) or not cfg["objects"]):
        raise ValueError("invalid reviewed Identify configuration")
    for oid, facts in cfg["objects"].items():
        if (not isinstance(oid, str) or not oid or not isinstance(facts, dict)
                or not facts or set(facts) - {"composition", "imbuements", "charges", "stored_dead_mana", "rads"}
                or any(type(v) not in (str, int) or (type(v) is int and v < 0)
                       or (type(v) is str and not v.strip()) for v in facts.values())):
            raise ValueError("invalid reviewed Identify facts")


def supports_spell(rules, spell):
    """Reviewed profile support, not current eligibility or target knowledge."""
    return (bool(rules.get("native_identify", {}).get("objects"))
            and isinstance(spell, dict) and spell.get("name") == "Identify"
            and spell.get("level") == 1 and spell.get("ap") == 2)


def eligible(state, rules, oid):
    pc = state["dxd"]
    cfg = rules.get("native_identify", {})
    if (not isinstance(oid, str) or oid not in cfg.get("objects", {})
            or state["ending"] or state.get("pending_morale")
            or dxd_hitpoints.incapacitated(pc) or fear_behavior.constrained(state, rules)
            or pc.get("activity", {}).get("status") != "awake"
            or pc.get("magic", {}).get("living", {}).get("current", 0) < 1):
        return False
    profile = state.get("character_profiles", {}).get("pc", {})
    spells = profile.get("utilities", {}).get("spells", [])
    if not any(supports_spell(rules, s) for s in spells):
        return False
    entity = establishment.local_entities(state).get(oid)
    return bool(entity and entity["kind"] == "object"
                and entity.get("custodian") == "pc"
                and object_actions.usable(entity)
                and not any(x["object"] == oid for x in pc["magic"].get("identifications", []))
                and (datetime.fromisoformat(rules["end"]) - datetime.fromisoformat(state["time"])).total_seconds()
                    >= cfg["invocation_seconds"] + 10)


def execute(state, rules, request, advance):
    if (not isinstance(request, dict) or set(request) != {"kind", "object"}
            or request["kind"] != "identify_magic" or not eligible(state, rules, request["object"])):
        raise ValueError("Identify unavailable")
    oid = request["object"]
    pc = state["dxd"]
    magic = pc["magic"]
    # This deliberately narrow pilot has no Flow, VSE, Radsoak, held spell,
    # underwater, silence or respiratory impairment support. Reviewed trial
    # must establish ordinary breathing and hands-on manipulation.
    result = dxd_magic.invoke_ordinary(magic["living"], {}, pc["concerns"], magic["rads"],
                                       base_ap=2, spell_level=1, flow=0, living_cost=1)
    magic["living"] = result["living"]
    magic["rads"] = result["rads"]
    magic["nonuse_seconds"] = 0
    pc["concerns"] = result["concerns"]
    started = state["time"]
    reason = advance(state, rules, rules["native_identify"]["invocation_seconds"] + 10,
                     "active", interruptible=True)
    entity = establishment.local_entities(state).get(oid)
    complete = not reason and entity and entity.get("custodian") == "pc" and object_actions.usable(entity)
    entry = {"object": oid, "started": started, "at": state["time"],
             "payment": result["payment"], "completed": bool(complete)}
    if complete:
        entry["facts"] = deepcopy(rules["native_identify"]["objects"][oid])
        from age_runtime.mythos import native_items
        current = native_items.charges(state, oid)
        if current is not None:
            entry["facts"]["charges"] = current
    else:
        entry["interruption"] = reason or "target_unavailable"
    magic.setdefault("uses", []).append(entry)
    if complete:
        magic.setdefault("identifications", []).append({"object": oid, "at": state["time"],
                                                       "facts": deepcopy(entry["facts"])})
    # No success claim in narrative until completed; payment remains spent.
    return entry


def public_projection(state):
    return deepcopy(state["dxd"]["magic"].get("identifications", []))

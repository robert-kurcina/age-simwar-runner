"""Reviewed portable Radiance pilot using existing custody and magic history.
One authored charged item, not a general enchantment builder or light simulator.
"""
from copy import deepcopy
from datetime import datetime, timedelta
from age_runtime.core import dxd_magic, dxd_hitpoints
from age_runtime.mythos import fear_behavior


def validate(rules):
    items = rules.get("native_items", {})
    actions = {a["id"]: a for a in rules["actions"]}
    if items and (rules.get("native_magic") is not True or not rules.get("narrative_custody")
                  or not rules.get("narrative_establishment") or not rules.get("consequential_objects")):
        raise ValueError("native items require reviewed magic and custody")
    for oid, spec in items.items():
        if (not oid.startswith("inc:") or spec["owner"] not in rules["npcs"]
                or spec["location"] not in rules["locations"]
                or spec["charges"] != 1 or spec["duration_seconds"] != 60
                or actions[spec["reveal_action"]]["location"] != spec["location"]
                or spec["permission_flag"] not in actions[spec["reveal_action"]].get("requires_flags", [])
                or actions[spec["grant_action"]].get("npc") != spec["owner"]
                or actions[spec["grant_action"]].get("repeatable")
                or oid not in rules.get("native_identify", {}).get("objects", {})):
            raise ValueError("invalid reviewed Radiance item")


def complete(state, rules, action):
    for oid, spec in rules.get("native_items", {}).items():
        if action == spec["reveal_action"]:
            if any(e["id"] == oid for e in state["established_details"]):
                raise ValueError("reviewed object already revealed")
            state["established_details"].append({
                "id": oid, "kind": "object", "label": spec["label"],
                "description": spec["description"], "basis": "reviewed source discovery",
                "location": state["location"], "turn": state["turn"], "at": state["time"],
                "source": "authored", "properties": {}, "custodian": spec["owner"]})
            state["dxd"]["magic"].setdefault("items", {})[oid] = {
                "owner": spec["owner"], "charges": spec["charges"]}
        elif action == spec["grant_action"]:
            item = state["dxd"]["magic"].get("items", {}).get(oid)
            if not item or item["owner"] != spec["owner"]:
                raise ValueError("reviewed item grant unavailable")
            item["owner"] = "pc"


def transfer_allowed(state, rules, oid, old, new):
    spec = rules.get("native_items", {}).get(oid)
    if not spec:
        return True
    item = state["dxd"]["magic"].get("items", {}).get(oid)
    if not item:
        return False
    # A loan for examination is not an acquisition; no other transfer pilot.
    if old == spec["owner"] and new == "pc":
        return spec["permission_flag"] in state["flags"]
    return old == "pc" and new == spec["owner"]


def end_carried_effect(state, oid):
    """End the bounded carried-light pilot when custody or integrity changes."""
    from age_runtime.core import dxd_magic_effects
    magic = state["dxd"].get("magic", {})
    for effect in magic.get("effects", []):
        if effect.get("item") == oid and dxd_magic_effects.active_effects([effect], state["time"]):
            effect["expires"] = state["time"]
            effect["termination"] = "custody_or_integrity_changed"


def charges(state, oid):
    return state["dxd"]["magic"].get("items", {}).get(oid, {}).get("charges")


def project(state, entities):
    magic = state["dxd"]["magic"]
    known = {e["object"] for e in magic.get("identifications", [])}
    return [{"id": oid, "name": entities[oid]["label"], "ownership": item["owner"],
             "custody": "pc", "identified": oid in known,
             **({"charges": item["charges"], "activation": "Radiance 1",
                 "activation_available": item["owner"] == "pc" and item["charges"] > 0} if oid in known else {})}
            for oid, item in magic.get("items", {}).items()
            if oid in entities and entities[oid].get("custodian") == "pc"
            and entities[oid].get("lifecycle", "intact") == "intact"]


def available(state, rules, oid, entities):
    pc = state["dxd"]
    magic = pc.get("magic", {})
    spec = rules.get("native_items", {}).get(oid) if isinstance(oid, str) else None
    item = magic.get("items", {}).get(oid) if spec else None
    obj = entities(state).get(oid) if spec else None
    return not (not item or item["owner"] != "pc" or item["charges"] != 1
            or not obj or obj.get("custodian") != "pc" or obj.get("lifecycle", "intact") != "intact"
            or not any(e["object"] == oid for e in magic.get("identifications", []))
            or magic.get("living", {}).get("current", 0) < 1
            or state["ending"] or state.get("pending_morale") or dxd_hitpoints.incapacitated(pc)
            or fear_behavior.constrained(state, rules) or pc.get("activity", {}).get("status") != "awake"
            or datetime.fromisoformat(state["time"]) + timedelta(seconds=1) > datetime.fromisoformat(rules["end"]))


def execute(state, rules, request, advance, entities):
    if not isinstance(request, dict) or set(request) != {"kind", "object"} or request["kind"] != "activate_radiance":
        raise ValueError("invalid Radiance request")
    oid = request["object"]
    if not available(state, rules, oid, entities):
        raise ValueError("Radiance unavailable")
    pc = state["dxd"]
    magic = pc["magic"]
    item = magic["items"][oid]
    paid = dxd_magic.invoke_ordinary(magic["living"], {}, pc["concerns"], magic["rads"],
                                     base_ap=0, spell_level=1, flow=0, living_cost=1)
    magic.update(living=paid["living"], rads=paid["rads"], nonuse_seconds=0)
    pc["concerns"] = paid["concerns"]
    item["charges"] -= 1
    reason = advance(state, rules, 1, "active", interruptible=True)
    entry = {"item": oid, "at": state["time"], "payment": paid["payment"], "completed": not reason}
    if not reason:
        start = datetime.fromisoformat(state["time"])
        magic.setdefault("effects", []).append({"spell": "Radiance 1", "item": oid,
            "start": start.isoformat(), "expires": (start + timedelta(seconds=60)).isoformat(),
            "skills": {}, "traits": {}, "light": "local visible light"})
    else:
        entry["interruption"] = reason
    magic.setdefault("uses", []).append(entry)
    return entry

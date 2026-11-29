"""Optional local danger: decisive objectives, existing Zones, no AP loop."""
from datetime import datetime, timedelta
import copy
from age_runtime.core import dxd_physical_disability, dxd_hitpoints, dxd, dxd_conditions, dxd_injury


def outcome(cfg, spec, key, default=None):
    return copy.deepcopy(spec.get(key, cfg.get(key, default)))


def prerequisites(state, cfg, spec):
    return (all(f in state["flags"] for f in cfg.get("requires_flags", []) + spec.get("requires_flags", []))
            and not any(f in state["flags"] for f in cfg.get("excludes_flags", []) + spec.get("excludes_flags", []))
            and all(item in state["inventory"] for item in spec.get("items", [])))


def completion_available(state, rules, action):
    if not action.get("danger_beat"):
        return True
    cfg = rules["danger_beats"][action["id"]]
    spec = cfg["approaches"][action["beat_approach"]]
    return state["location"] == cfg["location"] and prerequisites(state, cfg, spec)

def available(state, rules):
    if state["ending"] or dxd_hitpoints.incapacitated(state["dxd"]) or state["dxd"].get("activity", {}).get("status") != "awake":
        return []
    result = []
    for key, cfg in rules.get("danger_beats", {}).items():
        if ("pack_engaged" in state["flags"] and "pack_contact_resolved" not in state["flags"]
                and key != "beat:pack_disengage"):
            continue
        if state["location"] != cfg["location"] or key in state["used"]:
            continue
        if datetime.fromisoformat(state["time"]) + timedelta(seconds=cfg["seconds"]) > datetime.fromisoformat(rules["end"]):
            continue
        for approach, spec in cfg["approaches"].items():
            if not prerequisites(state, cfg, spec):
                continue
            try:
                validate_consequences(state, rules, cfg, spec)
            except ValueError:
                # A reviewed consequence can become unavailable as condition changes.
                continue
            result.append({"action": key, "approach": approach, "objective": spec.get("objective", cfg["objective"]),
                           "stakes": spec.get("stakes", cfg["stakes"]), "terrain": cfg["terrain"], "objects": cfg["objects"],
                           "seconds": cfg["seconds"], "description": spec["description"]})
    return result

def validate_consequences(state, rules, cfg, spec):
    """Use the same native consequence preconditions in offers and compilation."""
    if "contact_attack" in spec:
        if (not rules.get("native_hitpoints") or not rules.get("native_injury_lifecycle")
                or not state["dxd"].get("hitpoints") or not state["dxd"].get("injury")
                or spec.get("allow_incapacity") is not True):
            raise ValueError("contact exchange requires native physical consequence authority")
    injury = outcome(cfg, spec, "resolved_injury_on_dof", 0)
    if type(injury) is not int or injury < 0:
        raise ValueError("invalid resolved Beat Injury")
    if injury and ("injury" not in state["dxd"] or injury >= state["dxd"]["injury"]["capacity"] or state["dxd"]["injury"]["injury"] + 1 >= state["dxd"]["injury"]["capacity"]):
        if not (rules.get("native_injury_lifecycle") and spec.get("allow_incapacity") is True and "injury" in state["dxd"]):
            raise ValueError("potentially incapacitating Injury requires explicit consequence authority")
    hp = outcome(cfg, spec, "hitpoint_loss_on_dof", 0)
    subdue = outcome(cfg, spec, "resolved_subdue_on_dof", 0)
    if any(type(n) is not int or n < 0 for n in (hp, subdue)) or (hp and subdue) or (subdue and injury):
        raise ValueError("invalid reviewed Hitpoint consequence")
    if hp or subdue:
        pool = state["dxd"].get("hitpoints")
        if not rules.get("native_hitpoints") or not pool or hp > pool["current"]:
            raise ValueError("Hitpoint consequence unavailable")
        if subdue and (spec.get("allow_incapacity") is not True or "injury" not in state["dxd"]):
            raise ValueError("Subdue requires explicit incapacity authority")
    stun = outcome(cfg, spec, "resolved_stun_on_dof", False)
    if type(stun) is not bool or (stun and (not rules.get("native_awakening") or not injury or subdue or spec.get("allow_incapacity") is not True or not state["dxd"].get("hitpoints"))):
        raise ValueError("Stun requires reviewed Injury and incapacity authority")
    permanent = outcome(cfg, spec, "permanent_location_on_dof")
    if permanent is not None:
        dxd_physical_disability.validate(permanent)
        if not injury or not rules.get("native_permanent_locations"):
            raise ValueError("permanent loss requires reviewed resolved Injury authority")


def compile_beat(state, rules, request):
    if not isinstance(request, dict) or set(request) != {"action", "approach", "intent"} or any(not isinstance(v, str) for v in request.values()):
        raise ValueError("invalid Beat proposal")
    if not request["intent"].strip() or len(request["intent"]) > 240 or any(ord(c) < 32 for c in request["intent"]):
        raise ValueError("invalid Beat intent")
    offer = next((x for x in available(state, rules) if x["action"] == request["action"] and x["approach"] == request["approach"]), None)
    if offer is None:
        raise ValueError("Beat unavailable")
    cfg = rules["danger_beats"][offer["action"]]
    spec = cfg["approaches"][offer["approach"]]
    validate_consequences(state, rules, cfg, spec)
    loc = state["location"]
    return {"id": offer["action"], "label": offer["objective"], "location": loc,
            "duration_seconds": cfg["seconds"], "local_seconds": cfg["seconds"],
            "interval_seconds": 60, "activity": "active", "narrative_beat": True,
            "danger_beat": True, "beat_approach": offer["approach"], "test": dict(spec["test"]),
            "grant": outcome(cfg, spec, "grant", []), "grant_failure": outcome(cfg, spec, "grant_failure", []),
            "concern_failure": outcome(cfg, spec, "concern_failure", {}),
            "failure_observation": outcome(cfg, spec, "failure_observation"),
            "route": {"nodes": [loc], "seconds": 0, "minutes": 0, "terrain": []}}

def record(state, rules, action, result):
    cfg = rules["danger_beats"][action["id"]]
    spec = cfg["approaches"][action["beat_approach"]]
    injury = outcome(cfg, spec, "resolved_injury_on_dof", 0)
    if not result["passed"] and result["dof"] and injury:
        from age_runtime.core import dxd_injury
        dxd_injury.apply(state["dxd"]["injury"], injury)
        permanent = outcome(cfg, spec, "permanent_location_on_dof")
        if permanent is not None and dxd_injury.projection(state["dxd"]["injury"])["status"] != "dead":
            dxd_physical_disability.record(state["dxd"]["injury"], permanent)
    if not result["passed"] and result["dof"]:
        hp = outcome(cfg, spec, "hitpoint_loss_on_dof", 0)
        subdue = outcome(cfg, spec, "resolved_subdue_on_dof", 0)
        if hp:
            dxd_hitpoints.lose(state["dxd"]["hitpoints"], hp)
        if subdue:
            dxd_hitpoints.subdue(state["dxd"], subdue)
        if (outcome(cfg, spec, "resolved_stun_on_dof", False) and not state["dxd"]["hitpoints"]["current"]
                and not dxd_hitpoints.incapacitated(state["dxd"]) and not state["dxd"]["hitpoints"].get("stun_pending")):
            dxd_hitpoints.stun_resistance(state["dxd"], f"{state['seed']}:{state['turn']}:beat")
    if not result["passed"] and "contact_attack" in spec:
        defensive_contact(state, spec["contact_attack"])
    if result["passed"]:
        state["observations"].append(outcome(cfg, spec, "success_observation"))
        degree = outcome(cfg, spec, "degree_observation")
        if result["dos"] and degree:
            state["observations"].append(degree)
    elif result["dof"]:
        # Additional concern only for an explicitly established severe stake.
        from age_runtime.core import dxd_conditions
        dxd_conditions.add(state["dxd"]["concerns"], **outcome(cfg, spec, "degree_failure_concern", {}))


def defensive_contact(state, attack):
    """One authored defensive bite, not a tactical combat loop.

    Native narrative defender Hit Test; damage uses an explicitly bounded
    unarmored whole-body exchange. No hit locations or attacker persistence.
    """
    pc = state["dxd"]
    seed = f"{state['seed']}:{state['turn']}:defensive-contact"
    # Bite X supplies -XD to attacker Hit, converted to favorable defender TN.
    # PC Concern and injury penalties convert to +3 TN each.
    penalty = dxd_conditions.penalty_dice(pc["concerns"], decision=False)
    penalty += dxd_injury.penalty_dice(pc["injury"])
    defense = dxd.test(seed + ":hit", narrative=True, tn=7,
                       dm=max(0, dxd.attribute_dm(pc["attributes"]["CCA"])),
                       adversity=max(0, -dxd.attribute_dm(pc["attributes"]["CCA"])),
                       adversity_dice=penalty,
                       npc_dm=attack["cca_dm"] - 3 * attack["bite"])
    exchange = {"species": attack["species"], "defense": defense}
    if defense["passed"]:
        state["observations"].append("You avoid the bite as you separate.")
    else:
        # Fear! proposed natural bite base 1D, native Bite adds X Base dice.
        # Unopposed damage TN 7, no armor in this explicitly reviewed exchange.
        damage = dxd.test(seed + ":damage", tn=7, base=attack["base_dice"] + attack["bite"],
                          dm=attack["str_dm"])
        amount = max(0, damage["margin"])
        pool = pc["hitpoints"]
        available_hp = pool["current"]
        loss = min(available_hp, amount)
        dxd_hitpoints.lose(pool, loss)
        # Carry-overs apply at zero effective AR; threshold hit adds Injury.
        carry = sum(die == 6 for die in damage["active"]["dice"]) if damage["passed"] else 0
        injury = max(0, amount - loss + carry
                     + int(amount > 0 and 2 * amount >= available_hp)
                     - max(0, dxd.attribute_dm(pc["attributes"]["FOR"])))
        if injury:
            dxd_injury.apply(pc["injury"], injury)
        exchange.update(damage=damage, impact=3 * attack["bite"], hp_loss=loss, injury=injury)
        state["observations"].append(
            "The bite lands; you suffer physical injury." if injury else
            "The bite makes contact; no Bodypoint Injury is established.")
    # Attach to the existing Test ledger rather than create a new mutable subsystem.
    pc["tests"][-1]["defensive_contact"] = exchange

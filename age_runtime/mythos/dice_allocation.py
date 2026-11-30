"""Explicit PC resource allocation; previews never mutate state."""
from age_runtime.core import dxd, dxd_drama


def split(request, rules):
    if not isinstance(request, dict) or "dice" not in request:
        return request, None
    if not rules.get("player_dice_allocation"):
        raise ValueError("explicit dice allocation unavailable")
    choice = request["dice"]
    if not isinstance(choice, dict) or not choice or set(choice) - {"favor", "drama"}:
        raise ValueError("invalid dice allocation")
    for name, value in choice.items():
        dxd._int(value, name + " expenditure", 0)
    rest = {k:v for k,v in request.items() if k != "dice"}
    return (None if set(rest) == {"action"} else rest), choice


def limits(state, rules, spec):
    pc = state["dxd"]
    maximum = rules["dxd"]["favor"]["maximum"]
    return {"favor":min(pc["favor"], maximum),
            "drama":min(pc["drama"]["available"], dxd_drama.capacity(pc["attributes"]))
            if "drama" in pc and spec["attribute"] in dxd_drama.PSYCHOLOGY else 0}


def validate(state, rules, spec, choice):
    if choice is None:
        return
    if not rules.get("player_dice_allocation") or not spec:
        raise ValueError("allocation requires an eligible native Test")
    allowed = limits(state, rules, spec)
    if any(amount > allowed[name] for name, amount in choice.items()):
        raise ValueError("dice allocation exceeds applicable resources")


def projection(state, rules, legal):
    if not rules.get("player_dice_allocation") or state["ending"]:
        return []
    result = []
    for action in legal:
        spec = action.get("test")
        if not spec:
            continue
        allowed = limits(state, rules, spec)
        if any(allowed.values()):
            result.append({"action":action["id"], "attribute":spec["attribute"],
                           "maximum":allowed, "significance":spec["significance"],
                           "reminder":spec["significance"] in ("important","critical")})
    return result

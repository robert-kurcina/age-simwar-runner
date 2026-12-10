"""Explicit PC resource allocation; previews never mutate state."""
from age_runtime.core import dxd, dxd_drama, dxd_zed


def split(request, rules):
    if not isinstance(request, dict) or "dice" not in request:
        return request, None
    choice = request["dice"]
    if not isinstance(choice, dict) or not choice or set(choice) - {"favor", "drama", "affinity"}:
        raise ValueError("invalid dice allocation")
    if not rules.get("player_dice_allocation") and set(choice) != {"affinity"}:
        raise ValueError("explicit dice allocation unavailable")
    for name, value in choice.items():
        if name == "affinity":
            if type(value) is not bool:
                raise ValueError("Affinity choice must be boolean")
        else:
            dxd._int(value, name + " expenditure", 0)
    rest = {k:v for k,v in request.items() if k != "dice"}
    return (None if set(rest) == {"action"} else rest), choice


def limits(state, rules, spec):
    pc = state["dxd"]
    maximum = rules["dxd"]["favor"]["maximum"]
    allowed = {"favor":min(pc["favor"], maximum),
               "drama":min(pc["drama"]["available"], dxd_drama.capacity(pc["attributes"]))
               if "drama" in pc and spec["attribute"] in dxd_drama.PSYCHOLOGY else 0}
    if dxd_zed.enabled(pc):
        if not rules.get("player_dice_allocation"):
            allowed = {"favor": 0, "drama": 0}
        allowed["affinity"] = dxd_zed.affinity_available(pc, spec)
    return allowed


def validate(state, rules, spec, choice):
    if choice is None:
        return
    if not spec or not isinstance(choice, dict) or not choice or set(choice) - {"favor", "drama", "affinity"}:
        raise ValueError("allocation requires an eligible native Test")
    allowed = limits(state, rules, spec)
    for name, amount in choice.items():
        if name == "affinity":
            if type(amount) is not bool or name not in allowed or amount and not allowed[name]:
                raise ValueError("Affinity invocation unavailable for this Test")
        else:
            dxd._int(amount, name + " expenditure", 0)
            if not rules.get("player_dice_allocation") or amount > allowed[name]:
                raise ValueError("dice allocation exceeds applicable resources")


def projection(state, rules, legal, npc_available):
    """Resource limits for actual authorized methods, not hidden consequences."""
    if (not (rules.get("player_dice_allocation") or dxd_zed.enabled(state["dxd"])) or state["ending"]
            or (state.get("pending_morale") or state.get("pending_inspiration"))):
        return []
    from age_runtime.mythos import proposals, beats
    result = []
    def add(action, approach=None):
        spec = action.get("test")
        if not spec:
            return
        allowed = limits(state, rules, spec)
        if any(allowed.values()):
            result.append({"action":action["id"], "attribute":spec["attribute"],
                           **({"approach":approach} if approach is not None else {}),
                           "maximum":allowed, "significance":spec["significance"],
                           "reminder":spec["significance"] in ("important","critical"),
                           **({"affinity_cost": {"dm": 1, "fatigue": 1, "rads": 1}}
                              if allowed.get("affinity") else {})})
    for action in legal:
        add(action)
        for approach in proposals.authored_approaches(action, rules):
            request = {"action":action["id"], "approach":approach, "intent":"Resource preview"}
            try:
                compiled = proposals.compile_action(state, rules, request, [action])
            except ValueError:
                continue
            add(compiled, approach)
    for cap in proposals.local_capabilities(state, rules, npc_available):
        request = {"action":cap["action"], "approach":cap["approach"], "intent":"Resource preview"}
        add(proposals.compile_local(state, rules, request, npc_available), cap["approach"])
    for cap in beats.available(state, rules):
        request = {"action":cap["action"], "approach":cap["approach"], "intent":"Resource preview"}
        add(beats.compile_beat(state, rules, request), cap["approach"])
    return result

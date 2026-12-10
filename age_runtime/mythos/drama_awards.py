"""Reviewed Drama awards from actual resolved PC Test provenance."""
from age_runtime.core import dxd_drama
from age_runtime.mythos import pacing


def candidates(state):
    pc = state["dxd"]
    pool = pc.get("drama")
    if pool is None or state["ending"] or (state.get("pending_morale") or state.get("pending_inspiration")):
        return []
    focus = pacing.current(state)
    scene = pacing.scene_instance(state)
    if not focus or any(a["scene"] == scene for a in pool["awards"]):
        return []
    if pool["available"] >= dxd_drama.capacity(pc["attributes"]):
        return []
    result = []
    for index, test in enumerate(pc["tests"]):
        context = test.get("drama_context")
        if (test["turn"] != state["turn"] or not context or context["spent"]
                or context["scene"] != scene or context["spotlight"] != focus["id"]
                or context["session"] != pool["session"]):
            continue
        ref = f"test:{index}"
        if any(a["reference"] == ref for a in pool["awards"] + pool["expenditures"]):
            continue
        kinds = []
        if any(c["turn"] == test["turn"] and c["action"] == test["action"]
               for c in pc.get("commitments", [])):
            kinds.append("emotional_commitment")
        if test.get("inspired") and any(i["turn"] == test["turn"] and i["action"] == test["action"]
                                       for i in pc["inspirations"]):
            kinds.append("inspiration")
        hook = test.get("character_hook", {})
        if hook.get("voluntary") is True or hook.get("player_employed") is True:
            kinds.append("character_hook")
        if test.get("pc_leverage"):
            kinds.append("leverage")
        if kinds:
            result.append({"test": index, "action":test["action"], "affordances":kinds,
                           "passed":test["result"]["passed"]})
    return result


def record(state, request):
    if (not isinstance(request, dict) or set(request) != {"kind","test","affordance"}
            or request["kind"] != "drama_award" or type(request["test"]) is not int):
        raise ValueError("invalid Drama award request")
    candidate = next((c for c in candidates(state) if c["test"] == request["test"]
                      and request["affordance"] in c["affordances"]), None)
    if candidate is None:
        raise ValueError("Drama award requires a resolved qualifying Test in current Spotlight and Scene")
    pc = state["dxd"]
    if not dxd_drama.award(pc["drama"], pc["attributes"], scene=pacing.scene_instance(state),
                           spotlight=pacing.current(state)["id"], affordance=request["affordance"],
                           reference=f"test:{candidate['test']}"):
        raise ValueError("Drama award unavailable")


def circumstance_candidates(state, rules):
    """Representative non-Test affordance: a completed leverage negotiation.

    An acknowledged agreement is the resolved circumstance, not proof that
    the promise will be fulfilled. GM still reviews actual player intent.
    """
    from age_runtime.mythos import pc_leverage
    pool = state["dxd"].get("drama")
    if not pool or state["ending"] or (state.get("pending_morale") or state.get("pending_inspiration")):
        return []
    focus = pacing.current(state)
    scene = pacing.scene_instance(state)
    if (not focus or "opened_claim_cursor" not in focus
            or focus["opened_scene_instance"] != scene
            or pool["available"] >= dxd_drama.capacity(state["dxd"]["attributes"])
            or any(a["scene"] == scene for a in pool["awards"])):
        return []
    claims = {e["id"]: e for e in state.get("dialogue", [])}
    result = []
    for agreement in state.get("agreement_history", [])[focus["opened_agreement_cursor"]:]:
        if agreement["operation"] != "create" or agreement["turn"] != state["turn"]:
            continue
        if any(i <= focus["opened_claim_cursor"] for i in agreement["claim_ids"]):
            continue
        if any(t["turn"] == agreement["turn"] for t in state["dxd"]["tests"]):
            continue
        ref = "agreement:" + agreement["id"]
        if any(a["reference"] == ref for a in pool["awards"]):
            continue
        for key, spec in sorted(rules.get("pc_leverage", {}).items()):
            if agreement["npc"] != spec["target"] or not pc_leverage.available(state, rules, key):
                continue
            if any(claims[i]["speaker"] == "pc"
                   and claims[i].get("proposition") == spec["proposition"]
                   and claims[i].get("asserts") is True for i in agreement["claim_ids"]):
                result.append({"agreement": agreement["id"], "leverage": key,
                               "affordance": "leverage"})
    return result


def record_circumstance(state, rules, request):
    if (set(request) != {"kind", "agreement", "leverage", "affordance"}
            or request["affordance"] != "leverage"
            or not any(all(request[k] == c[k] for k in c)
                       for c in circumstance_candidates(state, rules))):
        raise ValueError("Drama award requires resolved current-Spotlight leverage negotiation")
    pc = state["dxd"]
    if not dxd_drama.award(pc["drama"], pc["attributes"],
                           scene=pacing.scene_instance(state),
                           spotlight=pacing.current(state)["id"],
                           affordance="leverage", reference="agreement:" + request["agreement"]):
        raise ValueError("Drama award unavailable")

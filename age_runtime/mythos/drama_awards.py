"""Reviewed Drama awards from actual resolved PC Test provenance."""
from age_runtime.core import dxd_drama
from age_runtime.mythos import pacing


def candidates(state):
    pc = state["dxd"]
    pool = pc.get("drama")
    if pool is None or state["ending"] or state.get("pending_morale"):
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
        if test.get("character_hook", {}).get("voluntary") is True:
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

"""Opt-in, single-Player/session Inspiration for generic unopposed Tests."""
import copy

from age_runtime.core import dxd, dxd_conditions, dxd_context, dxd_injury
from age_runtime.mythos import pacing


def validate_policy(rules):
    if "player_inspiration" not in rules:
        return
    cfg = rules["player_inspiration"]
    if (not isinstance(cfg, dict) or set(cfg) != {"created_before_session"}
            or type(cfg["created_before_session"]) is not bool
            or not all(rules.get(k) for k in ("narrative_establishment", "activity", "drama_dice", "player_dice_allocation"))
            or rules.get("session_resource_policy") or rules.get("resolution") != "dxd"):
        raise ValueError("invalid reviewed single-session Inspiration policy")


def eligible(state, rules, spec):
    pc = state["dxd"]
    return bool(rules.get("player_inspiration", {}).get("created_before_session")
                and pc["drama"]["session"] == 0 and not pc["inspirations"]
                and not spec.get("narrative") and not state.get("pending_morale")
                and not state.get("pending_inspiration"))


def _text(value):
    return isinstance(value, str) and 1 <= len(value.strip()) <= 280 and len(value) <= 280 and all(ord(c) >= 32 and ord(c) != 127 for c in value)


def tags(state, rules, spec, request):
    if "inspiration_cues" not in request:
        return []
    choices = request["inspiration_cues"]
    if (not rules.get("player_inspiration") or spec.get("narrative")
            or not isinstance(choices, list) or not 1 <= len(choices) <= 3):
        raise ValueError("invalid reviewed Inspiration cues")
    result = []
    for choice in choices:
        if (not isinstance(choice, dict) or set(choice) != {"id", "basis"}
                or not isinstance(choice["id"], str) or not _text(choice["basis"])):
            raise ValueError("invalid reviewed Inspiration cue")
        entry = next((i for i in state["dxd"]["inspirations"] if i["tag"] == choice["id"]
                      and i["source"] == "player"), None)
        if (entry is None or choice["id"] in result or entry["attribute"] != spec["attribute"]
                or entry["skill"] != spec.get("skill")):
            raise ValueError("Inspiration cue outside recorded scope")
        result.append(choice["id"])
    return result


def defer(state, request, action, elapsed, strain):
    receipt = state["dxd"]["tests"].pop()
    state["pending_inspiration"] = {"request": copy.deepcopy(request), "receipt": receipt,
        "elapsed": elapsed, "strain": strain.receipt() if strain is not None else None,
        "emotional_triggers": action["deferred_emotional_triggers"]}
    state["last_result"] = {"action": receipt["action"], "elapsed_seconds": elapsed,
                            "pending_inspiration": True}
    dxd_conditions.refresh_sleep_limit(state["dxd"]["concerns"], state["dxd"]["activity"], state["dxd"]["attributes"])


def projection(state):
    receipt = state["pending_inspiration"]["receipt"]
    return {"kind": "inspiration", "action": receipt["action"],
            "initial_result": copy.deepcopy(receipt["initial_result"]), "weariness_cost": 1}


def finish(state, rules, request, digest, ending_projection):
    from age_runtime.mythos import native_adjudication, hooks
    if (not isinstance(request, dict) or request.get("kind") != "resolve_inspiration"
            or type(request.get("accepted")) is not bool
            or set(request) != ({"kind", "accepted", "memory", "basis"} if request.get("accepted") else {"kind", "accepted"})
            or request["accepted"] and not all(_text(request[k]) for k in ("memory", "basis"))):
        raise ValueError("resolve pending Inspiration with actual Player decision first")
    pending = state["pending_inspiration"]
    original = pending["request"]
    receipt = pending["receipt"]
    pc = state["dxd"]
    action_id = receipt["action"]
    if request["accepted"]:
        args = dict(receipt["inputs"], base=receipt["inputs"].get("base", 2) + 1)
        receipt["result"] = dxd.test(digest([state["seed"], state["turn"], "player_inspiration"]), **args)
        receipt["inspired"] = True
        receipt["inspiration_retry_inputs"] = args
        pc["inspirations"].append({"turn": state["turn"], "action": action_id,
            "tag": "player:" + str(state["turn"]), "source": "player", "session": pc["drama"]["session"],
            "memory": request["memory"], "basis": request["basis"],
            "attribute": original["test"]["attribute"], "skill": original["test"].get("skill")})
        dxd_conditions.add(pc["concerns"], weariness=1)
    result = receipt["result"]
    passed = result["passed"]
    dxd_context.record(state, pending["emotional_triggers"], result)
    pc["tests"].append(receipt)
    if "character_hook" in receipt:
        hooks.record_voluntary(state, receipt, rules)
    fall = native_adjudication._apply_effects(state, original.get("on_success" if passed else "on_failure", {}), action_id)
    dxd_conditions.refresh_sleep_limit(pc["concerns"], pc["activity"], pc["attributes"])
    state["last_result"] = {"action": action_id, "success": passed, "elapsed_seconds": pending["elapsed"],
        "adjudication": {k: result[k] for k in ("passed", "dos", "dof", "margin")},
        **({"fall": fall} if fall is not None else {}),
        **({"strain": pending["strain"]} if pending["strain"] is not None else {})}
    del state["pending_inspiration"]
    if pc.get("injury") and dxd_injury.projection(pc["injury"])["status"] == "dead":
        state["ending"] = ending_projection(state, rules, "character_death", action_id)
    elif state["time"] >= rules["end"]:
        state["ending"] = ending_projection(state, rules, "limit", action_id)
    else:
        pacing.reconcile_scene(state, rules)
    if original.get("activity_receipt") == "v1":
        pacing.record_activity(state, action_id)

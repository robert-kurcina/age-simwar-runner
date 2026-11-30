"""Opt-in authored Kompromat; canonical Book II SL_978.

A reviewed private proposition, target and severity are required. Receipt
of testimony alone is not proof. No retrieval score affects DXD.
"""
from datetime import datetime, timedelta
from age_runtime.mythos import epistemic


def validate_rules(rules):
    for key, spec in rules.get("pc_leverage", {}).items():
        if (not isinstance(key, str) or not key or not isinstance(spec, dict)
                or set(spec) != {"proposition", "target", "actions", "bonus", "spread_seconds"}
                or spec["proposition"] not in rules.get("propositions", {})
                or rules["propositions"][spec["proposition"]]["kind"] != "fact"
                or spec["target"] not in rules["npcs"]
                or type(spec["bonus"]) is not int or not 1 <= spec["bonus"] <= 3
                or type(spec["spread_seconds"]) is not int or spec["spread_seconds"] < 1
                or not isinstance(spec["actions"], list) or not spec["actions"]
                or not set(spec["actions"]) <= {a["id"] for a in rules["actions"]}):
            raise ValueError("invalid PC leverage definition")


def acquired(state, rules, key):
    spec = rules.get("pc_leverage", {}).get(key)
    if not spec:
        return False
    return any(s["kind"] in ("earned", "earned_observation")
               for s in epistemic.sources(state, rules, "pc", spec["proposition"]))


def available(state, rules, key):
    if not acquired(state, rules, key):
        return False
    exposure = state.get("leverage_exposure", {}).get(key)
    return exposure is None or datetime.fromisoformat(state["time"]) < datetime.fromisoformat(exposure["expires"])


def split(request, rules):
    if not isinstance(request, dict) or "leverage" not in request:
        return request, None
    key = request["leverage"]
    if not isinstance(key, str) or key not in rules.get("pc_leverage", {}):
        raise ValueError("unknown leverage")
    rest = {k: v for k, v in request.items() if k != "leverage"}
    return (None if set(rest) == {"action"} else rest), key


def eligible(state, rules, action, key):
    spec = rules.get("pc_leverage", {}).get(key)
    test = action.get("test", {})
    return bool(spec and available(state, rules, key)
                and action.get("npc") == spec["target"]
                and action["id"] in spec["actions"]
                and test.get("attribute") == "PRE"
                and test.get("interaction") in ("ordinary", "pivotal"))


def apply(state, rules, action, key):
    if key is None:
        return action
    if not eligible(state, rules, action, key):
        raise ValueError("leverage requires earned private evidence and an authorized Social Test")
    return dict(action, pc_leverage={"id": key, "bonus": rules["pc_leverage"][key]["bonus"]})


def projection(state, rules, legal):
    if state["ending"] or state.get("pending_morale"):
        return []
    result = []
    for key, spec in sorted(rules.get("pc_leverage", {}).items()):
        if acquired(state, rules, key):
            result.append({"id": key, "target": spec["target"],
                           "evidence": epistemic.registry(state, rules)[spec["proposition"]]["text"],
                           "available": available(state, rules, key),
                           "actions": [a["id"] for a in legal if eligible(state, rules, a, key)]})
    return result


def expose(state, rules, request):
    if (state["ending"] or not isinstance(request.get("id"), str) or set(request) != {"kind", "id", "claim"}
            or not acquired(state, rules, request["id"])
            or request["id"] in state.get("leverage_exposure", {})):
        raise ValueError("invalid leverage exposure")
    key = request["id"]
    spec = rules["pc_leverage"][key]
    claim = next((e for e in state.get("dialogue", [])
                  if type(request["claim"]) is int and e["id"] == request["claim"]
                  and e["speaker"] == "pc" and e["listener"] != spec["target"]
                  and e.get("proposition") == spec["proposition"]
                  and e.get("asserts") is True and e["turn"] == state["turn"]), None)
    if claim is None:
        raise ValueError("exposure requires actual current third-party disclosure")
    state.setdefault("leverage_exposure", {})[key] = {
        "claim": claim["id"], "at": state["time"],
        "expires": (datetime.fromisoformat(state["time"]) +
                    timedelta(seconds=spec["spread_seconds"])).isoformat()}


def record_disclosure(state, rules, claim):
    """Derive first exposure from actual linked PC disclosure, not GM recall."""
    if claim.get("speaker") != "pc" or claim.get("asserts") is not True:
        return
    for key, spec in sorted(rules.get("pc_leverage", {}).items()):
        if (claim.get("proposition") == spec["proposition"]
                and claim["listener"] != spec["target"]
                and acquired(state, rules, key)
                and key not in state.get("leverage_exposure", {})):
            expose(state, rules, {"kind": "leverage_exposure", "id": key, "claim": claim["id"]})

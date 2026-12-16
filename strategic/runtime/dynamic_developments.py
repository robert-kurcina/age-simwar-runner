"""Trusted referee admission of prospective matrix developments.

The immutable scenario remains pinned. The request ledger records additions;
a temporary scenario projection feeds the existing dependent-event resolver.
"""
from copy import deepcopy
from strategic.runtime.communications import text_field


def validate(s):
    if "dynamic_developments" in s and (
            s["dynamic_developments"] is not True or not s.get("matrix_effects")
            or not (s.get("reserve_accounts") or s.get("stock_accounts"))):
        raise ValueError("dynamic developments require an accounted matrix")


def overlay(s, state):
    records = [r["development"]["stage"] for r in state["requests"]
               if r.get("origin") == "dynamic_development"]
    if not records:
        return s
    return {**s, "dependent_events": [*s.get("dependent_events", []),
        *[{k: deepcopy(v) for k, v in stage.items() if k != "after"}
          for stage in records]]}


def append(s, state, command):
    if not s.get("dynamic_developments") or state["minute"] >= s["end_minute"]:
        raise ValueError("dynamic developments unavailable")
    if not isinstance(command, dict) or set(command) != {
            "stage", "description", "basis", "concern"}:
        raise ValueError("invalid dynamic development fields")
    stage = command["stage"]
    if (not isinstance(stage, dict) or type(stage.get("minute")) is not int
            or stage["minute"] <= state["minute"]):
        raise ValueError("development must be strictly prospective")
    if sum(r.get("origin") == "dynamic_development" for r in state["requests"]) >= 64:
        raise ValueError("dynamic development record limit")
    from strategic.runtime.causal_compiler import compile_causal_pattern
    compile_causal_pattern(overlay(s, state), [stage])
    if not stage["id"].startswith("dsc:") or len(stage["id"]) > 128:
        raise ValueError("dynamic development requires reserved dsc identity")
    payload = {"stage": deepcopy(stage),
               "description": text_field(command["description"], 400),
               "basis": text_field(command["basis"], 400),
               "concern": text_field(command["concern"], 80)}
    result = deepcopy(state)
    result["requests"].append({"actor": None, "action": None,
        "origin": "dynamic_development", "status": "scheduled",
        "turn": state["turn"], "minute": state["minute"],
        "sequence": len(state["requests"]) + 1, "development": payload})
    return result


def descriptions(state, actor):
    """Only resolved participant-visible descriptions; never disclose basis or future schedule."""
    outcomes = {row["id"] for row in state.get("background_events", [])
                if row["participant"] == actor and row["outcome"] == "completed"}
    return {r["development"]["stage"]["id"]: r["development"]["description"]
            for r in state["requests"] if r.get("origin") == "dynamic_development"
            and r["development"]["stage"]["id"] in outcomes
            and r["development"]["stage"]["participant"] == actor}

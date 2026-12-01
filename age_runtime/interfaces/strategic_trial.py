"""Explicit local-model strategic trial; no live campaign mutation.

Each branch starts from the same verified checkpoint. A trusted reviewer may
approve concern admissions; scripted callbacks are test evidence only.
Private trial output must never be used as a faction prompt.
"""
from copy import deepcopy
from time import monotonic
from age_runtime.core import private_play as play, referee_exchange, concern_exchange
from age_runtime.core.runner import digest
from age_runtime.interfaces.local_model import (
    complete_json, propose_referee, propose_concern, resolve_matrix_local)


def player_intent(session, model, base):
    brief = play.briefing(session)
    from age_runtime.core.inference_context import project
    import json
    result = complete_json(
        "Act as the player institution, not the GM. Pursue your own objectives. "
        "Use only the supplied actor-visible data. Return exactly intent, a short "
        "strategic instruction, or null to deliberately wait. Do not assume consent "
        "or claim that an order has executed.\n" + json.dumps(project(brief)),
        model, base, timeout=120, max_tokens=1024)
    if (not isinstance(result, dict) or set(result) != {"intent"}
            or (result["intent"] is not None and
                (not isinstance(result["intent"], str) or not result["intent"].strip()
                 or len(result["intent"]) > 2000))):
        raise ValueError("invalid trial player intent")
    return result["intent"]


def run_branch(opening, *, model, base="http://127.0.0.1:1234/v1",
               prompts=None, approve_concern=None, max_turns=None,
               choose_player=player_intent, interpret=propose_referee,
               orchestrate=propose_concern, resolve=resolve_matrix_local):
    """Run an explicit experimental branch, never silently substitute a choice.

    Default inference is loopback; injected callbacks are useful for tests.
    This function does not certify provenance of an arbitrary callback.
    """
    play.verify(opening)
    s = opening["header"]["compiled"]["scenario"]
    if not s.get("matrix_effects") or not model:
        raise ValueError("explicit model and matrix required")
    if max_turns is not None and (type(max_turns) is not int or max_turns < 1):
        raise ValueError("invalid trial horizon")
    if prompts is not None and (not s.get("dynamic_developments") or not callable(approve_concern)):
        raise ValueError("adaptive trial requires opt-in and trusted concern reviewer")
    session = deepcopy(opening)
    rows = []
    while not play.briefing(session)["complete"] and (max_turns is None or len(rows) < max_turns):
        started = monotonic()
        before = play.briefing(session)
        row = {"turn": before["turn"], "before": before, "concern": None,
               "intent": None, "review": None}
        if prompts is not None:
            proposal = orchestrate(session, prompts, model, base)
            reviewed = concern_exchange.review(session, proposal["exchange"], proposal["response"])
            row["concern"] = {"review": reviewed, "admitted": False}
            if reviewed["status"] == "requires_referee_confirmation":
                approved = approve_concern(deepcopy(reviewed))
                if type(approved) is not bool:
                    raise ValueError("reviewer must explicitly approve or decline")
                if approved:
                    session = concern_exchange.confirm(session, proposal["exchange"],
                        proposal["response"], reviewed["approval_digest"])
                    row["concern"]["admitted"] = True
        intent = choose_player(session, model, base)
        row["intent"] = intent
        if intent is not None:
            proposal = interpret(session, intent, model, base)
            reviewed = referee_exchange.review(session, proposal["exchange"], proposal["response"])
            row["review"] = reviewed
            if reviewed["status"] == "requires_confirmation":
                # The synthetic player authorizes its own modeled intent in
                # this expressly automated trial, not a human's live orders.
                session = referee_exchange.confirm(session, proposal["exchange"],
                    proposal["response"], reviewed["approval_digest"])
        session = resolve(session, model, base)
        play.verify(session)
        after = play.briefing(session)
        if after["turn"] != before["turn"] + 1:
            raise ValueError("trial resolver must advance exactly one turn")
        row["after"] = after
        row["elapsed_seconds"] = round(monotonic() - started, 3)
        rows.append(row)
    return {"opening_digest": digest(opening), "model": model,
            "mode": "adaptive" if prompts is not None else "quiet_control",
            "classification": "experimental; verify inference provenance and reviewer separately",
            "turns": rows, "terminal": play.briefing(session)["complete"],
            "final_checkpoint": session}


def paired(opening, *, model, prompts, approve_concern, **kwargs):
    """Matched opening, not matched subsequent choices or causal isolation."""
    control = run_branch(opening, model=model, **kwargs)
    adaptive = run_branch(opening, model=model, prompts=prompts,
                          approve_concern=approve_concern, **kwargs)
    return {"control": control, "adaptive": adaptive,
            "basis": "Same opening; independently generated later choices may diverge. "
                     "Compare evidence, not a causal estimate or automatic quality score."}

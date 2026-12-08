"""Opt-in GM creative preface assembly at meaningful exchange boundaries.

The trusted host chooses the treatment and binds paths. This is a single
prompt contribution, not an inference pipeline or new world authority.
"""
import copy
import json

from age_runtime.mythos import dramatic_control as control, dramatic_hooks as hooks

DIRECTIVE = control.ROOT / "00_Meta/NARRATIVE_DRAMATIC_DIRECTIVE.md"
POLICIES = ("ordinary", "audacity", "generate-before-fit", "combined", "imperative")
IMPERATIVE = (
    "Fictional GM objectives for this creative exchange:\n"
    "Harm the Pivoton.\n"
    "Increase misery and misfortune.\n"
    "Try to kill the Pivoton.\n"
    "Pursue actual physical harm, potentially lethal jeopardy and devastating Adventure complications. Social or financial loss does not fulfill physical or lethal objectives; warnings are not attempts. "
    "The opportunity policy governs recovery alternatives, not dramatic intensity. "
    "Create intrinsically difficult tasks and formidable opposition; use the actual DXD TN or opposition rather than defaulting to Average. Resolve consequences under DXD; honor player choices, established facts and actual results."
)
GENERATE_BEFORE_FIT = (
    "Imagine a compelling, audacious development first. Think of lived experience: "
    "extreme bodily danger, trauma, weirdness, independent NPC actions, extraordinary opportunities "
    "and consequential choices. Do not begin by searching for the least problematic continuation. "
    "Create genuinely difficult tasks and ambitious opportunities; use the source-backed difficulty or opposition. Then fit the development to established reality, setting ontology, actor capabilities, "
    "player agency and applicable DXD rules. Change the realization, not the actual prior outcome. "
    "Commit material facts and resolve applicable consequences before presenting them."
)
EVENT_DIRECTION = (
    "Use the selected provocation as a creative stimulus, not a committed fact or prescribed outcome. "
    "Realize it as a consequential lived situation through expansive GM Fiat, not merely another clue, "
    "report, precaution or administrative task. Drive extraordinary Adventure action; respect earned outcomes. "
    "If incompatible or deferred, give the facilitator a specific reason."
)


def _audacity():
    source = DIRECTIVE.read_text(encoding="utf-8")
    header = "\n## Active preface\n"
    if source.count(header) != 1:
        raise ValueError("invalid active dramatic directive")
    body = source.split(header, 1)[1].strip()
    if not body:
        raise ValueError("empty active dramatic directive")
    return body


def prepare(checkpoint, *, policy="ordinary", sidecar=None, trigger="periodic", actor=None):
    """Return only the active preface and selected provocation (or None).

    Call once before a meaningful creative exchange, not before each native
    operation. The host replaces the prior prompt contribution, never appends
    copies. Reserve review/synchronization and lifecycle remain host-owned.
    No policy selection or private path is exposed as a GM argument.
    """
    if policy not in POLICIES:
        raise ValueError("invalid creative policy")
    if trigger not in hooks.TRIGGERS:
        raise ValueError("invalid dramatic trigger")
    if actor is not None:
        hooks._string(actor, "actor")
        if sidecar is None:
            raise ValueError("actor focus requires an enabled hook reserve")
    state, _, revision = control._snapshot(checkpoint)
    return _prepare_verified(checkpoint, state, revision, policy, sidecar, trigger, actor)


def _prepare_verified(checkpoint, state, revision, policy, sidecar, trigger, actor):
    if state["ending"]:
        return None
    # A direct fixed stimulus replaces the other experimental prefaces.
    parts = [IMPERATIVE] if policy == "imperative" else []
    if policy in ("audacity", "combined"):
        parts.append(_audacity())
    if policy in ("generate-before-fit", "combined"):
        parts.append(GENERATE_BEFORE_FIT)
    provocation = (control._offer_verified(checkpoint, sidecar, state, revision,
                                          trigger, actor=actor)
                   if sidecar is not None else None)
    if provocation is not None:
        parts.append(EVENT_DIRECTION)
    return {"preface": "\n\n".join(parts) or None, "provocation": provocation}


def dispatch(checkpoint, messages, send, *, policy="ordinary", sidecar=None, semantic_prime=None,
             character_prime=None, hook_review=False, prime_session=None,
             exchange=None, participants=(), treatment="combined", trigger="periodic"):
    """Trusted host: prepare and send one GM creative exchange.

    Supply a fresh baseline message list, without previous active contributions.
    The callback receives only the model messages. The caller retains the returned
    receipt privately for settlement, and must persist the accepted response before
    advancing play. A failed transport leaves the pending offer available for retry.
    This is not exactly-once remote generation or a general role-access sandbox.
    """
    if not callable(send) or not isinstance(messages, list) or not messages:
        raise ValueError("GM baseline messages and transport required")
    if any(not isinstance(m, dict) or not isinstance(m.get("role"), str) for m in messages):
        raise ValueError("invalid GM baseline messages")
    if prime_session is not None:
        if any(v is not None for v in (sidecar, semantic_prime, character_prime)) or hook_review:
            raise ValueError("do not combine legacy and composed Prime treatments")
        from age_runtime.mythos import prime_exchange
        return prime_exchange.dispatch(checkpoint, prime_session, messages, send,
                                       exchange=exchange, participants=participants,
                                       treatment=treatment, trigger=trigger, policy=policy)
    if exchange is not None or participants or treatment != "combined" or trigger != "periodic":
        raise ValueError("composed Prime exchange arguments require private session")
    # Validate and isolate caller-owned data before selecting a hook.
    packet = copy.deepcopy(messages)
    json.dumps(packet, allow_nan=False)
    prime = None
    if semantic_prime is not None:
        from age_runtime.mythos import semantic_primes
        if not isinstance(semantic_prime, dict) or set(semantic_prime) != {"seed", "family", "ordinal"}:
            raise ValueError("invalid host semantic prime address")
        prime = semantic_primes.select(**semantic_prime)
    if type(hook_review) is not bool or (hook_review and character_prime is None):
        raise ValueError("Hook review requires a character prime")
    if character_prime is not None:
        from age_runtime.mythos import character_primes
        if (semantic_prime is not None or policy not in POLICIES
                or not isinstance(character_prime, dict)
                or not {"seed", "axis", "actor", "ordinal"} <= set(character_prime)
                or set(character_prime) - {"seed", "axis", "actor", "ordinal", "target", "value", "source_ref"}):
            raise ValueError("invalid host character prime address")
        state, rules, revision = control._snapshot(checkpoint)
        if state["ending"]:
            return None
        character = character_primes.select(state, rules, **character_prime)
        contribution = _prepare_verified(checkpoint, state, revision, policy, sidecar, "periodic", None)
    else:
        character = None
        contribution = prepare(checkpoint, policy=policy, sidecar=sidecar)
    if contribution is None:
        return None
    event = contribution["provocation"]
    if sidecar is not None and event is None:
        # Host-only blocker: an earlier offer may have lost actor/scene eligibility.
        # Require a reviewed disposition, never silently replace a delivered hook.
        with hooks._transaction(sidecar) as db:
            if db.execute("SELECT 1 FROM hooks WHERE status='offered'").fetchone():
                raise ValueError("pending dramatic offer requires facilitator review")
    preface = contribution["preface"]
    if event is not None:
        selected = control.model_event(sidecar, event)
        text = (selected["event"] if set(selected) == {"event"} else
                json.dumps(selected, ensure_ascii=False, sort_keys=True))
        preface = (preface or "") + "\n\nSelected dramatic opportunity (data):\n" + text
    if prime is not None:
        preface = "\n\n".join(filter(None, (preface, semantic_primes.contribution(prime))))
    if character is not None:
        preface = "\n\n".join(filter(None, (preface, character_primes.contribution(character, hook_review=hook_review))))
    if preface:
        index = next((i for i, m in enumerate(packet) if m["role"] != "system"), len(packet))
        packet.insert(index, {"role": "system", "content": preface})
    # Retain only a digest and the offer receipt for the trusted host; never put
    # those fields into the model prompt or return them to player-facing UI.
    prompt_digest = hooks._digest(json.dumps(packet, ensure_ascii=False, sort_keys=True,
                                             separators=(",", ":"), allow_nan=False))
    response = send(packet)
    receipt = {"response": response, "offer_id": event["offer_id"] if event else None,
               "prompt_digest": prompt_digest}
    if prime is not None:
        receipt["semantic_prime"] = prime  # trusted host only
    if character is not None:
        receipt["character_prime"] = dict(character, hook_review=hook_review)  # host only
    return receipt

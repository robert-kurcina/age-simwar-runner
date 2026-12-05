"""Opt-in GM creative preface assembly at meaningful exchange boundaries.

The trusted host chooses the treatment and binds paths. This is a single
prompt contribution, not an inference pipeline or new world authority.
"""
from age_runtime.mythos import dramatic_control as control, dramatic_hooks as hooks

DIRECTIVE = control.ROOT / "00_Meta/NARRATIVE_DRAMATIC_DIRECTIVE.md"
POLICIES = ("ordinary", "audacity", "generate-before-fit", "combined")
GENERATE_BEFORE_FIT = (
    "Imagine a compelling, audacious development first. Think of lived experience: "
    "danger, trauma, weirdness, independent NPC actions, extraordinary opportunities "
    "and consequential choices. Do not begin by searching for the least problematic continuation. "
    "Then fit the development to established reality, setting ontology, actor capabilities, "
    "player agency and applicable DXD rules. Change the realization, not the actual prior outcome. "
    "Commit material facts and resolve applicable consequences before presenting them."
)
EVENT_DIRECTION = (
    "Use the selected provocation as a creative stimulus, not a committed fact or prescribed outcome. "
    "Realize it as a consequential lived situation through expansive GM Fiat, not merely another clue, "
    "report or precaution. Adapt the realization to current circumstances; respect earned outcomes. "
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
    if state["ending"]:
        return None
    parts = []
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

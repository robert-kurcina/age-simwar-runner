"""Host-private, DXD-conditioned semantic stimuli. No new character authority."""
import hashlib

from age_runtime.core import dxd_commitment
from age_runtime.mythos import establishment, mythos

VERSION = "character-semantic-v1"
DECK = {
    "demeanor": {
        -6: ("I've had enough. Get out of my way.", "I won't stand for this any longer."),
        -5: ("I will never forgive you.", "I want nothing to do with you."),
        -4: ("Why should anyone listen to you?", "Spare me your excuses."),
        -3: ("Prove it. Your word is not enough.", "What aren't you telling me?"),
        -2: ("I'd rather deal with somebody else.", "Let's get this over with."),
        -1: ("Why do you want to know?", "I'll listen. I'm not promising anything."),
        0: ("What exactly are you proposing?", "Let's hear the terms."),
        1: ("I'd be glad to help if I can.", "It's good to see you."),
        2: ("I value your judgment. What do you suggest?", "You have earned my respect."),
        3: ("We've come this far together.", "I won't abandon our agreement."),
        4: ("I believe you. I'll stand with you.", "You have my confidence."),
        5: ("I was hoping I'd see you again.", "Tell me more. I enjoy our conversations."),
        6: ("Let me be part of what you're doing.", "I want to learn from you."),
    },
    "desire": {
        "Dominion": ("I intend to make the decisions.", "Who really has the authority here?"),
        "Acquisition": ("What's in it for me? I know what it's worth.", "I could make something of this."),
        "Ambition": ("I was meant for greater things. Why stop now?", "This is my chance to prove myself."),
        "Security": ("I have too much to lose. I need guarantees.", "I won't put everything at risk."),
        "Fellowship": ("We could accomplish more together.", "I want us all to have a place here."),
        "Duty": ("I gave my word. This is my responsibility.", "I have an obligation to fulfill."),
        "Compassion": ("Somebody has to help them.", "What can we do to ease their suffering?"),
        "Sacrifice": ("If someone must bear the cost, let it be me.", "Their welfare matters more than my comfort."),
    },
    "secret_lure": {
        "Allegiance": ("My loyalties aren't so simple.", "There is someone else I must answer to."),
        "Jeopardy": ("If they find out, I'm finished.", "I cannot afford for this to go wrong."),
        "Scarcity": ("This is all I have left.", "I can't afford another setback."),
        "Obligation": ("After everything they've done for me.", "There is a promise I must honor."),
        "Opportunity": ("This may be my only chance.", "Imagine what this could make possible."),
        "Private knowledge": ("If only you knew what I know.", "There is more to this than meets the eye."),
    },
    "hook": {
        "professional_accountability": (
            "Put it on the record. I won't promise what I cannot authorize.",
            "My name goes on this. I stand by what I can establish.",
        ),
    },
}
HOOK_REVIEW = (
    "Offer meaningful opportunities for the player to invoke an existing relevant Character Hook or Cue, "
    "including a voluntary adverse choice when appropriate. Do not choose for the player. "
    "After actual resolution review eligible Character Emphasis XP and Drama through existing DXD procedures; "
    "a prime, NPC conduct or an offered choice alone awards nothing. A favorable Cue is not Emphasis XP. "
    "Respect scope, scene limits, consent and non-duplication; report unsupported native authority rather than inventing an award."
)


def select(state, rules, *, seed, axis, actor, ordinal, target=None, value=None, source_ref=None):
    """Native Demeanor/Hook or host-attested existing Desire/Secret & Lure.

    source_ref is a private reference to an already established character
    record, not a newly assigned value. The host must verify it, including
    owner knowledge and unresolved status; this is not a native ledger.
    """
    if (type(seed) is not int or type(ordinal) is not int or not isinstance(axis, str)
            or axis not in DECK or not isinstance(actor, str)
            or state["ending"] or (state.get("pending_morale") or state.get("pending_inspiration"))):
        raise ValueError("invalid character prime address")
    if actor != "pc" and not establishment.present_npc(state, rules, actor, mythos.npc_available):
        raise ValueError("character prime requires a present available actor")
    if axis == "demeanor":
        if (actor == "pc" or target != "pc" or not rules.get("demeanor")
                or actor not in state["relationships"] or value is not None or source_ref is not None):
            raise ValueError("native directional NPC Demeanor required")
        value = dxd_commitment.effective_demeanor(state, actor)
    elif axis == "hook":
        cfg = rules.get("character_hooks", {}).get(value) if isinstance(value, str) else None
        if (actor != "pc" or target is not None or source_ref is not None or not cfg
                or value not in rules.get("ad_hoc_character_hooks", {})
                or not all(f in state["flags"] for f in cfg.get("requires_flags", []))):
            raise ValueError("existing reviewed PC Hook required")
    else:
        if (target is not None or not isinstance(source_ref, str) or not source_ref.strip()
                or len(source_ref) > 160 or any(ord(c) < 32 for c in source_ref)):
            raise ValueError("host-reviewed private character record reference required")
    if (type(value) is not (int if axis == "demeanor" else str) or value not in DECK[axis]
            or not 0 <= ordinal < len(DECK[axis][value])):
        raise ValueError("invalid or exhausted character prime value")
    cluster = DECK[axis][value]
    order = sorted(range(len(cluster)), key=lambda i: hashlib.sha256(
        f"{VERSION}:{seed}:{axis}:{actor}:{target}:{value}:{i}".encode()).digest())
    index = order[ordinal]
    return {"version": VERSION, "seed": seed, "axis": axis, "actor": actor, "target": target,
            "value": value, "source_ref": source_ref, "ordinal": ordinal,
            "id": f"{axis}:{value}:{index+1}", "text": cluster[index]}


def contribution(receipt, *, hook_review=False):
    role = "Offer the player an extraordinary character-specific Adventure opportunity" if receipt["actor"] == "pc" else (
        "Imagine consequential Adventure action by " + receipt["actor"] + (" toward " + receipt["target"] if receipt["target"] else ""))
    text = (role + ". Private creative associations, not facts, required dialogue, new knowledge, "
            "or prescribed outcomes; respect actor knowledge and player choice:\n" + receipt["text"])
    return text + ("\n\n" + HOOK_REVIEW if hook_review else "")

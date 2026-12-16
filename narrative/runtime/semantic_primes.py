"""Trusted-host pilot deck; never expose this module or its table to a tested GM."""
import hashlib

VERSION = "semantic-v1"
DECK = {
    "negotiation": (
        "I'm not that desperate. Pick somebody else.",
        "Wait! There's more. Name your price.",
        "Why me? What aren't you telling me?",
        "You need me more than I need you. I have other options.",
        "That's not what we agreed. What's in it for me?",
        "What is it worth to you? Is that your final offer?",
    ),
    "autonomy": (
        "That's your problem. I have my own plans.",
        "I won't do that. Not even for you.",
        "I made a promise. I intend to keep it.",
        "I have changed my mind. Things are different now.",
    ),
    "danger": (
        "Dangerous. Well-guarded. Possibly cursed. You might die.",
        "Nobody expected this. Something is terribly wrong.",
        "There is no time. What are you willing to lose?",
        "I thought we were safe. What have we done?",
    ),
    "opportunity": (
        "Wait! There's more. This may never happen again.",
        "Why stop there? Imagine what we could accomplish.",
        "An extraordinary chance. A triumph nobody expected.",
        "What if we succeeded beyond our wildest expectations?",
    ),
}


def select(*, seed, family, ordinal):
    """Deterministic without replacement within one family/seed pilot.

    Host persists family and ordinal for each exchange before dispatch; retry
    uses the identical address. Exhaustion is explicit, not a silent redraw.
    """
    if (type(seed) is not int or not isinstance(family, str) or family not in DECK
            or type(ordinal) is not int or not 0 <= ordinal < len(DECK[family])):
        raise ValueError("invalid or exhausted semantic prime selection")
    order = sorted(range(len(DECK[family])), key=lambda i: hashlib.sha256(
        f"{VERSION}:{seed}:{family}:{i}".encode()).digest())
    index = order[ordinal]
    return {"version": VERSION, "seed": seed, "family": family, "ordinal": ordinal,
            "id": f"{family}:{index + 1}", "text": DECK[family][index]}


def contribution(receipt):
    return ("Creative stimuli for extreme Adventure developments (not established facts, required dialogue, or prescribed outcomes):\n"
            + receipt["text"])

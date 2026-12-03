"""Non-mechanical, source-authored Vocal Delivery and creation-time helpers."""

DEFAULT = ("Vocal",)
LABELS = (
    "Vocal", "Ruminating", "Loud", "Chatty", "Overshares", "Expansive",
    "Anecdotal", "Garrulous", "Inquisitive", "Opinionated", "Argumentative",
    "Digressive", "Sassy", "Outspoken", "Noisome", "Rude", "Crude",
    "Reticent", "Laconic", "Guarded", "Animated", "Emphatic", "Excitable",
    "Candid", "Curt", "Concise", "Earnest", "Plaintive", "Sardonic", "Indignant",
)

# Avoid opposing extremes in automatically suggested combinations. Explicit
# authored combinations may be contextually intentional and take precedence.
_OPPOSED = (
    ({"Overshares"}, {"Guarded", "Reticent"}),
    ({"Expansive", "Garrulous"}, {"Laconic", "Curt", "Concise"}),
)


def validate(value):
    if (not isinstance(value, list) or not 1 <= len(value) <= 3
            or any(not isinstance(label, str) or label not in LABELS for label in value)
            or len(set(value)) != len(value)):
        raise ValueError("invalid Vocal Delivery: expected one to three distinct known labels")
    return list(value)


def for_npc(story, name):
    """Read only the actor's own characterization; do not expose other source data."""
    for entry in story.get("antagonists", {}).get("key_npcs", []):
        if entry["name"] == name:
            portrayal = entry.get("portrayal", {})
            if "vocal_delivery" in portrayal:
                return validate(portrayal["vocal_delivery"])
            break
    return list(DEFAULT)


def validate_story(story):
    for entry in story.get("antagonists", {}).get("key_npcs", []):
        portrayal = entry.get("portrayal", {})
        if "vocal_delivery" in portrayal:
            validate(portrayal["vocal_delivery"])


def generate(rng):
    """Authoring helper only: caller supplies RNG and persists the returned list."""
    roll = rng.randrange(100)
    count = 1 if roll < 30 else 2 if roll < 80 else 3
    result = list(DEFAULT)
    while len(result) < count:
        pool = [label for label in LABELS if label not in result
                and not any((label in a and any(x in b for x in result))
                            or (label in b and any(x in a for x in result))
                            for a, b in _OPPOSED)]
        result.append(rng.choice(pool))
    return result

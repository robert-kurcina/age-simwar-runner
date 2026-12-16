"""Host-reviewed Scenario composition predicates, never runtime scene vetoes.

Positive tags do not imply powers. A card explicitly declares alternatives
of ANDed capabilities: [[]] is universal, [] is invalid. Unknown capabilities
are not admitted. This is validation of reviewed declarations, not ontology
inference or native mechanical permission.
"""
AXES = frozenset(("genre", "theme", "environment", "institution", "civilization",
                  "technology", "setting", "campaign", "local"))


def _unique_strings(values):
    return (isinstance(values, list)
            and all(isinstance(v, str) and v.strip() == v and v for v in values)
            and len(set(values)) == len(values))


def validate_profile(profile):
    if (not isinstance(profile, dict)
            or set(profile) != {"id", "affordances", "capabilities", "provenance"}
            or not isinstance(profile["id"], str) or not profile["id"].strip()
            or not isinstance(profile["provenance"], str) or not profile["provenance"].strip()
            or not isinstance(profile["affordances"], dict)
            or not profile["affordances"]
            or set(profile["affordances"]) - AXES
            or any(not _unique_strings(v) or not v for v in profile["affordances"].values())
            or not _unique_strings(profile["capabilities"])):
        raise ValueError("invalid reviewed Scenario profile")
    return frozenset(axis + ":" + value for axis, values in profile["affordances"].items()
                     for value in values)


def eligible(profile, card):
    tags = validate_profile(profile)
    if (not isinstance(card, dict)
            or set(card) != {"id", "text", "tags", "requires"}
            or not isinstance(card["id"], str) or not card["id"].strip()
            or not isinstance(card["text"], str) or not card["text"].strip()
            or not _unique_strings(card["tags"])
            or any(":" not in tag or tag.split(":", 1)[0] not in AXES
                   or not tag.split(":", 1)[1].strip() for tag in card["tags"])
            or not isinstance(card["requires"], list) or not card["requires"]
            or any(not _unique_strings(alt) for alt in card["requires"])
            or ([] in card["requires"] and len(card["requires"]) != 1)):
        raise ValueError("invalid reviewed Dramatic Prime")
    return ((not card["tags"] or bool(tags.intersection(card["tags"])))
            and any(set(alt) <= set(profile["capabilities"]) for alt in card["requires"]))

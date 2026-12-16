"""Reviewed, actor-owned opening motivations; no automatic native effects.

Desires and Secrets & Lures use current DXD Core terminology. This opening
brief is not an outcome ledger, a mechanical Cue award, or another actor's
knowledge. Subsequent facts and objectives determine actual developments.
"""
import copy

DESIRES = ("Dominion", "Acquisition", "Ambition", "Security", "Fellowship",
           "Duty", "Compassion", "Sacrifice")
KINDS = ("secret", "lure")


def _text(value, limit):
    return (isinstance(value, str) and bool(value.strip()) and len(value) <= limit
            and not any(ord(c) < 32 for c in value))


def validate(rules):
    if "crucible_drives" not in rules:
        return
    profiles = rules["crucible_drives"]
    if not isinstance(profiles, dict) or not profiles or not set(profiles) <= set(rules["npcs"]):
        raise ValueError("invalid Crucible opening actors")
    ids = set()
    for profile in profiles.values():
        if (not isinstance(profile, dict) or set(profile) != {"desires", "assignments"}
                or not isinstance(profile["desires"], list) or not 0 <= len(profile["desires"]) <= 2
                or not isinstance(profile["assignments"], list) or len(profile["assignments"]) > 8):
            raise ValueError("invalid Crucible opening drives")
        names = set()
        for desire in profile["desires"]:
            if (not isinstance(desire, dict) or set(desire) != {"name", "object"}
                    or not isinstance(desire["name"], str) or desire["name"] not in DESIRES
                    or desire["name"] in names or not _text(desire["object"], 400)):
                raise ValueError("invalid Desire")
            names.add(desire["name"])
        for item in profile["assignments"]:
            if (not isinstance(item, dict) or set(item) != {"id", "kind", "description"}
                    or not _text(item["id"], 80) or item["id"] in ids
                    or not isinstance(item["kind"], str) or item["kind"] not in KINDS
                    or not _text(item["description"], 600)):
                raise ValueError("invalid Secret or Lure")
            ids.add(item["id"])


def for_actor(rules, actor):
    """Only the owner's opening brief; no cross-actor inference or disclosure."""
    return copy.deepcopy(rules.get("crucible_drives", {}).get(actor, {}))


def roll_desire(rng, tone=0):
    """Core adjusted 1D: -2 darker, 0 ordinary, +2 lighter."""
    if type(tone) is not int or tone not in (-2, 0, 2):
        raise ValueError("invalid Desire tone")
    return DESIRES[max(0, min(7, rng.randint(1, 6) + tone))]


def apply_mobility(rules, additions):
    """Reviewed prospective public destinations; ordinary travel still controls."""
    if (not rules.get("crucible_drives") or not rules.get("npc_travel")
            or not rules.get("npc_testimony") or "crucible_mobility" in rules
            or not isinstance(additions, dict) or not additions
            or not set(additions) <= set(rules["crucible_drives"])):
        raise ValueError("invalid reviewed Crucible mobility")
    for actor, locations in additions.items():
        cfg = rules["npcs"][actor]
        old = cfg.get("eligible_locations", [cfg["location"]])
        if (not isinstance(locations, list) or not locations
                or any(not isinstance(loc, str) or loc not in rules["spatial"]["nodes"]
                       or loc in old for loc in locations)
                or len(set(locations)) != len(locations)):
            raise ValueError("invalid Crucible destination")
        cfg["eligible_locations"] = old + locations
    rules["crucible_mobility"] = copy.deepcopy(additions)

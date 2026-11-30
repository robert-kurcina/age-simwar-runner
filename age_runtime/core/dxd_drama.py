"""DXD Book II Drama Dice (vault-sarnalen #217, 009cb52ab896097b4eeaa33408426b1e85db91bb).

Player-only resource. Caller owns actual Scene, Spotlight, session and
qualifying affordance authority. No automatic awards or expenditures.
"""
from age_runtime.core import dxd

PSYCHOLOGY = ("INT", "KNO", "PRE", "POW")
AFFORDANCES = ("emotional_commitment", "inspiration", "character_hook", "leverage")


def capacity(attributes):
    return max(1, *(dxd.attribute_dm(attributes[a]) for a in PSYCHOLOGY))


def initial():
    return {"available": 0, "awards": [], "expenditures": [], "session": 0}


def validate_spend(pool, attributes, primary, amount):
    dxd._int(amount, "Drama expenditure", 0)
    if amount and primary not in PSYCHOLOGY:
        raise ValueError("Drama requires primary Psychology Attribute")
    if amount > pool["available"] or amount > capacity(attributes):
        raise ValueError("Drama expenditure exceeds available capacity")
    return amount


def spend(pool, attributes, primary, amount, reference):
    validate_spend(pool, attributes, primary, amount)
    if not amount:
        return
    if any(e["reference"] == reference for e in pool["expenditures"]):
        raise ValueError("Drama already spent on this Test")
    pool["available"] -= amount
    pool["expenditures"].append({"reference": reference, "amount": amount, "session": pool["session"]})


def award(pool, attributes, *, scene, spotlight, affordance, reference):
    """Caller must verify resolved qualifying provenance and actual Spotlight."""
    if affordance not in AFFORDANCES or not isinstance(spotlight, str) or not spotlight:
        raise ValueError("invalid Drama affordance or Spotlight")
    if type(scene) is not int or scene < 0 or not isinstance(reference, str) or not reference:
        raise ValueError("invalid Drama award provenance")
    if any(e["reference"] == reference for e in pool["expenditures"]):
        return False
    if any(e["scene"] == scene or e["reference"] == reference for e in pool["awards"]):
        return False
    if pool["available"] >= capacity(attributes):
        return False
    pool["available"] += 1
    pool["awards"].append({"scene":scene, "spotlight":spotlight, "affordance":affordance,
                           "reference":reference, "session":pool["session"]})
    return True


def close_session(pool):
    """Explicit game-session boundary, not checkpoint save or restore."""
    lost = pool["available"]
    pool["available"] = 0
    pool["session"] += 1
    return lost

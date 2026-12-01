"""Read-only player-owned capability projection for a curated profile.

No discovery, inventory mutation, eligibility claim or automatic activation.
Only explicit acquired/owned entries are projected; no GM-only input.
"""
from copy import deepcopy
from age_runtime.core import dxd_magic


def project(profile, *, living=None, inventory=None):
    utilities = profile["utilities"]
    entries = []
    for spell in utilities.get("spells", []):
        if not isinstance(spell, dict):
            raise ValueError("structured acquired spell required")
        entries.append({"kind": "spell", "name": spell["name"],
                        "level": spell["level"], "type": spell["type"], "ap": spell["ap"],
                        "possession": "acquired", "availability": "not evaluated",
                        "applicability": "context dependent", "execution_supported": False})
    gear = utilities.get("gear", []) if inventory is None else inventory
    # Legacy Fear profiles have descriptive gear text, not item records.
    if isinstance(gear, list):
        for name in gear:
            if not isinstance(name, str) or not name.strip():
                raise ValueError("invalid owned gear name")
            entries.append({"kind": "gear", "name": name, "possession": "owned",
                            "availability": "not evaluated", "applicability": "context dependent",
                            "execution_supported": False})
    result = {"entries": entries}
    if living is not None:
        dxd_magic._pool(living)
        result["living_mana"] = deepcopy(living)
    return result

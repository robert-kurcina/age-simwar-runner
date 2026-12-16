"""Ordinary Magick Missiles as one reviewed narrative combat Beat.

Book VI: Level 2, 3 AP, three missiles, automatic hit within ZED ORM 1
after valid target acquisition. Book VII allows a single objective Test
instead of separate Hit/Damage Tests in Pure Narrative Combat.
This pilot covers one acquired target within the first ORM, no precise
Damage, Flow, Seeker reacquisition, or exceptional expenditure.
"""
from age_runtime.core import dxd_magic


def validate(rules):
    for cfg in rules.get("danger_beats", {}).values():
        for spec in cfg["approaches"].values():
            if "native_spell" not in spec:
                continue
            if (spec["native_spell"] != "Magick Missiles"
                    or rules.get("native_magic") is not True
                    or type(cfg.get("seconds")) is not int or cfg["seconds"] < 10
                    or not spec.get("requires_flags")
                    or spec.get("test", {}).get("narrative") is not True):
                raise ValueError("invalid reviewed Magick Missiles Beat")
            # Required flags must represent established target acquisition,
            # first-ORM reach and a credible route for the missiles. The
            # authored Test resolves the Beat objective, never automatic hits.


def available(state, spec):
    if "native_spell" not in spec:
        return True
    pc = state["dxd"]
    if spec["native_spell"] != "Magick Missiles" or pc.get("magic", {}).get("living", {}).get("current", 0) < 1:
        return False
    spells = state.get("character_profiles", {}).get("pc", {}).get("utilities", {}).get("spells", [])
    return any(isinstance(s, dict) and s.get("name") == "Magick Missiles"
               and s.get("level") == 2 and s.get("ap") == 3 for s in spells)


def pay(state, action):
    """Debit one reviewed invocation before elapsed Beat activity.

    Called only after normal action/intent validation and local availability.
    Costs survive interrupted or unsuccessful objectives; no hit is inferred.
    """
    if action.get("native_spell") != "Magick Missiles":
        raise ValueError("unsupported narrative Spell")
    pc = state["dxd"]
    magic = pc["magic"]
    result = dxd_magic.invoke_ordinary(magic["living"], {}, pc["concerns"], magic["rads"],
                                       base_ap=3, spell_level=2, flow=0, living_cost=1)
    magic["living"] = result["living"]
    magic["rads"] = result["rads"]
    magic["nonuse_seconds"] = 0
    pc["concerns"] = result["concerns"]
    magic.setdefault("uses", []).append({"spell": "Magick Missiles",
                                        "action": action["id"], "turn": state["turn"],
                                        "started": state["time"], "payment": result["payment"],
                                        "ap": result["ap"], "missiles": 3})

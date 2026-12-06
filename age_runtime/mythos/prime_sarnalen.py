"""PD7a: separate reviewed Seal source inventory and Graen composition.

Not yet admitted to live prime_host. No new ancestry physiology, spells,
mechanical permissions, or fabricated Major NPC properties.
"""
import copy
import json
from pathlib import Path

from age_runtime.mythos import (dramatic_control as native, prime_bindings,
    prime_source_registry as registry, prime_library as lib, prime_decks as decks,
    prime_composition as comp, prime_affordances)

PROFILE = "seal-beneath-city-dxd-qualification"
ACTORS = ("pc","companion","guild","examiner","custodian","purchaser")
SOURCE = Path(__file__).with_name("prime_semantic_seal.json")
SCENARIO = {
    "id": PROFILE,
    "affordances": {"genre":["heroic_science_fantasy"],
        "theme":["discovery","professional_opportunity","competing_claims"],
        "environment":["urban","subterranean"],
        "institution":["guild"],"setting":["sarna_len"]},
    "capabilities":["ordinary_physical","magick","worked_masonry"],
    "provenance":"Seal qualification aeeb97c67dbe72aa2cf6f75e2d7f7c4e483262e1; reviewed prospective scope, not new powers",
}


def opening(checkpoint):
    state,rules,revision = native._snapshot(checkpoint)
    if state["scenario"] != PROFILE or state["history"] or state["ending"]:
        raise ValueError("fresh reviewed Seal opening required")
    if set(state["character_profiles"]) != set(ACTORS):
        raise ValueError("Seal roster changed")
    data=registry.load()
    rows={}
    for actor in ACTORS:
        actual=prime_bindings.instances(state,rules,actor,catalog="sarnalen-traits")
        for row in actual:
            if row["family"] in ("skill","trait"):
                candidates=row["catalog_candidates"]
                if row["value"]["name"]=="Expert > Small Knife":
                    candidates=[c for c in candidates if c=="sarnalen-traits:trait:Expert X > Weapon"]
                if len(candidates)!=1:
                    raise ValueError("unreviewed Seal Trait binding")
                row["catalog_binding"]=candidates[0]
        rows[actor]={"instances":actual,"full_deck_reviewed":actor=="pc"}
    pc=rows["pc"]["instances"]
    heritage=next(r for r in pc if r["family"]=="heritage")
    if heritage["value"]!="Coastal / Cityfolk / Crafting":
        raise ValueError("reviewed Heritage changed")
    pc.remove(heritage)
    for family,value in (("environ","Coastal"),("society","Cityfolk"),("culture","Crafting")):
        candidates=registry.label_candidates(data,family,value)
        selected="sarnalen-creation:"+family+":"+value
        if selected not in candidates:
            raise ValueError("reviewed Heritage binding missing")
        pc.append(dict(heritage,id=family+":"+family,family=family,value=value,
                       catalog_candidates=list(candidates),catalog_binding=selected))
    profile=state["character_profiles"]["pc"]
    if profile["proficiencies"].get("interdisciplinary_electives")!={"§Letters":["Read"]}:
        raise ValueError("reviewed interdisciplinary elective changed")
    # §Letters is the recorded broad group; two specialized Read instances
    # already exist. Do not add another duplicate generic Read elective.
    for spell in profile["utilities"]["spells"]:
        name=spell["name"]
        pc.append({"id":"spell:"+name,"family":"spell","value":name,
                   "locator":"utilities.spells:"+name,"visibility":"host-reviewed",
                   "catalog_candidates":[],"target":None})
    prime_affordances.validate_profile(SCENARIO)
    return {"revision":revision,"actors":rows,"scenario":copy.deepcopy(SCENARIO)}


def records():
    data=json.loads(SOURCE.read_text(encoding="utf-8"))
    if data["version"]!=1:
        raise ValueError("unsupported Seal library")
    result,seen=[],set()
    for group in data["groups"]:
        selector=group["selector"]
        for i,text in enumerate(group["expressions"],1):
            norm=decks._normalized(text)
            if not lib.nonblank(text) or not norm or norm in seen:
                raise ValueError("duplicate Seal expression")
            seen.add(norm)
            identity="semantic:seal:"+lib.digest(selector)+":"+str(i)
            result.append({"id":identity,"kind":"semantic","text":text,
                           "metadata":{"sources":[selector],"role":"owner",
                                       "provenance":data["provenance"]}})
    return result


def compose_graen(checkpoint, *, seed):
    manifest=opening(checkpoint)
    return comp.semantic(records(),manifest["actors"]["pc"]["instances"],seed=seed,owner="pc")

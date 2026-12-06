"""Reviewed Seal source inventory and composition; no new mechanical authority."""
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
    return {"revision":revision,"actors":_structured_instances(state,rules),"scenario":copy.deepcopy(SCENARIO)}


def _structured_instances(state,rules):
    if state["scenario"] != PROFILE or set(state["character_profiles"]) != set(ACTORS):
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
    return rows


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

# Explicitly separate authored narrative sources from structured DXD records.
ROSTER_SOURCE = SOURCE.with_name("prime_semantic_seal_roster.json")
DRAMATIC_SOURCE = SOURCE.with_name("prime_dramatic_seal.json")


def roster_instances(state, rules):
    """Actual structured + authored sources; no new Traits or formal drives.

    Uses the same source data at opening and during future reconciliation.
    The opening-only descriptive secret is not a native live drive ledger.
    """
    if state["scenario"] != PROFILE:
        raise ValueError("reviewed Seal profile required")
    story, loaded_rules = native.mythos.load(PROFILE)
    if native.mythos.digest([story,loaded_rules]) != state["source"] or loaded_rules != rules:
        raise ValueError("Seal source revision mismatch")
    by_name = {row["name"]:row for row in story["antagonists"]["key_npcs"]}
    result = {}
    for actor in ACTORS[1:]:
        rows = prime_bindings.instances(state,rules,actor,catalog="sarnalen-traits")
        name = rules["npcs"][actor]["source_name"]
        source = by_name[name]
        if source["role"] != rules["npcs"][actor]["public_role"]:
            raise ValueError("Seal narrative role mismatch")
        for field in ("role","motivation","secret"):
            value=source[field]
            if not lib.nonblank(value):
                raise ValueError("missing reviewed Seal story source")
            rows.append({"id":"story_"+field+":"+actor,"family":"story_"+field,
                         "value":value,"locator":"story.antagonists.key_npcs:"+name+"."+field,
                         "visibility":"host-reviewed" if field=="role" else "owner-private",
                         "catalog_candidates":[],"target":None})
        result[actor]=rows
    return result


def roster_records():
    data=json.loads(ROSTER_SOURCE.read_text(encoding="utf-8"))
    if data["version"]!=1:
        raise ValueError("unsupported Seal roster library")
    result=records()
    seen={decks._normalized(c["text"]) for c in result}
    ids={c["id"] for c in result}
    for group in data["groups"]:
        selector=group["selector"]
        if set(selector)!={"family","value"}:
            raise ValueError("invalid Seal roster selector")
        for i,text in enumerate(group["expressions"],1):
            norm=decks._normalized(text)
            identity="semantic:seal:roster:"+lib.digest(selector)+":"+str(i)
            if not lib.nonblank(text) or not norm or norm in seen or identity in ids:
                raise ValueError("duplicate Seal roster expression")
            seen.add(norm)
            ids.add(identity)
            result.append({"id":identity,"kind":"semantic","text":text,
                           "metadata":{"sources":[selector],"role":"owner",
                                       "provenance":data["provenance"]}})
    return result


def dramatic_records():
    data=json.loads(DRAMATIC_SOURCE.read_text(encoding="utf-8"))
    if data["version"]!=1:
        raise ValueError("unsupported Seal Dramatic library")
    result,ids,seen=[],set(),set()
    for card in data["cards"]:
        identity,text=card["id"],card["text"]
        norm=decks._normalized(text)
        if not norm or norm in seen or identity in ids or not prime_affordances.eligible(SCENARIO,card):
            raise ValueError("duplicate or incompatible Seal Dramatic Prime")
        seen.add(norm)
        ids.add(identity)
        result.append({"id":identity,"kind":"dramatic","text":text,
                       "metadata":{"tags":card["tags"],"requires":card["requires"],
                                   "provenance":data["provenance"]}})
    return result


def source_instances(state,rules):
    """Reviewed live snapshot; no inference of new story assignments."""
    structured=_structured_instances(state,rules)
    actual=roster_instances(state,rules)
    actual["pc"]=structured["pc"]["instances"]
    return actual


def host_opening(checkpoint):
    manifest=opening(checkpoint)
    state,rules,revision=native._snapshot(checkpoint)
    if revision!=manifest["revision"]:
        raise ValueError("Seal opening changed")
    actual=source_instances(state,rules)
    manifest["actors"]={actor:{"instances":rows} for actor,rows in actual.items()}
    return manifest


def compose_roster(checkpoint):
    manifest=opening(checkpoint)
    state,rules,revision=native._snapshot(checkpoint)
    if revision!=manifest["revision"]:
        raise ValueError("Seal opening changed")
    actual=source_instances(state,rules)
    library=roster_records()+dramatic_records()
    cards={actor:comp.semantic(library,rows,seed=state["seed"],owner=actor)
           for actor,rows in actual.items()}
    cards["scenario"]=comp.dramatic(library,manifest["scenario"],seed=state["seed"],owner="scenario")
    return {"revision":revision,"instances":actual,"cards":cards}

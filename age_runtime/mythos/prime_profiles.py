"""Scenario-independent opt-in Prime composition for verified DXD profiles.

Conservative setting-level scope, not inference of local powers or ownership.
The facilitator supplies a pinned literal library. Missing exact coverage fails
admission; no fabricated Property, automatic catalog alias, or fallback draw.
"""
from pathlib import Path
import json

from age_runtime.mythos import (prime_bindings, prime_affordances,
    prime_library as lib, prime_decks as decks, prime_semantic_library,
    prime_dramatic_library, prime_sarnalen)

SETTINGS = {
    "Fear!": ("core-options", "fear", "science_horror"),
    "Sarna Len": ("sarnalen-traits", "sarna_len", "heroic_science_fantasy"),
}
SOURCE = Path(__file__).with_name("prime_shared_supplement.json")
SHARED = frozenset(("skill", "trait", "age_years", "age_group", "sex", "gender",
    "heritage", "environ", "society", "culture", "species", "lineage", "trade",
    "profession", "professional_rank", "languages", "current_region",
    "current_settlement", "demeanor", "spell", "personality", "descriptor",
    "notable_feature", "blemish", "cultural_affinity", "beliefs"))


def setting(rules):
    if rules.get("resolution") != "dxd" or rules.get("setting") not in SETTINGS:
        raise ValueError("no reviewed setting scope for composed Primes")
    return SETTINGS[rules["setting"]]


def actors(state):
    roster = set(state.get("character_profiles", {}))
    if "pc" not in roster or not roster - {"pc"} <= set(state["npcs"]):
        raise ValueError("actual structured Prime roster required")
    return tuple(sorted(roster))


def sources(state, rules):
    catalog, _, _ = setting(rules)
    result = {}
    for actor in actors(state):
        rows = prime_bindings.instances(state, rules, actor, catalog=catalog)
        for spell in state["character_profiles"][actor]["utilities"].get("spells", []):
            if not isinstance(spell, dict) or not lib.nonblank(spell.get("name")):
                raise ValueError("structured acquired spell required")
            name = spell["name"]
            rows.append({"id": "spell:"+name, "family": "spell", "value": name,
                         "locator": "utilities.spells:"+name, "visibility": "host-reviewed",
                         "catalog_candidates": [], "target": None})
        result[actor] = rows
    return result


def manifest(state, rules, revision):
    _, name, genre = setting(rules)
    scenario = {"id": state["scenario"], "affordances": {"genre": [genre], "setting": [name]},
                "capabilities": ["ordinary_physical"],
                "provenance": "setting-scope-v1; verified scenario source "+state["source"]}
    prime_affordances.validate_profile(scenario)
    return {"revision": revision, "actors": {a: {"instances": rows}
            for a, rows in sources(state, rules).items()}, "scenario": scenario}


def records(setting_name):
    """Reusable reviewed literal records, not a deck or a scenario assignment."""
    if setting_name not in SETTINGS:
        raise ValueError("no reviewed Prime library for setting")
    old = (prime_semantic_library.records() if setting_name == "Fear!"
           else prime_sarnalen.roster_records())
    result = [c for c in old if all(s["family"] in SHARED
                                  for s in c["metadata"]["sources"])]
    # Private assignment IDs and scenario-specific Hooks are not portable.
    result += prime_dramatic_library.records() + prime_sarnalen.dramatic_records()
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    if data["version"] != 1:
        raise ValueError("unsupported shared Prime library")
    seen = set()
    for family, value, expressions in data["semantic"] if setting_name == "Fear!" else []:
        selector = {"family": family, "value": value}
        for i, text in enumerate(expressions, 1):
            key = (lib.digest(selector), decks._normalized(text))
            if not lib.nonblank(text) or not key[1] or key in seen:
                raise ValueError("invalid shared Semantic expression")
            seen.add(key)
            result.append({"id": "semantic:shared:"+key[0]+":"+str(i), "kind": "semantic", "text": text,
                           "metadata": {"sources": [selector], "role": "owner", "provenance": data["provenance"]}})
    for i, text in enumerate(data["dramatic"], 1):
        if not lib.nonblank(text) or not decks._normalized(text):
            raise ValueError("invalid shared Dramatic expression")
        result.append({"id": "dramatic:shared:"+str(i), "kind": "dramatic", "text": text,
                       "metadata": {"tags": [], "requires": [["ordinary_physical"]], "provenance": data["provenance"]}})
    return result

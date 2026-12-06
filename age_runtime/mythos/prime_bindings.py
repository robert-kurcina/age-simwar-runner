"""Host-private actual source instances, not inferred character assignments.

Catalog candidates are not alias or ownership authority. Read current native
proficiencies, not stale starting profiles. Opening drives are explicitly
labelled as opening records; subsequent fulfillment needs reviewed lifecycle.
"""
from age_runtime.core import dxd_commitment
from age_runtime.mythos import dramatic_control, prime_source_registry as registry


def trait_candidates(data, name, catalog):
    # Keep specialization value intact in the instance; match the base label
    # only for candidate discovery. Never automatically select an alias.
    base = name.split(">", 1)[0].strip().strip("[]").casefold()
    return [e["id"] for e in data["entries"]
            if e["source"] == catalog and e["family"] == "trait"
            and e["label"].split(">", 1)[0].strip().strip("[]").removesuffix(" X").strip().casefold() == base]


def from_checkpoint(checkpoint, actor, *, catalog="core-options"):
    state, rules, revision = dramatic_control._snapshot(checkpoint)
    return {"revision": revision, "actor": actor,
            "instances": instances(state, rules, actor, catalog=catalog)}


def instances(state, rules, actor, *, catalog="core-options"):
    data = registry.load()
    if catalog not in ("core-options", "sarnalen-traits"):
        raise ValueError("unknown reviewed Trait catalog")
    if actor not in state.get("character_profiles", {}):
        raise ValueError("actual character profile required")
    profile = state["character_profiles"][actor]
    native = state["dxd"] if actor == "pc" else state["npcs"][actor]
    result = []

    def add(family, key, value, locator, *, private=False, candidates=(), target=None):
        if value is None or value == "" or value == [] or value == {}:
            return
        result.append({"id": family + ":" + key, "family": family,
                       "value": value, "locator": locator,
                       "visibility": "owner-private" if private else "host-reviewed",
                       "catalog_candidates": list(candidates), "target": target})

    for family, field in (("skill", "skills"), ("trait", "traits" if actor == "pc" else "dxd_traits")):
        for name, value in sorted(native.get(field, {}).items()):
            level = value.get("level") if isinstance(value, dict) else value
            if type(level) is not int or level <= 0:
                continue
            add(family, name, {"name": name, "level": level}, field + ":" + name,
                candidates=trait_candidates(data, name, catalog))
    # Only explicitly recorded properties. Heritage string remains exactly as
    # recorded, not split into Environ/Society/Culture by guesswork.
    for section, fields in (
        ("background", ("age_years", "age_group", "sex", "gender", "heritage",
                        "environ", "society", "culture", "personality", "descriptor",
                        "notable_feature", "blemish", "tragedy_seed", "beliefs",
                        "cultural_affinity", "current_region", "current_settlement")),
        ("intrinsics", ("species", "lineage", "trade", "profession", "professional_rank")),
        ("proficiencies", ("languages",)),
    ):
        for field in fields:
            value = profile.get(section, {}).get(field)
            add(field, field, value, section + "." + field,
                private=field in ("beliefs", "tragedy_seed", "sex", "gender"))
    if actor != "pc" and rules.get("demeanor") and actor in state.get("relationships", {}):
        add("demeanor", "pc", dxd_commitment.effective_demeanor(state, actor),
            "native:effective_demeanor", target="pc")
    # These are opening assignments, not a claim that an objective is still
    # active. Deck admission must reconcile actual fulfillment/disclosure.
    drives = rules.get("crucible_drives", {}).get(actor, {})
    for desire in drives.get("desires", []):
        add("desire", desire["name"], desire, "opening:crucible_drives",
            private=True, candidates=registry.label_candidates(data, "desire", desire["name"]))
    for item in drives.get("assignments", []):
        add(item["kind"], item["id"], item, "opening:crucible_drives", private=True)
    if actor == "pc":
        for key, cfg in sorted(rules.get("character_hooks", {}).items()):
            if all(flag in state["flags"] for flag in cfg.get("requires_flags", [])):
                add("hook", key, cfg["fact"], "rules:character_hooks", private=True)
    if len({item["id"] for item in result}) != len(result):
        raise ValueError("duplicate actual source instance")
    return result

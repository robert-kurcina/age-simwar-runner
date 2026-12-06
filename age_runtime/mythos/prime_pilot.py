"""Private, reviewed opening scope for the Second Whistle deck pilot."""
from age_runtime.mythos import dramatic_control, prime_bindings, prime_affordances

PROFILE = "second-whistle-dxd-epistemic"
ACTORS = ("pc", "helen", "merritt", "voss", "vale")
SKILLS = {
    "Athletics": "Athletics X",
    "Craft > Mill maintenance": "Craft X > Tradecraft | Goods",
    "Discipline": "Discipline X",
    "Engineer": "Engineer X > Category",
    "Labor > Textile work": "Labor X > Field | Region",
    "Leadership": "Leadership X",
    "Medic": "Medic X > Type",
    "Medic > First aid": "Medic X > Type",
    "Office": "Office X > Office | Region",
    "Persuade": "Persuade X",
    "Science": "Science X > Field",
}
UNKNOWN = ("environ", "society", "culture", "sex", "gender", "beliefs",
           "descriptor", "notable_feature", "blemish", "tragedy_seed")
SCENARIO = {
    "id": PROFILE,
    "affordances": {
        "genre": ["science_horror"], "theme": ["rescue", "labor_conflict", "betrayal"],
        "environment": ["industrial"], "institution": ["mill", "medicine"],
        "setting": ["fear"],
    },
    "capabilities": ["ordinary_physical", "industrial_machinery", "alien_biology",
                     "acoustic_mimicry"],
    "provenance": ("campaigns/mythos/second-whistle-trial.json@bf86863b127b01cefe89e8ad8cf86a536905793b; "
                   "docs/fear-mystery-doctrine.md@7ff5f69c2afd3b698764330dc59d216c52cf3136; "
                   "reviewed prospective pilot scope, not new canon"),
}


def opening(checkpoint):
    state, rules, revision = dramatic_control._snapshot(checkpoint)
    if state["scenario"] != PROFILE or state["history"] or state["ending"]:
        raise ValueError("fresh Second Whistle epistemic opening required")
    if set(state.get("character_profiles", {})) != set(ACTORS):
        raise ValueError("pilot roster changed")
    result = {}
    for actor in ACTORS:
        rows = prime_bindings.instances(state, rules, actor)
        for row in rows:
            if row["family"] == "skill":
                name = row["value"]["name"]
                if name not in SKILLS:
                    raise ValueError("unreviewed pilot Skill")
                selected = "core-options:trait:" + SKILLS[name]
                if selected not in row["catalog_candidates"]:
                    raise ValueError("pilot source binding changed")
                row["catalog_binding"] = selected
            elif row["family"] == "trait":
                raise ValueError("unreviewed pilot Trait")
            elif row["family"] == "desire":
                if len(row["catalog_candidates"]) != 1:
                    raise ValueError("unreviewed pilot Desire")
                row["catalog_binding"] = row["catalog_candidates"][0]
        result[actor] = {"instances": rows,
                         "unknown": [f for f in UNKNOWN if not any(r["family"] == f for r in rows)]}
    import copy
    prime_affordances.validate_profile(SCENARIO)
    return {"revision": revision, "actors": result, "scenario": copy.deepcopy(SCENARIO)}

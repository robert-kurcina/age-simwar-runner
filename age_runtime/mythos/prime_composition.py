"""Host-side, deterministic, coverage-first composition of reviewed literal Primes.

Semantic metadata: sources is a list of exact {family,value} selectors.
Skills/Traits use the actual specialized name, Desires use the name,
Secrets/Lures use the private assignment ID. Other values are exact native
values. No inference or automatic broadening. Dramatic metadata uses tags
and requires as in prime_affordances. Full decks require 100 distinct texts.
"""
from age_runtime.mythos import prime_affordances as affordances, prime_decks as decks, prime_library as library

MINIMUM = 100
TARGET = 120


def _selector(row):
    family, value = row["family"], row["value"]
    if family in ("skill", "trait", "desire"):
        value = value["name"]
    elif family in ("secret", "lure"):
        value = value["id"]
    return {"family": family, "value": value}


def _ordered(records, seed, owner):
    return sorted(records, key=lambda c: (library.digest(["compose-v1",seed,owner,c["id"]]),c["id"]))


def _cards(chosen):
    return [{"id": library.digest([c["id"],bindings]), "prime": c["id"], "bindings": bindings}
            for c,bindings in chosen]


def _finish(chosen, candidates, required, target):
    used = {decks._normalized(c["text"]) for c,_ in chosen}
    counts = {k: 0 for k in required}
    for _,bindings in chosen:
        for key in bindings:
            counts[key] += 1
    remaining = [(c,b) for c,b in candidates if decks._normalized(c["text"]) not in used]
    while len(chosen) < max(target,len(required)) and remaining:
        # Equal representation by source instance, not by library size.
        index = min(range(len(remaining)), key=lambda i: (
            min((counts[k] for k in remaining[i][1]), default=max(counts.values(),default=0)),i))
        c,b = remaining.pop(index)
        norm = decks._normalized(c["text"])
        if norm in used:
            continue
        chosen.append((c,b))
        used.add(norm)
        for key in b:
            counts[key] += 1
    if len(chosen) < MINIMUM:
        raise ValueError(f"full deck shortage: {len(chosen)}/{MINIMUM} distinct compatible Primes")
    return _cards(chosen)


def semantic(records, instances, *, seed, owner, target=TARGET, retain=()):
    if type(seed) is not int or type(target) is not int or target < MINIMUM or not library.nonblank(owner):
        raise ValueError("invalid full deck address")
    required = {r["id"]: _selector(r) for r in instances}
    if not required or len(required) != len(instances):
        raise ValueError("distinct actual source instances required")
    options = {k: [] for k in required}
    for c in _ordered(records,seed,owner):
        if c["kind"] != "semantic":
            continue
        selectors = c["metadata"].get("sources")
        if not isinstance(selectors,list) or not selectors or any(not isinstance(s,dict) or set(s)!={"family","value"} for s in selectors):
            raise ValueError("reviewed semantic selectors required")
        if not decks._normalized(c["text"]):
            raise ValueError("empty normalized Prime")
        for key,selector in required.items():
            if selector in selectors:
                options[key].append(c)
    # Bipartite matching over normalized text (not library ID) guarantees a
    # distinct coverage card for each instance if any such matching exists.
    matched = {}
    retained = []
    covered, fixed = set(), set()
    for card in retain:
        bindings = card['bindings']
        if len(bindings) != 1 or bindings[0] not in options:
            continue
        key = bindings[0]
        record = next((c for c in options[key] if c['id'] == card['prime']), None)
        if record is None:
            continue
        norm = decks._normalized(record['text'])
        if norm in fixed or _cards([(record,[key])])[0] != card:
            raise ValueError('invalid retained semantic identity')
        fixed.add(norm)
        covered.add(key)
        retained.append((record,[key]))

    def assign(key, seen):
        for c in options[key]:
            norm = decks._normalized(c["text"])
            if norm in seen or norm in fixed:
                continue
            seen.add(norm)
            if norm not in matched or assign(matched[norm][0],seen):
                matched[norm] = (key,c)
                return True
        return False
    missing = []
    for key in sorted(set(required)-covered,key=lambda k:(len(options[k]),k)):
        if not assign(key,set()):
            missing.append(key)
    if missing:
        raise ValueError("distinct coverage shortage: " + ", ".join(missing))
    chosen = retained + [(c,[key]) for key,c in matched.values()]
    candidates = [(c,[key]) for key in sorted(required) for c in options[key]]
    return _finish(chosen,candidates,required,target)


def dramatic(records, profile, *, seed, owner, target=TARGET):
    if type(seed) is not int or type(target) is not int or target < MINIMUM or not library.nonblank(owner):
        raise ValueError("invalid full deck address")
    required = affordances.validate_profile(profile)
    candidates = []
    for c in _ordered(records,seed,owner):
        if c["kind"] != "dramatic":
            continue
        card = {"id":c["id"],"text":c["text"],"tags":c["metadata"].get("tags"),
                "requires":c["metadata"].get("requires")}
        if affordances.eligible(profile,card):
            candidates.append((c,sorted(required.intersection(card["tags"]))))
    chosen, covered, used = [], set(), set()
    while required - covered:
        eligible = [(c,b) for c,b in candidates if decks._normalized(c["text"]) not in used]
        if not eligible:
            raise ValueError("Affordance coverage shortage: "+", ".join(sorted(required-covered)))
        c,b = max(eligible,key=lambda cb:len(set(cb[1])-covered))
        if not set(b)-covered:
            raise ValueError("Affordance coverage shortage: "+", ".join(sorted(required-covered)))
        chosen.append((c,b))
        covered.update(b)
        used.add(decks._normalized(c["text"]))
    return _finish(chosen,candidates,required,target)

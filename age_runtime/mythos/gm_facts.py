"""GM-established descriptive world facts, not an event simulator or native effect API.

The GM establishes meaning and plausibility. The runtime records identity,
chronology, provenance and explicit knowledge; it does not infer semantics.
"""
import copy
import re


def _text(value, limit):
    if not isinstance(value, str) or not value.strip() or len(value) > limit or any(ord(c) < 32 for c in value):
        raise ValueError("invalid GM fact text")
    return value.strip()


def _actors(state, values, *, nonempty=False):
    allowed = {"pc", *state["npcs"], *state.get("incidental_people", {})}
    if (not isinstance(values, list) or (nonempty and not values)
            or any(not isinstance(a, str) or a not in allowed for a in values)
            or len(values) != len(set(values))):
        raise ValueError("invalid GM fact knowledge scope")
    return sorted(values)


def _index(state):
    return {item["id"]: item for item in state.get("gm_facts", [])}


def pc_unaware(state):
    """Confirmed unconsciousness or sleep, not a general inference from Injury."""
    from age_runtime.core import dxd_injury
    pc = state["dxd"]
    injury = pc.get("injury")
    return (pc.get("activity", {}).get("status") == "asleep"
            or pc.get("hitpoints", {}).get("unconscious", False)
            or bool(injury and dxd_injury.projection(injury)["status"] == "coma"))


def record(state, rules, request):
    required = {"id", "location", "description", "basis", "known_by"}
    if (not isinstance(request, dict) or not required <= set(request)
            or set(request) - required - {"supersedes"}):
        raise ValueError("invalid GM fact fields")
    identity = request["id"]
    records = _index(state)
    if (not isinstance(identity, str) or not re.fullmatch(r"fact:[a-z][a-z0-9_-]{0,63}", identity)
            or identity in records):
        raise ValueError("invalid or duplicate GM fact identity")
    location = request["location"]
    if location is not None and (not isinstance(location, str) or location not in rules["locations"]):
        raise ValueError("unknown GM fact location")
    known = _actors(state, request["known_by"])
    if "pc" in known and (pc_unaware(state)
                            or location not in (None, state["location"])):
        raise ValueError("establish remote or unperceived fact privately, then record earned disclosure")
    item = {"id": identity, "location": location,
            "description": _text(request["description"], 1200),
            "basis": _text(request["basis"], 600),
            "known_by": known, "at": state["time"], "turn": state["turn"],
            "source": "gm_fiat"}
    if "supersedes" in request:
        old = request["supersedes"]
        if (not isinstance(old, str) or old not in records
                or any(e.get("supersedes") == old for e in records.values())):
            raise ValueError("GM fact supersession requires current fact")
        item["supersedes"] = old
    # Lazy initialization preserves existing checkpoint shapes and source pins.
    state.setdefault("gm_facts", []).append(item)


def disclose(state, rules, request):
    if not isinstance(request, dict) or set(request) != {"id", "known_by", "basis"}:
        raise ValueError("invalid GM fact disclosure")
    identity = request["id"]
    item = _index(state).get(identity) if isinstance(identity, str) else None
    if item is None:
        raise ValueError("unknown GM fact")
    audience = _actors(state, request["known_by"], nonempty=True)
    if set(audience) & set(item["known_by"]):
        raise ValueError("GM fact already known to actor")
    if "pc" in audience and pc_unaware(state):
        raise ValueError("unaware PC cannot receive disclosure")
    basis = _text(request["basis"], 600)
    item["known_by"] = sorted(set(item["known_by"]) | set(audience))
    item.setdefault("disclosures", []).append({"known_by": audience, "basis": basis,
                                               "at": state["time"], "turn": state["turn"],
                                               "location": state["location"]})


def projection(state, *, actor=None):
    """GM full record or strictly actor-known history; no secret status leak.

    Supersession describes a later fact/change, not deletion of past history.
    An actor unaware of the successor retains their last-known circumstances.
    """
    records = state.get("gm_facts", [])
    if actor is None:
        visible = records
    else:
        visible = [e for e in records if actor in e["known_by"]]
    ids = {e["id"] for e in visible}
    # Link the nearest known predecessor without revealing hidden intermediate IDs.
    all_records = _index(state)
    predecessors = {}
    for item in visible:
        predecessor = item.get("supersedes")
        while predecessor is not None and predecessor not in ids:
            predecessor = all_records[predecessor].get("supersedes")
        if predecessor is not None:
            predecessors[item["id"]] = predecessor
    successors = {previous: identity for identity, previous in predecessors.items()}
    result = []
    for item in visible:
        if actor is None:
            entry = copy.deepcopy(item)
        else:
            entry = {k: item[k] for k in ("id", "description", "location", "at", "turn")}
            if item["id"] in predecessors:
                entry["supersedes"] = predecessors[item["id"]]
        if item["id"] in successors:
            entry["superseded_by"] = successors[item["id"]]
        result.append(entry)
    return result


def context(state, *, compact=False):
    records = projection(state)
    if not compact:
        return records
    # Keep recent and current local facts; full history remains queryable.
    local = [e for e in records if e["location"] == state["location"] and "superseded_by" not in e]
    selected = {e["id"] for e in records[-12:] + local[-12:]}
    return [e for e in records if e["id"] in selected]

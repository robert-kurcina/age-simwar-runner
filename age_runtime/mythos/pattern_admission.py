"""Bounded authoring composition, not an in-play mutation interface."""
import copy
from datetime import datetime

from age_runtime.mythos import pattern_compiler as compiler, pattern_validation


def _fields(value, fields):
    if not isinstance(value, dict) or set(value) != set(fields):
        raise ValueError("invalid generated binding fields")


def _flags(value):
    if not isinstance(value, list) or len(value) > 8:
        raise ValueError("invalid generated flag list")
    result = [compiler._identifier(x) for x in value]
    if len(set(result)) != len(result):
        raise ValueError("duplicate generated flag")
    return result


def _location(rules, value):
    if value not in rules["locations"]:
        raise ValueError("unknown generated location")
    return value


def _npc(rules, npc, location):
    if npc is None:
        return
    profile = rules["npcs"].get(compiler._identifier(npc))
    if not profile or location not in profile.get("eligible_locations", [profile.get("location")]):
        raise ValueError("unknown or unavailable generated participant")


def compile_generation(base, generation):
    """Compile one instance of each pattern onto a reviewed native base.

    New factual producers are restricted to dated events and certain local
    observations/conversations. Operator review of their fictional truth,
    NPC capabilities and chronology remains mandatory. No arbitrary Tests,
    rules overlays, resource effects or executable text.
    """
    _fields(generation, ("events", "evidence", "patterns", "precaution", "rescue", "inquiry"))
    if base.get("setting") != "Fear!" or not base.get("activity"):
        raise ValueError("generated slice requires reviewed Fear activity base")
    rules = copy.deepcopy(base)
    for key, limit in (("events", 8), ("evidence", 16), ("patterns", 3)):
        value = generation[key]
        if not isinstance(value, list) or not 1 <= len(value) <= limit:
            raise ValueError("invalid generated collection")
    patterns = {}
    for item in generation["patterns"]:
        _fields(item, ("kind", "binding"))
        kind = item["kind"]
        if kind not in ("catastrophe", "rescue", "betrayal") or kind in patterns:
            raise ValueError("one instance of each supported pattern required")
        patterns[kind] = item["binding"]
    if set(patterns) != {"catastrophe", "rescue", "betrayal"}:
        raise ValueError("all three patterns required")
    occupied = {a["id"] for a in rules["actions"]}
    event_ids = {e["id"] for e in rules.get("events", [])}
    writers = {flag for record in pattern_validation._producers(rules) for flag in record[4]}

    def new_grants(values):
        grants = _flags(values)
        if not grants or writers.intersection(grants):
            raise ValueError("generated producer collision")
        writers.update(grants)
        return grants

    for event in generation["events"]:
        _fields(event, ("id", "at", "grant"))
        key = compiler._identifier(event["id"])
        if key in event_ids:
            raise ValueError("generated event identity collision")
        event_ids.add(key)
        at = datetime.fromisoformat(event["at"])
        if not datetime.fromisoformat(rules["start"]) <= at <= datetime.fromisoformat(rules["end"]):
            raise ValueError("generated event outside horizon")
        rules.setdefault("events", []).append({"id": key, "at": at.isoformat(),
                                               "grant": new_grants(event["grant"])})
    for item in generation["evidence"]:
        fields = ("id", "label", "location", "npc", "minutes",
                  "requires_flags", "excludes_flags", "grant", "discovery")
        _fields(item, fields + (("neutral_inquiry",) if "neutral_inquiry" in item else ()))
        key = compiler._identifier(item["id"])
        if key in occupied:
            raise ValueError("generated action identity collision")
        occupied.add(key)
        location = _location(rules, item["location"])
        _npc(rules, item["npc"], location)
        minutes = item["minutes"]
        if type(minutes) is not int or not 1 <= minutes <= 60:
            raise ValueError("invalid generated action duration")
        required, excluded = _flags(item["requires_flags"]), _flags(item["excludes_flags"])
        if set(required) & set(excluded):
            raise ValueError("contradictory evidence prerequisites")
        action = {"id": key, "label": compiler._text(item["label"]), "location": location,
                  "minutes": minutes, "interval_seconds": 60, "activity": "active",
                  "requires_flags": required, "excludes_flags": excluded,
                  "grant": new_grants(item["grant"]), "discovery": compiler._text(item["discovery"])}
        if item["npc"] is not None:
            action["npc"] = item["npc"]
        if "neutral_inquiry" in item:
            inquiry = item["neutral_inquiry"]
            _fields(inquiry, ("outcome_flag", "negative_observation"))
            if item["npc"] is None:
                raise ValueError("neutral evidence requires an available informant")
            action["neutral_inquiry"] = {
                "outcome_flag": compiler._identifier(inquiry["outcome_flag"]),
                "negative_observation": compiler._text(inquiry["negative_observation"])}
        rules["actions"].append(action)

    catastrophe, rescue, betrayal = (patterns[k] for k in ("catastrophe", "rescue", "betrayal"))
    # Validate binding shape before reading semantic fields.
    compiler.compile_catastrophe(catastrophe, locations=rules["locations"])
    compiler.compile_rescue(rescue)
    compiler.compile_betrayal(betrayal, npcs=rules["npcs"])
    action = compiler.compile_precaution_action(catastrophe, generation["precaution"], rules=rules)
    rules["actions"].append(action)
    beat = compiler.compile_rescue_beat(rescue, generation["rescue"], rules=rules)
    rules.setdefault("danger_beats", {}).update(beat)
    from age_runtime.core import dxd_modifiers
    pc = rules["dxd"]
    for spec in [action["test"]] + [method["test"] for cfg in beat.values()
                                    for method in cfg["approaches"].values()]:
        try:
            dxd_modifiers.gather(pc["attributes"], pc["skills"], pc.get("traits", {}), spec)
        except (KeyError, ValueError) as exc:
            raise ValueError("generated method lacks native character capability") from exc

    inquiry = generation["inquiry"]
    _fields(inquiry, ("id", "location", "label", "minutes", "known", "positive", "negative"))
    key = compiler._identifier(inquiry["id"])
    if key in {a["id"] for a in rules["actions"]}:
        raise ValueError("generated inquiry identity collision")
    location = _location(rules, inquiry["location"])
    _npc(rules, betrayal["recipient"], location)
    if type(inquiry["minutes"]) is not int or not 1 <= inquiry["minutes"] <= 60:
        raise ValueError("invalid generated inquiry duration")
    known = new_grants([inquiry["known"]])
    rules["actions"].append({"id": key, "npc": betrayal["recipient"], "location": location,
        "label": compiler._text(inquiry["label"]), "minutes": inquiry["minutes"],
        "interval_seconds": 60, "activity": "active", "requires_flags": [betrayal["confidence"]],
        "grant": known, "discovery": compiler._text(inquiry["positive"]),
        "concern_success": {"stress": 2},
        "neutral_inquiry": {"outcome_flag": betrayal["breached"],
                            "negative_observation": compiler._text(inquiry["negative"])}})
    clocks = pattern_validation.compose(rules, generation["patterns"])
    rules.setdefault("event_clocks", {}).update(clocks)
    records = pattern_validation._producers(rules)
    reachable = pattern_validation._reachable(records)
    for item in generation["evidence"]:
        if not set(item["requires_flags"] + item["excludes_flags"]) <= reachable:
            raise ValueError("unbound generated evidence prerequisite")
    # Generated private reports and outcomes cannot advertise themselves
    # through the public action menu. A neutral local inquiry is allowed
    # to check the rescue complication at completion.
    private = {betrayal["breached"], rescue["received"], rescue["dispatched"],
               rescue["complication"], rescue["safe_return"], rescue["recovered"]}
    for item in generation["evidence"]:
        if private.intersection(item["requires_flags"] + item["excludes_flags"]):
            raise ValueError("private outcome cannot gate public evidence")
        if "neutral_inquiry" in item and item["neutral_inquiry"]["outcome_flag"] != rescue["complication"]:
            raise ValueError("unsupported generated neutral evidence outcome")
    return rules

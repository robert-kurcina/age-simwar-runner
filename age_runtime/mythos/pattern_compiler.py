"""Authoring-only compilation of bounded dramatic patterns.

Outputs ordinary Event Clock definitions. No new execution authority,
state, scheduler, native Test selection or admission permissions.
"""
import re


def _identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-z][a-z0-9_]{0,79}", value):
        raise ValueError("invalid pattern identifier")
    return value


def _text(value, limit=500):
    if not isinstance(value, str) or not value.strip() or len(value) > limit or any(ord(c) < 32 for c in value):
        raise ValueError("invalid pattern text")
    return value


def _seconds(value):
    if type(value) is not int or not 1 <= value <= 7 * 86400:
        raise ValueError("invalid pattern duration")
    return value


def compile_catastrophe(binding, *, locations, existing_clock_ids=()):
    """Compile two clocks using distinct semantic flag bindings.

    External hazard and agreement must be produced by existing scenario
    authority. The caller must separately validate producers, timing,
    intervention reachability and observation semantics before admission.
    """
    fields = {"id", "hazard", "agreement", "effective", "disaster", "additional_losses",
              "precaution", "failure"}
    if not isinstance(binding, dict) or set(binding) != fields:
        raise ValueError("invalid catastrophe binding fields")
    prefix = _identifier(binding["id"])
    hazard, agreement, effective, disaster = (
        _identifier(binding[k]) for k in ("hazard", "agreement", "effective", "disaster"))
    losses = binding["additional_losses"]
    if not isinstance(losses, list) or len(losses) > 8:
        raise ValueError("invalid catastrophe losses")
    flags = [hazard, agreement, effective, disaster] + [_identifier(x) for x in losses]
    if len(set(flags)) != len(flags):
        raise ValueError("catastrophe semantic roles must be distinct")
    precaution, failure = binding["precaution"], binding["failure"]
    common = {"name", "source", "seconds"}
    if not isinstance(precaution, dict) or set(precaution) != common:
        raise ValueError("invalid precaution binding")
    if not isinstance(failure, dict) or set(failure) != common | {"observation", "location"}:
        raise ValueError("invalid failure binding")
    location = _text(failure["location"], 120)
    if location not in locations:
        raise ValueError("unknown catastrophe location")
    precaution_id, failure_id = prefix + "_precaution", prefix + "_failure"
    if set((precaution_id, failure_id)) & set(existing_clock_ids):
        raise ValueError("generated clock identity collision")
    return {
        precaution_id: {
            "name": _text(precaution["name"]), "source": _text(precaution["source"]),
            "segments": 1, "interval_seconds": _seconds(precaution["seconds"]),
            "requires_flags": [agreement], "grant": [effective],
        },
        failure_id: {
            "name": _text(failure["name"]), "source": _text(failure["source"]),
            "segments": 1, "interval_seconds": _seconds(failure["seconds"]),
            "requires_flags": [hazard], "excludes_flags": [effective],
            "grant": [disaster, *losses], "observation": _text(failure["observation"]),
            "visibility": {"locations": [location]},
        },
    }


def compile_rescue(binding, *, existing_clock_ids=()):
    """Compile a report, dispatch, bounded exposure and independent rescue.

    The external hazard flag must classify the route at or before dispatch,
    and cannot first be granted later for this search instance. This is a
    binding obligation for the admission validator, not proven here.
    Actual warning receipt (not sending) is an external monotonic flag.
    Complication must mature strictly before ordinary return.
    """
    fields = {"id", "trigger", "received", "deferred", "dispatched",
              "hazard", "warning_received", "complication", "safe_return",
              "recovered", "report", "dispatch", "exposure", "return", "rescue"}
    if not isinstance(binding, dict) or set(binding) not in (fields, fields | {"dynamic_hazard"}):
        raise ValueError("invalid rescue binding fields")
    dynamic = binding.get("dynamic_hazard", False)
    if type(dynamic) is not bool:
        raise ValueError("invalid dynamic route binding")
    prefix = _identifier(binding["id"])
    roles = ("trigger", "received", "deferred", "dispatched", "hazard",
             "warning_received", "complication", "safe_return", "recovered")
    flags = {key: _identifier(binding[key]) for key in roles}
    if len(set(flags.values())) != len(flags):
        raise ValueError("rescue semantic roles must be distinct")

    def clock(stage, requires, excludes, grant):
        spec = binding[stage]
        if not isinstance(spec, dict) or set(spec) != {"name", "source", "seconds"}:
            raise ValueError("invalid rescue stage binding")
        result = {"name": _text(spec["name"]), "source": _text(spec["source"]),
                  "segments": 1, "interval_seconds": _seconds(spec["seconds"]),
                  "requires_flags": [flags[k] for k in requires],
                  "grant": [flags[grant]]}
        if excludes:
            result["excludes_flags"] = [flags[k] for k in excludes]
        return result

    # A dynamic hazard can become real during the journey, or never arise.
    # Ordinary return remains possible without that realized cause.
    result = {
        prefix + "_report": clock("report", ["trigger"], [], "received"),
        prefix + "_dispatch": clock("dispatch", ["received"], ["deferred"], "dispatched"),
        prefix + "_complication": clock("exposure", ["dispatched", "hazard"],
                                        ["warning_received", "safe_return"], "complication"),
        prefix + "_return": clock("return", ["dispatched"], ["complication"], "safe_return"),
        prefix + "_rescue": clock("rescue", ["complication"], ["recovered"], "recovered"),
    }
    # For a dispatch-time hazardous route, complication precedes the return.
    # A warning received before complication prevents that complication.
    # No automatic inference that sending equals receipt.
    if result[prefix + "_complication"]["interval_seconds"] >= result[prefix + "_return"]["interval_seconds"]:
        raise ValueError("exposure must mature before ordinary return")
    if dynamic:
        # At a simultaneous boundary, the ordinary return wins: completed
        # exposure must precede return, rather than strand a returned party.
        # Existing clock execution uses snapshot eligibility, so the
        # compiler binds an explicit completion priority for this pair.
        result[prefix + "_complication"]["completion_after"] = [prefix + "_return"]
    if set(result) & set(existing_clock_ids):
        raise ValueError("generated clock identity collision")
    return result


def compile_betrayal(binding, *, npcs, existing_clock_ids=()):
    """Compile private, delayed breach of an established confidence.

    An authored decision is represented by the required confidence flag.
    Optional restraint must be an actual committed intervention flag, not
    an inferred change of heart. Recipient, terms and motive are reviewed
    authoring bindings; they do not grant epistemic access. An external
    earned disclosure action must establish player knowledge separately.
    """
    fields = {"id", "confidence", "breached", "restrained", "confidant",
              "recipient", "terms", "motive", "scope", "transmission"}
    if not isinstance(binding, dict) or set(binding) != fields:
        raise ValueError("invalid betrayal binding fields")
    prefix = _identifier(binding["id"])
    confidence, breached = (_identifier(binding[k]) for k in ("confidence", "breached"))
    restrained = binding["restrained"]
    flags = [confidence, breached]
    if restrained is not None:
        flags.append(_identifier(restrained))
    if len(set(flags)) != len(flags):
        raise ValueError("betrayal semantic roles must be distinct")
    confidant, recipient = (_identifier(binding[k]) for k in ("confidant", "recipient"))
    if confidant == recipient or confidant not in npcs or recipient not in npcs:
        raise ValueError("betrayal requires distinct reviewed NPCs")
    for key in ("terms", "motive", "scope"):
        _text(binding[key])
    transmission = binding["transmission"]
    if not isinstance(transmission, dict) or set(transmission) != {"name", "source", "seconds"}:
        raise ValueError("invalid betrayal transmission")
    key = prefix + "_breach"
    if key in existing_clock_ids:
        raise ValueError("generated clock identity collision")
    clock = {"name": _text(transmission["name"]), "source": _text(transmission["source"]),
             "segments": 1, "interval_seconds": _seconds(transmission["seconds"]),
             "requires_flags": [confidence], "grant": [breached]}
    if restrained is not None:
        clock["excludes_flags"] = [restrained]
    return {key: clock}


def compile_precaution_action(pattern, binding, *, rules):
    """Bounded native persuasion intervention, not arbitrary Test authoring.

    The evidence flag must be earned by a reviewed existing action.
    A successful Test commits agreement, not effective precaution.
    The generated label is independent of private catastrophe flags.
    """
    fields = {"npc", "location", "evidence", "label", "agreement_text",
              "failure_text", "minutes"}
    if not isinstance(binding, dict) or set(binding) != fields:
        raise ValueError("invalid precaution action binding")
    clocks = compile_catastrophe(pattern, locations=rules["locations"])
    prefix = pattern["id"]
    key = prefix + "_intervene"
    if any(a["id"] == key for a in rules["actions"]):
        raise ValueError("generated action identity collision")
    npc = _identifier(binding["npc"])
    location = _text(binding["location"], 120)
    if npc not in rules.get("npcs", {}) or location not in rules["locations"]:
        raise ValueError("unknown precaution participant or location")
    profile = rules["npcs"][npc]
    if location not in profile.get("eligible_locations", [profile.get("location")]):
        raise ValueError("precaution participant unavailable at location")
    evidence = _identifier(binding["evidence"])
    if evidence in {pattern["hazard"], pattern["agreement"], pattern["effective"],
                    pattern["disaster"], *pattern["additional_losses"]}:
        raise ValueError("precaution requires distinct earned evidence")
    producers = [a for a in rules["actions"] if evidence in a.get("grant", [])]
    if not producers or any(pattern["hazard"] not in a.get("requires_flags", [])
                            or not a.get("discovery") for a in producers):
        raise ValueError("precaution evidence needs reviewed hazard observation")
    for group in ("events", "encounter_table"):
        if any(evidence in item.get("grant", []) for item in rules.get(group, [])):
            raise ValueError("precaution evidence has non-observation producer")
    if any(evidence in item.get("grant", []) for item in rules.get("event_clocks", {}).values()):
        raise ValueError("precaution evidence has non-observation producer")
    minutes = binding["minutes"]
    if type(minutes) is not int or not 1 <= minutes <= 60:
        raise ValueError("invalid precaution action duration")
    if minutes * 60 + clocks[prefix + "_precaution"]["interval_seconds"] >= clocks[prefix + "_failure"]["interval_seconds"]:
        raise ValueError("precaution cannot beat failure even without travel")
    return {
        "id": key, "label": _text(binding["label"]), "location": location,
        "minutes": minutes, "interval_seconds": 60, "activity": "active", "npc": npc,
        "requires_flags": [evidence],
        "test": {"attribute": "PRE", "skill": "Persuade", "tn": 7,
                 "significance": "important", "decision": True, "interaction": "ordinary"},
        "grant": [pattern["agreement"]],
        "discovery": _text(binding["agreement_text"]),
        "failure_observation": _text(binding["failure_text"]),
    }


def compile_rescue_beat(pattern, binding, *, rules):
    """Compile one bounded rescue objective with a reviewed native method.

    The first slice uses coordination from a relatively safe approach.
    Physical danger is optional through a separately reviewed native Beat
    template; do not derive Injury from narrative intensity.
    """
    import copy
    fields = {"location", "evidence", "objective", "stakes", "terrain",
              "objects", "description", "success_text", "failure_text",
              "reviewed_danger"}
    if not isinstance(binding, dict) or set(binding) != fields:
        raise ValueError("invalid rescue intervention binding")
    compile_rescue(pattern)
    key = "beat:" + pattern["id"] + "_assist"
    if key in rules.get("danger_beats", {}) or any(a["id"] == key for a in rules["actions"]):
        raise ValueError("generated rescue identity collision")
    location = _text(binding["location"], 120)
    if location not in rules["locations"]:
        raise ValueError("unknown rescue location")
    evidence = _identifier(binding["evidence"])
    if evidence in {pattern[k] for k in ("trigger", "received", "deferred", "dispatched",
                   "hazard", "warning_received", "complication", "safe_return", "recovered")}:
        raise ValueError("rescue requires distinct local evidence")
    from age_runtime.mythos import pattern_validation
    producers = [r for r in pattern_validation._producers(rules) if evidence in r[4]]
    actions = {a["id"]: a for a in rules["actions"]}
    # Prove a bounded chain of mandatory successful observations. Every
    # producer of each intermediate flag must carry the same causal basis.
    # An optional requires_any_flags dependency is not a proof.
    records = pattern_validation._producers(rules)

    def grounded(flag, visited):
        if flag == pattern["complication"]:
            return True
        if flag in visited or len(visited) >= 8:
            return False
        sources = [r for r in records if flag in r[4]]
        return bool(sources) and all(
            kind == "action"
            and flag in actions[aid].get("grant", [])
            and flag not in actions[aid].get("grant_failure", [])
            and actions[aid].get("discovery")
            and any(grounded(req, visited | {flag}) for req in required)
            for kind, aid, required, _, _ in sources)

    if (not grounded(evidence, set()) or
            any(kind != "action" or actions[aid].get("location") != location
                for kind, aid, _, _, _ in producers)):
        raise ValueError("rescue evidence requires earned local observation")
    objects = binding["objects"]
    if not isinstance(objects, list) or not 1 <= len(objects) <= 8:
        raise ValueError("invalid rescue objects")
    objects = [_text(obj, 120) for obj in objects]
    if 60 >= pattern["rescue"]["seconds"]:
        raise ValueError("rescue cannot finish before independent assistance")
    method = {"description": _text(binding["description"]),
              "test": {"attribute": "INT", "skill": "Reasoning", "tn": 10,
                       "significance": "important", "decision": True, "narrative": True}}
    approaches = {"coordinate": method}
    reviewed = binding["reviewed_danger"]
    if reviewed is not None:
        # A trusted authored method, not arbitrary candidate mechanics.
        if not isinstance(reviewed, dict) or set(reviewed) != {"beat", "approach", "description", "success_text", "failure_text"}:
            raise ValueError("invalid reviewed rescue danger binding")
        source = rules.get("danger_beats", {}).get(reviewed["beat"], {})
        spec = source.get("approaches", {}).get(reviewed["approach"])
        if (not isinstance(spec, dict) or source.get("location") != location
                or source.get("seconds") != 60 or not rules.get("native_injury_lifecycle")
                or not rules.get("native_injury")
                or spec.get("allow_incapacity") is not True
                or type(spec.get("resolved_injury_on_dof")) is not int
                or spec["resolved_injury_on_dof"] <= 0
                or spec.get("test", {}).get("attribute") != "REF"
                or spec.get("test", {}).get("narrative") is not True):
            raise ValueError("unsupported reviewed rescue danger method")
        # Copy only reviewed native physical consequence and Test fields;
        # never copy source-specific flags, NPC Injury or special effects.
        direct = {k: copy.deepcopy(spec[k]) for k in
                  ("test", "allow_incapacity", "resolved_injury_on_dof", "morale_on_injury",
                   "concern_failure") if k in spec}
        direct.update(description=_text(reviewed["description"]),
                      success_observation=_text(reviewed["success_text"]),
                      failure_observation=_text(reviewed["failure_text"]))
        approaches["enter"] = direct
    return {key: {
        "location": location, "requires_flags": [pattern["complication"], evidence],
        "excludes_flags": [pattern["recovered"]],
        "objective": _text(binding["objective"]), "stakes": _text(binding["stakes"]),
        "terrain": _text(binding["terrain"]), "objects": objects, "seconds": 60,
        "approaches": approaches, "grant": [pattern["recovered"]], "grant_failure": [],
        "concern_failure": {"stress": 1},
        "success_observation": _text(binding["success_text"]),
        "failure_observation": _text(binding["failure_text"]),
    }}

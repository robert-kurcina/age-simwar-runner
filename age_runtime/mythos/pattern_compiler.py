"""Authoring-only compilation of a bounded preventable catastrophe.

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

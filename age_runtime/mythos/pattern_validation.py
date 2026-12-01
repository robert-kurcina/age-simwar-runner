"""Bounded offline composition checks for generated clock patterns.

Not a world-state solver. The existing runtime remains authoritative.
No admission, execution, inferred actor knowledge or automatic repair.
"""
import copy
from datetime import datetime, timedelta

from age_runtime.mythos import events, pattern_compiler


def _producers(rules):
    """Explicit flag producers, with positive dependencies only.

    Deliberately excludes arbitrary model establishment and implicit native
    effects. Failure grants are possible, not guaranteed. Alternatives
    are conservatively overapproximated for structural reachability.
    """
    records = []

    def add(kind, key, spec, *, inherited=()):
        required = set(inherited) | set(spec.get("requires_flags", []))
        if spec.get("neutral_inquiry"):
            required.add(spec["neutral_inquiry"]["outcome_flag"])
        any_of = set(spec.get("requires_any_flags", []))
        grants = set(spec.get("grant", [])) | set(spec.get("grant_failure", []))
        if grants:
            records.append((kind, key, required, any_of, grants))

    for event in rules.get("events", []):
        # Dated events grant world flags regardless of observation scope.
        add("event", event["id"], event)
    for action in rules["actions"]:
        add("action", action["id"], action)
    for encounter in rules.get("encounter_table", []):
        add("encounter", encounter["id"], encounter)
    for key, clock in rules.get("event_clocks", {}).items():
        add("clock", key, clock)
    for key, beat in rules.get("danger_beats", {}).items():
        for method, approach in beat["approaches"].items():
            # Approaches may override the Beat's grants.
            spec = dict(beat, **approach)
            add("beat", key + ":" + method, spec,
                inherited=beat.get("requires_flags", []))
    return records


def _reachable(records):
    known = set()
    while True:
        updated = known | {flag for _, _, required, any_of, grants in records
                           if required <= known and (not any_of or any_of & known)
                           for flag in grants}
        if updated == known:
            return known
        known = updated


def _check_fixed_route(rules, records, binding, catastrophes):
    """Sufficient, intentionally narrow proof of dispatch-time stability.

    Hazard classification comes exclusively from dated events no later
    than the earliest dated trigger. Other trigger producers are rejected
    for this slice, rather than assuming absence of a late hazard.
    """
    dated = {event["id"]: datetime.fromisoformat(event["at"])
             for event in rules.get("events", [])}
    def times(flag):
        sources = [(kind, key) for kind, key, _, _, grants in records
                   if flag in grants]
        if not sources or any(kind != "event" for kind, _ in sources):
            raise ValueError("rescue route and trigger require dated producers")
        return [dated[key] for _, key in sources]
    trigger_at = min(times(binding["trigger"]))
    hazard = binding["hazard"]
    # A generated catastrophe can classify a later route, but only when
    # its failure deadline necessarily passes before the dated search trigger.
    # A prevented failure never grants the disaster flag.
    if hazard in catastrophes:
        catastrophe = catastrophes[hazard]
        expected = catastrophe["id"] + "_failure"
        sources = [(kind, key) for kind, key, _, _, grants in records if hazard in grants]
        if sources != [("clock", expected)]:
            raise ValueError("dependent rescue requires exclusive catastrophe producer")
        deadline = max(times(catastrophe["hazard"])) + timedelta(
            seconds=catastrophe["failure"]["seconds"])
        if deadline >= trigger_at:
            raise ValueError("catastrophe classification must settle before search trigger")
    elif max(times(hazard)) > trigger_at:
        raise ValueError("rescue hazard classification may occur after trigger")


def compose(rules, instances):
    """Return validated clock additions without mutating caller's source.

    Only this compiler's three binding types are accepted. Existing
    catalog rules are reviewed inputs, not arbitrary candidate overlays.
    A generated output may feed another pattern's input. Duplicate
    writers are rejected except an explicitly gated assisted recovery.
    """
    if not isinstance(instances, list) or not 1 <= len(instances) <= 16:
        raise ValueError("invalid pattern instance count")
    result = {}
    ids = set()
    rescue_pairs = set()
    recoveries = {}
    original = rules.get("event_clocks", {})
    for instance in instances:
        if not isinstance(instance, dict) or set(instance) != {"kind", "binding"}:
            raise ValueError("invalid pattern instance")
        kind, binding = instance["kind"], instance["binding"]
        if not isinstance(binding, dict):
            raise ValueError("invalid pattern binding")
        prefix = pattern_compiler._identifier(binding.get("id"))
        if prefix in ids:
            raise ValueError("duplicate pattern identity")
        ids.add(prefix)
        occupied = set(original) | set(result)
        if kind == "catastrophe":
            clocks = pattern_compiler.compile_catastrophe(
                binding, locations=rules["locations"], existing_clock_ids=occupied)
        elif kind == "rescue":
            clocks = pattern_compiler.compile_rescue(binding, existing_clock_ids=occupied)
            rescue_pairs.add(frozenset((prefix + "_complication", prefix + "_return")))
            recoveries[binding["recovered"]] = (prefix + "_rescue", binding["complication"])
        elif kind == "betrayal":
            clocks = pattern_compiler.compile_betrayal(
                binding, npcs=rules.get("npcs", {}), existing_clock_ids=occupied)
        else:
            raise ValueError("unsupported pattern kind")
        result.update(clocks)

    merged = copy.deepcopy(rules)
    merged.setdefault("event_clocks", {}).update(result)
    events.validate(merged)
    records = _producers(merged)
    known = _reachable(records)
    for key, cfg in result.items():
        # Positive prerequisites and blocking flags must have possible
        # explicit producers; no unbound implicit truth.
        for flag in cfg.get("requires_flags", []) + cfg.get("excludes_flags", []):
            if flag not in known:
                raise ValueError("missing or cyclic flag producer: " + flag)
        for flag in cfg["grant"]:
            if flag in cfg.get("requires_flags", []):
                raise ValueError("self-dependent generated clock")
            for kind, other, required, _, grants in records:
                if flag not in grants or (kind == "clock" and other == key):
                    continue
                if (recoveries.get(flag, (None, None))[0] == key
                        and kind in ("action", "beat")
                        and recoveries[flag][1] in required):
                    continue
                raise ValueError("conflicting generated flag producer: " + flag)

    catastrophes = {i["binding"]["disaster"]: i["binding"]
                    for i in instances if i["kind"] == "catastrophe"}
    for instance in instances:
        if instance["kind"] == "rescue":
            _check_fixed_route(merged, records, instance["binding"], catastrophes)

    # Two mutually excluding timed outcomes cannot generally be proved
    # exclusive under snapshot eligibility. Only the bounded rescue pair
    # has a sufficient timing proof, checked above.
    all_clocks = merged["event_clocks"]
    for key, cfg in result.items():
        for other, candidate in all_clocks.items():
            if other == key or not candidate.get("interval_seconds"):
                continue
            if (set(cfg["grant"]) & set(candidate.get("excludes_flags", []))
                    and set(candidate["grant"]) & set(cfg.get("excludes_flags", []))
                    and frozenset((key, other)) not in rescue_pairs):
                raise ValueError("unproved mutually exclusive clock outcomes")
    return copy.deepcopy(result)

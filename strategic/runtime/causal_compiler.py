"""Offline candidate preparation; no runtime authority or automatic admission."""
from copy import deepcopy
from strategic.runtime import runner, reserve_accounting


def compile_causal_pattern(scenario, stages):
    """Return a validated copy with explicitly bound, dated causal stages.

    Each stage has native event fields plus after (earlier producer IDs).
    An after reference requires a shared producer output/consumer condition,
    not guaranteed completion. Conditions are evaluated by the native engine.
    """
    runner.validate(scenario)
    if not scenario.get("matrix_effects") or not (
            scenario.get("reserve_accounts") or scenario.get("stock_accounts")):
        raise ValueError("requires an accounted matrix")
    if not isinstance(stages, list) or not stages:
        raise ValueError("nonempty causal stages required")
    result = deepcopy(scenario)
    existing = result.setdefault("dependent_events", [])
    properties = result["matrix_properties"]
    owned = reserve_accounting.keys(result) | {
        a["key"] for a in result.get("stock_accounts", {}).values()}
    compiled = []
    dependencies = {}
    for stage in stages:
        if not isinstance(stage, dict) or set(stage) != {
                "id", "minute", "participant", "requires", "updates", "after"}:
            raise ValueError("invalid causal stage fields")
        event = deepcopy({k: v for k, v in stage.items() if k != "after"})
        after = stage["after"]
        if (not isinstance(after, list) or
                any(not isinstance(x, str) or not x for x in after) or
                len(set(after)) != len(after)):
            raise ValueError("invalid causal references")
        compiled.append(event)
        # Validate each native event before accessing its structured fields.
        result["dependent_events"] = existing + compiled
        runner.validate(result)
        dependencies[event["id"]] = after
        for condition in event["requires"]:
            key = condition["key"]
            threshold = condition.get("at_least", condition.get("at_most"))
            if key not in properties or key in owned:
                raise ValueError("causal guard must be a bounded non-account condition")
            bounds = properties[key]
            if not bounds["minimum"] <= threshold <= bounds["maximum"]:
                raise ValueError("causal threshold outside domain")
        for key, delta in event["updates"].items():
            if key in owned:
                raise ValueError("causal stage cannot write owned accounts")
            bounds = properties[key]
            if abs(delta) > bounds["maximum"] - bounds["minimum"]:
                raise ValueError("causal update exceeds domain span")

    all_events = existing + compiled
    producers = {e["id"]: e for e in all_events}
    new_ids = set(dependencies)
    for event in compiled:
        reads = {c["key"] for c in event["requires"]}
        for ref in dependencies[event["id"]]:
            producer = producers.get(ref)
            if (producer is None or producer["minute"] >= event["minute"] or
                    not reads.intersection(producer["updates"])):
                raise ValueError("causal reference requires earlier bound producer")
    for i, left in enumerate(all_events):
        for right in all_events[i + 1:]:
            if left["minute"] != right["minute"] or not (
                    {left["id"], right["id"]} & new_ids):
                continue
            lr = {c["key"] for c in left["requires"]}
            rr = {c["key"] for c in right["requires"]}
            lw, rw = set(left["updates"]), set(right["updates"])
            if lw & (rr | rw) or rw & lr:
                raise ValueError("ambiguous same-boundary causal binding")
    return result

"""Bounded strategic consequences of successfully accounted orders.

Effects represent authored net changes to non-resource world properties, not
LLM-supplied mutations. Independent orders can reinforce or oppose one another.
All effects aggregate before bounds are applied, eliminating submission bias.
"""
from collections import defaultdict
from age_runtime.core.reserve_accounting import keys as reserve_keys, _change

_SUCCESS = frozenset({"reserved", "spent", "released", "consumed",
                      "stock_transferred", "stock_expended"})


def validate(s):
    if not any(k in s for k in ("matrix_properties", "matrix_effects", "matrix_requirements")):
        return
    props, effects = s.get("matrix_properties"), s.get("matrix_effects")
    if not isinstance(props, dict) or not props or not isinstance(effects, dict) or not effects:
        raise ValueError("matrix requires properties and effects")
    actions = set(s.get("reserve_actions", {})) | set(s.get("stock_actions", {}))
    if not actions:
        raise ValueError("matrix effects require accounted orders")
    protected = reserve_keys(s) | {a["key"] for a in s.get("stock_accounts", {}).values()}
    protected |= {e["key"] for e in s["events"]}
    protected |= {k for e in s.get("dependent_events", []) for k in e["updates"]}
    for key, spec in props.items():
        if (key not in s["initial"] or key in protected or not isinstance(spec, dict)
                or set(spec) != {"minimum", "maximum"}
                or any(type(v) is not int for v in spec.values())
                or not spec["minimum"] <= s["initial"][key] <= spec["maximum"]):
            raise ValueError("invalid or overlapping matrix property")
    for action, changes in effects.items():
        if (action not in actions or not isinstance(changes, dict) or not changes
                or any(k not in props or type(v) is not int or not v for k, v in changes.items())):
            raise ValueError("invalid authored matrix effect")
        actor = s["action_catalog"][action]["actors"][0]
        profile = s["actors"][actor]
        if any(k not in profile.get("visible_keys", []) or profile.get("report_delay_minutes", {}).get(k, 0)
               for k in changes):
            raise ValueError("effect target must be currently observable by acting faction")


    requirements = s.get("matrix_requirements", {})
    if not isinstance(requirements, dict):
        raise ValueError("invalid matrix requirements")
    for action, predicates in requirements.items():
        if action not in actions or not isinstance(predicates, dict) or not predicates:
            raise ValueError("requirements need an accounted action and conditions")
        actor = s["action_catalog"][action]["actors"][0]
        profile = s["actors"][actor]
        for key, rule in predicates.items():
            # Only currently observable bounded conditions may gate orders.
            # This excludes resource balances and hidden rival intentions.
            if (key not in props or key not in profile.get("visible_keys", [])
                    or profile.get("report_delay_minutes", {}).get(key, 0)
                    or not isinstance(rule, dict) or set(rule) != {"comparison", "threshold"}
                    or rule["comparison"] not in ("at_least", "at_most", "equal")
                    or type(rule["threshold"]) is not int
                    or not props[key]["minimum"] <= rule["threshold"] <= props[key]["maximum"]):
                raise ValueError("invalid or unobservable matrix requirement")


def requirements(s, values, action):
    """Evaluate authored positional/capability conditions on one snapshot."""
    result = []
    for key, rule in s.get("matrix_requirements", {}).get(action, {}).items():
        value, threshold = values[key], rule["threshold"]
        comparison = rule["comparison"]
        met = {"at_least": value >= threshold, "at_most": value <= threshold,
               "equal": value == threshold}[comparison]
        result.append({"property": key, "comparison": comparison,
                       "threshold": threshold, "value": value, "met": met})
    return result


def eligible_orders(s, state, reviewed):
    """Reject ineligible orders before any debit; all see opening conditions."""
    eligible = []
    for record in reviewed:
        checks = requirements(s, state["values"], record["action"])
        if checks:
            record["matrix_requirements"] = checks
        if any(not row["met"] for row in checks):
            record["fulfillment"] = "matrix_prerequisite_unmet"
        else:
            eligible.append(record)
    return eligible


def resolve(s, state, minute, reviewed):
    effects = s.get("matrix_effects", {})
    totals = defaultdict(int)
    for record in reviewed:
        changes = effects.get(record["action"])
        if changes is None or record.get("fulfillment") not in _SUCCESS:
            continue
        for key, delta in changes.items():
            totals[key] += delta
        # An accounted intervention may be opposed or saturated; this records
        # its contribution, not a promise that the desired outcome occurred.
        record["matrix_contribution"] = dict(changes)
    for key, delta in sorted(totals.items()):
        spec = s["matrix_properties"][key]
        before = state["values"][key]
        after = max(spec["minimum"], min(spec["maximum"], before + delta))
        _change(state, minute, "matrix:" + str(minute), key, after - before)

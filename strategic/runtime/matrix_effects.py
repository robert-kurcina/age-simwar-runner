"""Bounded strategic consequences of successfully accounted orders.

Effects represent authored net changes to non-resource world properties, not
LLM-supplied mutations. Independent orders can reinforce or oppose one another.
All effects aggregate before bounds are applied, eliminating submission bias.
"""
from collections import defaultdict
from strategic.runtime.reserve_accounting import keys as reserve_keys, _change

_SUCCESS = frozenset({"reserved", "spent", "released", "consumed",
                      "stock_transferred", "stock_expended"})


def validate(s):
    if not any(k in s for k in ("matrix_properties", "matrix_effects", "matrix_requirements", "matrix_permissions")):
        return
    props, effects = s.get("matrix_properties"), s.get("matrix_effects")
    if not isinstance(props, dict) or not props or not isinstance(effects, dict) or not effects:
        raise ValueError("matrix requires properties and effects")
    actions = set(s.get("reserve_actions", {})) | set(s.get("stock_actions", {}))
    if not actions:
        raise ValueError("matrix effects require accounted orders")
    protected = reserve_keys(s) | {a["key"] for a in s.get("stock_accounts", {}).values()}
    protected |= {e["key"] for e in s["events"]}
    # Validated dependent events share bounds in the explicit post-order phase.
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


    permissions = s.get("matrix_permissions", {})
    if not isinstance(permissions, dict):
        raise ValueError("invalid matrix permission bindings")
    for action, ids in permissions.items():
        if (action not in actions or not isinstance(ids, list) or not ids
                or any(not isinstance(pid, str) for pid in ids)
                or len(set(ids)) != len(ids)):
            raise ValueError("invalid matrix permission binding")
        actor = s["action_catalog"][action]["actors"][0]
        for pid in ids:
            term = s.get("permission_terms", {}).get(pid)
            if not s.get("dynamic_negotiation") or not term or term["grantee"] != actor:
                raise ValueError("matrix permission requires exact grantee authority")
        if s.get("reserve_actions", {}).get(action, {}).get("operation") == "release":
            raise ValueError("permission cannot prevent release of own capacity")


def permission_checks(s, state, action, resolution_minute):
    """Consent must remain active through execution (expiry is exclusive)."""
    result = []
    for pid in s.get("matrix_permissions", {}).get(action, []):
        term = s["permission_terms"][pid]
        active = next((p for p in state.get("negotiations", {}).values()
                       if p.get("permission") == pid and p["status"] == "active"
                       and p["due_minute"] > resolution_minute), None)
        result.append({"permission": pid, "issuer": term["issuer"],
                       "grantee": term["grantee"], "resolution_minute": resolution_minute,
                       "met": active is not None,
                       **({"proposal": active["id"], "due_minute": active["due_minute"]}
                          if active is not None else {})})
    return result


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


def eligible_orders(s, state, reviewed, resolution_minute=None):
    """Reject ineligible orders before any debit; all see opening conditions."""
    if resolution_minute is None:
        resolution_minute = min(state["minute"] + s["turn_minutes"], s["end_minute"])
    eligible = []
    for record in reviewed:
        checks = requirements(s, state["values"], record["action"])
        if checks:
            record["matrix_requirements"] = checks
        permissions = permission_checks(s, state, record["action"], resolution_minute)
        if permissions:
            record["matrix_permissions"] = permissions
        if any(not row["met"] for row in permissions):
            record["fulfillment"] = "matrix_permission_unmet"
        elif any(not row["met"] for row in checks):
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

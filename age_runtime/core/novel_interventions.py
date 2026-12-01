"""Referee-reviewed, one-interval matrix interventions.

Use existing owned accounts and actor-visible properties. The authored
capability envelope limits each proposed effect to magnitudes/directions
already demonstrated by that actor. This is a conservative admission rule,
not a calibrated cost-effect model or a grant of new institutional authority.
"""
from copy import deepcopy


def requirement_implies(proposed, authored, bounds):
    """Every feasible value admitted by the proposed guard satisfies the authored guard.

    Guards are single predicates per property over the same bounded integer
    domain. No assumption about the current value or other properties.
    Missing guards are rejected even for tautologies to preserve provenance.
    """
    if proposed is None:
        return False

    def interval(rule):
        lo, hi = bounds["minimum"], bounds["maximum"]
        threshold = rule["threshold"]
        if rule["comparison"] == "at_least":
            lo = max(lo, threshold)
        elif rule["comparison"] == "at_most":
            hi = min(hi, threshold)
        else:
            lo, hi = max(lo, threshold), min(hi, threshold)
        return lo, hi

    low, high = interval(proposed)
    required_low, required_high = interval(authored)
    return required_low <= low <= high <= required_high


def specification(s, actor, command):
    if not s.get("matrix_effects") or actor not in s.get("actors", {}):
        raise ValueError("novel order requires a matrix participant")
    if not isinstance(command, dict) or set(command) != {
            "id", "intent", "rationale", "funding", "effects", "requirements"}:
        raise ValueError("invalid reviewed intervention fields")
    for key, limit in (("id", 128), ("intent", 2000), ("rationale", 2000)):
        value = command[key]
        if not isinstance(value, str) or not value.strip() or len(value) > limit:
            raise ValueError("invalid reviewed intervention " + key)
    funding = command["funding"]
    if not isinstance(funding, dict) or set(funding) != {"kind", "account", "amount"}:
        raise ValueError("invalid intervention funding")
    kind, account, amount = funding["kind"], funding["account"], funding["amount"]
    if kind not in ("reserve", "stock") or not isinstance(account, str) or type(amount) is not int or amount <= 0:
        raise ValueError("invalid intervention expenditure")
    owned = s.get(kind + "_accounts", {}).get(account)
    if not owned or owned["owner"] != actor:
        raise ValueError("intervention requires an owned account")
    if kind == "reserve" and amount > owned["capacity"]:
        raise ValueError("intervention exceeds reserve capacity")

    # Require a relevant authored spending capability on the same account.
    # Use the strongest matching authored contribution for each direction.
    # Preserve all requirements of any selected capability, conservatively.
    candidates = []
    for name, effects in s["matrix_effects"].items():
        if s["action_catalog"][name]["actors"] != [actor]:
            continue
        # Until novel orders can carry exact permission bindings, they may
        # not derive capability or expenditure envelope from gated actions.
        if name in s.get("matrix_permissions", {}):
            continue
        cost = s.get(kind + "_actions", {}).get(name)
        if cost is None:
            continue
        if kind == "reserve":
            if cost["account"] != account or cost["operation"] != "spend":
                continue
        elif cost["source"] != account or cost["destination"] is not None:
            continue
        candidates.append((name, effects, cost["amount"]))
    effects, requirements = command["effects"], command["requirements"]
    if not isinstance(effects, dict) or not effects or not isinstance(requirements, dict):
        raise ValueError("invalid intervention effects or requirements")
    profile = s["actors"][actor]
    def visible(key):
        return (key in s["matrix_properties"] and key in profile.get("visible_keys", [])
                and not profile.get("report_delay_minutes", {}).get(key, 0))
    for key, rule in requirements.items():
        if (not visible(key) or not isinstance(rule, dict)
                or set(rule) != {"comparison", "threshold"}
                or rule["comparison"] not in ("at_least", "at_most", "equal")
                or type(rule["threshold"]) is not int
                or not s["matrix_properties"][key]["minimum"] <= rule["threshold"] <= s["matrix_properties"][key]["maximum"]):
            raise ValueError("invalid intervention prerequisite")

    for key, delta in effects.items():
        if not visible(key) or type(delta) is not int or not delta:
            raise ValueError("invalid or unobservable intervention effect")
        if not any(key in changes and changes[key] * delta > 0
                   and abs(changes[key]) >= abs(delta) and price <= amount
                   and all(requirement_implies(requirements.get(k), rule, s['matrix_properties'][k]) for k, rule in
                           s.get("matrix_requirements", {}).get(name, {}).items())
                   for name, changes, price in candidates):
            raise ValueError("effect outside authored spending capability")
    # Prevent bundling arbitrarily many full-strength effects for one cheap
    # expenditure: a single authored capability must cover total magnitude
    # per unit of expenditure (integer comparison, no floating point).
    magnitude = sum(abs(v) for v in effects.values())
    if not any(magnitude * price <= amount * sum(abs(v) for v in changes.values())
               for _, changes, price in candidates):
        raise ValueError("intervention exceeds authored expenditure envelope")
    return deepcopy(command)


def overlay(s, records):
    """Temporary catalog for existing resolvers, never a new scenario identity."""
    novel = [r for r in records if r.get("origin") in ("novel", "model") and "intervention" in r]
    if not novel:
        return s
    result = dict(s)
    for key in ("action_catalog", "reserve_actions", "stock_actions",
                "matrix_effects", "matrix_requirements"):
        result[key] = dict(s.get(key, {}))
    for record in novel:
        name, actor, spec = record["action"], record["actor"], record["intervention"]
        funding = spec["funding"]
        if name in result["action_catalog"]:
            raise ValueError("intervention action collision")
        result["action_catalog"][name] = {"actors": [actor], "description": spec["intent"]}
        result["matrix_effects"][name] = spec["effects"]
        if spec["requirements"]:
            result["matrix_requirements"][name] = spec["requirements"]
        if funding["kind"] == "reserve":
            result["reserve_actions"][name] = {"account": funding["account"],
                "operation": "spend", "amount": funding["amount"], "commitment": None}
        else:
            result["stock_actions"][name] = {"source": funding["account"],
                "destination": None, "amount": funding["amount"], "purpose": spec["intent"]}
    return result

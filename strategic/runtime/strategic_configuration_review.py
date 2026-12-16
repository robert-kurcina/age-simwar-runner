"""Detached structural diagnostics for generated accounted matrix candidates.

Warnings are review prompts, not semantic certification or runtime requirements.
"""
from strategic.runtime.private_play import supported
from strategic.runtime.runner import digest


def audit(s):
    supported(s)
    if not s.get("matrix_effects"):
        raise ValueError("accounted matrix candidate required")
    findings = []

    def warn(code, subject, detail):
        findings.append({"code": code, "subject": subject, "detail": detail})

    properties = s["matrix_properties"]
    effects = s["matrix_effects"]
    turns = s["end_minute"] // s["turn_minutes"]
    for actor, profile in sorted(s["actors"].items()):
        actions = [a for a, spec in s["action_catalog"].items() if actor in spec["actors"]]
        signatures = {tuple(sorted(effects.get(a, {}).items())) for a in actions}
        if len(signatures) < 2:
            warn("limited_effect_diversity", actor,
                 "Review distinct strategic courses; transfers, commitments and diplomacy may supply alternatives.")
        for oid, goal in sorted(profile.get("objectives", {}).items()):
            key, threshold = goal["key"], goal["threshold"]
            value = s["initial"][key]
            comparison = goal["comparison"]
            if {"at_least": value >= threshold, "at_most": value <= threshold,
                    "equal": value == threshold}.get(comparison, False):
                warn("opening_goal_satisfied", actor + ":" + oid,
                     "Confirm that maintenance or additional objectives sustain meaningful play.")
            if key in properties:
                bounds = properties[key]
                if ((comparison in ("at_least", "equal") and threshold > bounds["maximum"])
                        or (comparison in ("at_most", "equal") and threshold < bounds["minimum"])):
                    warn("goal_outside_bounds", actor + ":" + oid,
                         "Goal cannot be reached within the authored property domain.")
        for key, delay in sorted(profile.get("report_delay_minutes", {}).items()):
            if delay >= s["end_minute"]:
                warn("report_beyond_horizon", actor + ":" + key,
                     "A post-opening change cannot arrive before the final boundary.")
    for action, ids in sorted(s.get("matrix_permissions", {}).items()):
        for pid in ids:
            if s["permission_terms"][pid]["max_due_minute"] <= s["turn_minutes"]:
                warn("permission_no_execution_window", action + ":" + pid,
                     "Permission must expire strictly after execution; no interval can qualify.")
    for key, bounds in sorted(properties.items()):
        directions = [change[key] for change in effects.values() if key in change]
        if not directions:
            warn("no_authored_order_effect", key,
                 "Review whether events or deliberate fixed context justify this property.")
        if any(abs(d) >= bounds["maximum"] - bounds["minimum"] for d in directions):
            warn("full_span_contribution", key,
                 "Review saturation, calibration and remaining decision value.")
    return {"scenario_digest": digest(s), "turns": turns,
            "actors": len(s["actors"]), "properties": len(properties),
            "actions": len(s["action_catalog"]), "findings": findings,
            "status": "structural_review_only",
            "basis": "Native legality checked; source truth, causal plausibility and experiential quality unqualified."}

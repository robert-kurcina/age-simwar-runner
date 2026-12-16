"""Read-only professional staff briefing over the actor-visible briefing projection.

This module deliberately does not inspect referee state, fabricate opposition
orders, attribute net matrix changes to a faction, or adjudicate custom orders.
"""
from copy import deepcopy

DEFAULT_DOMAINS = (
    ("services", "Essential services"),
    ("information", "Information and assessment"),
    ("coordination", "Institutional coordination"),
    ("public", "Public affairs"),
    ("logistics", "Finance and logistics"),
)


def staff_brief(brief, config=None):
    """Build a detached, actor-scoped staff packet from private_play.briefing().

    Optional presentation config supplies domains and explicit action_domains.
    Actions without a reviewed mapping remain unclassified; keywords are not
    treated as strategic authority or inferred action capabilities.
    """
    config = config or {}
    domains = config.get("domains") or [{"id": key, "label": label}
                                        for key, label in DEFAULT_DOMAINS]
    mappings = config.get("action_domains", {})
    if not isinstance(mappings, dict):
        raise ValueError("action_domains must be an object")
    ids = [domain["id"] for domain in domains]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate strategic domain")
    if any(domain not in ids for domain in mappings.values()):
        raise ValueError("action_domains references undefined domain")

    terminal = bool(brief["complete"])
    turn = brief["turn"]
    matrix = brief.get("matrix", {})
    options = brief.get("consequential_choices", {}).get("alternatives", [])
    by_id = {option["id"]: option for option in options}
    classified = [{"id": domain["id"], "label": domain["label"],
                   "orders": []} for domain in domains]
    unclassified = []
    for action, description in brief["available_requests"].items():
        item = {"id": action, "description": deepcopy(description),
                **deepcopy(by_id.get(action, {}))}
        target = mappings.get(action)
        if target is None:
            unclassified.append(item)
        else:
            classified[ids.index(target)]["orders"].append(item)

    reports = deepcopy(brief["reports"])
    unknowns = {key: report for key, report in reports.items()
                if report["status"] in ("unknown", "stale")}
    own = [deepcopy(row) for row in brief["own_requests"]
           if row.get("turn") == turn - 1 and row.get("status") == "reviewed"]
    pending = [deepcopy(row) for row in brief["own_requests"]
               if row.get("status") == "validated_request"]
    changed = deepcopy(matrix.get("reported_changes", {}))
    developments = deepcopy(matrix.get("recent_developments", []))
    objectives = deepcopy(brief["objectives"])
    outcomes = deepcopy(brief.get("objective_outcomes", {}))
    costs = {"reserve_accounts": deepcopy(brief.get("reserve_accounts", {})),
             "stock_accounts": deepcopy(brief.get("stock_accounts", {}))}
    # A net visible change is a result, NOT evidence that a particular
    # opponent submitted an order. Keep this distinction explicit.
    assessment = {
        "result": {"reported_changes": changed, "objective_outcomes": outcomes},
        "why": "Net changes are observed, but their separate causal contributions are not established by this briefing.",
        "cost": costs,
        "main_concern": {"uncertain_reports": unknowns,
                         "pending_orders": pending,
                         "unmet_prerequisites": [
                             {"action": row["id"], "requirements": deepcopy(row.get("requirements", []))}
                             for row in options if row.get("opening_feasibility") == "prerequisite_unmet"]},
    }
    return {
        "kind": "terminal" if terminal else ("opening" if turn == 0 else "turn"),
        "scenario": brief["scenario"], "perspective": brief["perspective"],
        "turn": turn, "date": brief["date"], "revision": brief["revision"],
        "situation": {"context": deepcopy(brief.get("context", [])),
                      "reports": reports,
                      "objectives": objectives,
                      "strategy": deepcopy(brief.get("faction_strategy", {})),
                      "remaining_turns": matrix.get("remaining_turns")},
        "execution": {"previous_turn_own_orders": own,
                      "pending_own_orders": pending,
                      "reported_net_changes": changed,
                      "reported_developments": developments},
        "opposition": {
            "observable_activity": developments,
            "attribution": "Unattributed net changes do not identify opposing orders; hidden faction decisions are not disclosed.",
        },
        "assessment": assessment,
        "position": {"owned_resources": costs,
                     "commitments": {key: deepcopy(account.get("commitments", {}))
                                     for key, account in brief.get("reserve_accounts", {}).items()},
                     "unresolved": unknowns},
        "interventions": {"domains": classified, "unclassified_orders": unclassified,
                          "custom_order": {"accepted_as_intent": not terminal, "automatically_adjudicated": False,
                                           "instruction": "Describe the intended result, means and resources. Referee review is required if no action ID matches."}},
        "terminal": ({"objective_assessment": outcomes,
                      "observed_results": objectives,
                      "further_orders": False,
                      **({"campaign_evidence": deepcopy(brief["campaign_evidence"])}
                         if "campaign_evidence" in brief else {})} if terminal else None),
        "orders_allowed": not terminal,
        "basis": "Read-only actor-visible projection; no new state, invented causality, or custom-order resolution.",
    }

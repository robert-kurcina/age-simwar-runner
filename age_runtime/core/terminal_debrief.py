"""Terminal matrix evidence, scoped to the selected participant.

Derived from a verified session's existing reports and accounting ledger.
No new state, cross-faction attribution, or victory rules.
"""
from collections import Counter
from copy import deepcopy


def campaign_evidence(s, state, actor, observation):
    """Only terminal, actor-visible matrix changes and owned accounting totals."""
    if state["minute"] < s["end_minute"] or "matrix" not in observation:
        raise ValueError("terminal matrix observation required")
    reports = observation["reports"]
    position = {}
    for key in s["matrix_properties"]:
        report = reports.get(key, {})
        if report.get("status") != "current":
            continue
        position[key] = {"opening": s["initial"][key], "final": report["value"],
                         "delta": report["value"] - s["initial"][key]}
    # Sequence identifiers remain internal. Select ledger entries using the
    # actor's own request records and owned account keys, never rival orders.
    own = {str(r["sequence"]): r for r in state["requests"] if r["actor"] == actor}
    ledger = state["ledger"]
    reserves, stocks = {}, {}
    for aid, account in s.get("reserve_accounts", {}).items():
        if account["owner"] != actor:
            continue
        available, depleted = account["available"], account["depleted"]
        slots = set(account["commitments"].values())
        totals = dict(allocated=0, directly_spent=0, released=0, consumed=0, recovered=0)
        for row in ledger:
            ident = row["id"]
            if ident.startswith("reserve-request:"):
                request = own.get(ident.split(":", 1)[1])
                if request is None:
                    continue
                status = request.get("fulfillment")
                if row["key"] == available and row["delta"] < 0:
                    if status == "reserved":
                        totals["allocated"] -= row["delta"]
                    elif status == "spent":
                        totals["directly_spent"] -= row["delta"]
                elif row["key"] in slots and row["delta"] < 0:
                    if status == "released":
                        totals["released"] -= row["delta"]
                    elif status == "consumed":
                        totals["consumed"] -= row["delta"]
            elif (ident.startswith("reserve-recovery:" + aid + ":")
                  and row["key"] == depleted):
                totals["recovered"] -= row["delta"]
        reserves[aid] = {**totals, "opening_available": s["initial"][available],
                         "final": {k: deepcopy(observation["reserve_accounts"][aid][k])
                                   for k in ("available", "reserved", "depleted", "commitments")}}
    for aid, account in s.get("stock_accounts", {}).items():
        if account["owner"] != actor:
            continue
        key = account["key"]
        totals = dict(expended=0, transferred_out=0, received=0, produced=0, lost=0)
        for row in ledger:
            if row["key"] != key:
                continue
            ident, delta = row["id"], row["delta"]
            if ident.startswith("stock-request:"):
                if delta > 0:
                    totals["received"] += delta
                else:
                    request = own.get(ident.split(":", 1)[1])
                    if request is not None:
                        category = "transferred_out" if request.get("fulfillment") == "stock_transferred" else "expended"
                        totals[category] -= delta
            elif ident.startswith("stock-flow:"):
                totals["produced" if delta > 0 else "lost"] += abs(delta)
        stocks[aid] = {**totals, "unit": account["unit"], "opening": s["initial"][key],
                       "final": observation["stock_accounts"][aid]["balance"]}
    counts = Counter()
    contributions = Counter()
    orders = []
    for row in observation["own_requests"]:
        if row.get("status") != "reviewed":
            continue
        status = row.get("fulfillment", "reviewed_without_fulfillment")
        counts[status] += 1
        effects = row.get("matrix_contribution", {})
        contributions.update(effects)
        orders.append({"turn": row["turn"], "action": row["action"],
                       "fulfillment": status, "contribution": deepcopy(effects),
                       **({"intent": row["intervention"]["intent"]} if "intervention" in row else {})})
    return {"observed_campaign_changes": position,
            "own_reviewed_orders": orders, "fulfillment_counts": dict(counts),
            "own_accounted_contributions": dict(contributions),
            "resource_accounting": {"reserve_accounts": reserves, "stock_accounts": stocks},
            "uncertain_final_reports": {key: deepcopy(report) for key, report in reports.items()
                                        if report["status"] != "current"},
            "basis": "Own accounted contributions are not realized net changes or proof of another faction's policy, consent or intentions. Reserve allocations and consumption are separate stages, not additive expenditure. Stock units remain account-specific. Only current reports establish final campaign changes."}

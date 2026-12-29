"""AFD.2 / TP.3a: two Strait Compact commitments using native stock accounting.

No generalized economy or second balance table. A charter invoice reports an
actual completed purchase; an inspection produces a dated scoped observation.
Both require separately consented exact settlement terms.
"""
from copy import deepcopy

from strategic.runtime import establishment

POLICY = "AFD.2-TP.3a"
ORIGIN = "ferry_undertaking"
REIMBURSE = "charter_reimbursement"
INSPECT = "guild_channel_inspection"
ACTIONS = (REIMBURSE, INSPECT)
MARIS = "maris_treasury"
GUILD = "guild_treasury"
TOWNS = "towns_treasury"
REIMBURSE_AMOUNT = 5
INSPECT_COST = 3
MARIS_RESERVE = 20


def enabled(s):
    return s.get("ferry_process", {}).get("undertaking_policy") == POLICY


def extend(s):
    """Called only on the exact pinned IC.1 derivative before initialization."""
    s["id"] += "-afd2-tp3a"
    s["ferry_process"]["undertaking_policy"] = POLICY
    for owner, key, amount in (("maris", MARIS, 80), ("guild", GUILD, 25)):
        # The unchanged frozen opening establishes these discretionary balances.
        s["initial"][key] = amount
        s["actors"][owner].setdefault("visible_keys", []).append(key)
        s["stock_accounts"][key] = {"owner": owner, "key": key, "unit": "credits"}
    s["action_catalog"].update({
        REIMBURSE: {"actors": ["maris"], "description": "A consented partial charter reimbursement"},
        INSPECT: {"actors": ["guild"], "description": "A consented one-interval channel inspection"},
    })
    s["stock_actions"].update({
        REIMBURSE: {"source": MARIS, "destination": TOWNS, "amount": REIMBURSE_AMOUNT,
                    "purpose": "Partial reimbursement of one realized charter invoice"},
        INSPECT: {"source": GUILD, "destination": None, "amount": INSPECT_COST,
                  "purpose": "Independent Guild-funded channel inspection"},
    })


def _records(state, action):
    return [r for r in state["requests"] if r.get("origin") == ORIGIN and r["action"] == action]


def invoices(s, state):
    """Completed paid charter receipts; no private treasury or referee hashes."""
    rows = []
    for result in state["ferry_results"]:
        if not result.get("charter") or not result.get("charter_cost"):
            continue
        month = result["minute"] // s["turn_minutes"]
        claims = [r for r in _records(state, REIMBURSE)
                  if r["contract"]["invoice_month"] == month]
        if len(claims) > 1:
            raise ValueError("duplicate charter reimbursement")
        claim = claims[0] if claims else None
        rows.append({"invoice_month": month, "paid_charter_credits": result["charter_cost"],
                     "partial_reimbursement_credits": REIMBURSE_AMOUNT if claim and
                     claim.get("fulfillment") == "stock_transferred" else 0,
                     "reimbursement_pending": bool(claim and claim["status"] == "validated_request")})
    return rows


def _unclaimed(s, state):
    return [r["invoice_month"] for r in invoices(s, state)
            if not r["partial_reimbursement_credits"] and not r["reimbursement_pending"]]


def _affordable(s, state, action):
    spec = s["stock_actions"][action]
    account = s["stock_accounts"][spec["source"]]["key"]
    gross = sum(s["stock_actions"][r["action"]]["amount"] for r in state["requests"]
                if r["status"] == "validated_request" and r["action"] in s["stock_actions"]
                and s["stock_actions"][r["action"]]["source"] == spec["source"])
    reserve = MARIS_RESERVE if action == REIMBURSE else 0
    return state["values"][account] - gross - spec["amount"] >= reserve


def _active(s, state):
    from strategic.runtime import ferry_process
    return enabled(s) and state["minute"] < s["end_minute"] and ferry_process.current_weather(s, state) is not None


def options(s, state, *, actor=None):
    """Pure actor-scoped availability; recipient cannot inspect payer liquidity."""
    if not _active(s, state):
        return []
    result = []
    if actor in (None, "maris", "towns"):
        if not any(r["turn"] == state["turn"] for r in _records(state, REIMBURSE)):
            if actor == "towns" or _affordable(s, state, REIMBURSE):
                result.extend({"kind": REIMBURSE, "invoice_month": month} for month in _unclaimed(s, state))
    if actor in (None, "guild", "towns") and not _records(state, INSPECT):
        if actor == "towns" or _affordable(s, state, INSPECT):
            result.append({"kind": INSPECT})
    return result


def exact_contract(s, state, contract):
    """Validate a selected available option; derive exact disclosable terms."""
    if not isinstance(contract, dict) or contract not in options(s, state):
        raise ValueError("undertaking requires eligible invoice/inspection, own funds and unused authority")
    return contract_terms(contract)


def contract_terms(contract):
    """Fixed public contract language; does not assess eligibility or rival means."""
    if (not isinstance(contract, dict) or contract.get("kind") not in ACTIONS
            or set(contract) != ({"kind", "invoice_month"} if contract.get("kind") == REIMBURSE else {"kind"})):
        raise ValueError("invalid undertaking contract")
    if contract["kind"] == REIMBURSE:
        if type(contract["invoice_month"]) is not int:
            raise ValueError("invoice month must be an integer")
        month = contract["invoice_month"]
        return {"parties": ["maris", "towns"], "payer": "maris", "label": "Partial charter reimbursement",
                "terms": (f"Maris pays the Towns {REIMBURSE_AMOUNT} credits at this interval's end toward "
                          f"the actual paid charter invoice for month {month}. Partial contribution only; "
                          "no outstanding debt, additional funds, exclusivity, future obligation or service guarantee.")}
    return {"parties": ["guild", "towns"], "payer": "guild", "label": "Guild-funded channel inspection",
            "terms": ("Guild spends 3 of its own credits at this interval's end for a one-time independent "
                      "channel inspection. Towns permits the inspection only; no routine crew allocation, "
                      "new access rights or repair. Guild and Towns receive the dated finding; actual condition "
                      "and any further action remain uncertain until observed.")}


def append(s, state, offer, receipt):
    """Trusted exact-settlement path and native replay; never direct stock orders."""
    if not isinstance(receipt, str) or len(receipt) != 64 or any(c not in "0123456789abcdef" for c in receipt):
        raise ValueError("exact settlement receipt required")
    contract = offer["undertaking"]
    exact = exact_contract(s, state, contract)
    if (offer["parties"] != exact["parties"] or offer["initiator"] not in exact["parties"]
            or offer["terms"] != exact["terms"] or offer["label"] != exact["label"]):
        raise ValueError("undertaking terms differ from exact native contract")
    # Verify the immediately admitted scoped agreement; private RoleHistory
    # additionally validates the original parties' exact independent replies.
    detail = establishment.entities(state).get(offer["id"])
    if (not detail or detail["description"] != exact["terms"] or detail["audience"] != exact["parties"]
            or detail["established_minute"] != state["minute"]
            or not detail["basis"].startswith("Consented native undertaking; receipt " + receipt + ";")):
        raise ValueError("undertaking requires matching consented establishment")
    result = deepcopy(state)
    result["requests"].append({"actor": exact["payer"], "action": contract["kind"], "origin": ORIGIN,
        "status": "validated_request", "turn": state["turn"], "minute": state["minute"],
        "sequence": len(state["requests"]) + 1, "contract": deepcopy(contract),
        "offer": deepcopy(offer), "receipt": receipt})
    return result


def resolve(s, state, end):
    """After native stock and ferry resolution, attach actual dated findings."""
    if not enabled(s):
        return
    for action in ACTIONS:
        rows = [r for r in _records(state, action) if r["turn"] == state["turn"]]
        for row in rows:
            expected = "stock_transferred" if action == REIMBURSE else "stock_expended"
            if row.get("fulfillment") != expected or row.get("reviewed_minute") != end:
                raise ValueError("consented undertaking requires actual native accounting at the due boundary")
            if action == INSPECT:
                from strategic.runtime import ferry_process
                condition = ("clear", "minor obstruction", "substantial obstruction", "severe obstruction")[
                    state["values"][ferry_process.S]]
                row["finding"] = {"minute": end, "channel_condition": condition,
                                  "basis": "Paid independent channel inspection at the completed interval boundary; "
                                           "condition may change; does not certify other service constraints, repair or guaranteed throughput."}


def actor_view(s, state, actor):
    if not enabled(s) or actor not in ("maris", "towns", "guild"):
        return {}
    view = {"available_contracts": options(s, state, actor=actor),
            "availability_basis": "Own eligible options or scoped proposals; counterpart means and consent are not known or assured. "
                                 "Eligibility alone does not reopen a refusal."}
    if actor in ("maris", "towns"):
        view["charter_invoices"] = invoices(s, state)
        view["invoice_basis"] = "Charter purchase reports shared at completion under the reviewed purchase terms; no debt implied."
        if actor == "maris":
            view["payer_reserve_credits"] = MARIS_RESERVE
    if actor in ("guild", "towns"):
        view["inspection"] = [{"authorized_minute": r["minute"], "cost_credits": INSPECT_COST,
                               "status": "completed" if "finding" in r else "authorized_pending",
                               **({"finding": deepcopy(r["finding"])} if "finding" in r else {})}
                              for r in _records(state, INSPECT)]
    return {"consequential_undertakings": view}


def referee_view(s, state):
    if not enabled(s):
        return {}
    return {"policy": POLICY, "available_contracts": options(s, state),
            "actual_invoices": invoices(s, state),
            "inspection": actor_view(s, state, "guild")["consequential_undertakings"]["inspection"],
            "private_credits": {k: state["values"][k] for k in (MARIS, GUILD, TOWNS)},
            "contract_terms": [{"undertaking": c, **exact_contract(s, state, c)} for c in options(s, state)]}


def pending(s, state):
    return [{"contract": deepcopy(r["contract"]), "parties": r["offer"]["parties"],
             "terms": r["offer"]["terms"], "due_minute": state["minute"] + s["turn_minutes"]}
            for r in state["requests"] if r.get("origin") == ORIGIN and r["status"] == "validated_request"]

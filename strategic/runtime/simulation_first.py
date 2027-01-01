"""Treatment C: bounded Strait Compact policy execution, not a model impersonator.

Pure decisions over the named faction's authorized observation. Unknown
negotiation or authority is routed to independent inference before dispatch.
The host journals exact source and choice; existing native review, assent,
accounting and elapsed-time transitions remain the only world-state writers.
"""
from strategic.runtime import ferry_process as ferry, ferry_undertakings as u
from strategic.runtime import faction_deliberation as fd, strategic_settlement as settlement, establishment
from strategic.runtime import strategic_interaction as gm, strategic_cycle as cycle, runner

VERSION = "SF-C.2"
CHARTER_TERMS = ("Spend 10 Towns credits on the offered charter this interval: up to two extra slots, "
                 "crossings depend on cargo. Share only the actual paid invoice (month and cost) with Maris at completion. "
                 "No reimbursement owed, third-party funds or new rights.")
UNMODELED = ("bank", "league", "ridge")
# Authored, synthetic institutional preferences, not physical/financial facts.
POLICY = {"version": VERSION, "unmodeled_review_intervals": 2, "ordinary_speech_review_intervals": 2,
          "towns_charter_reserve": 10, "towns_recovery_threshold": 20,
          "towns_charter_queue": 4, "guild_inspection_minimum_remaining": 10,
          "maintenance_severity": ["substantial obstruction", "severe obstruction", "minor obstruction"],
          "release_order": ["charter", "maintenance", u.REIMBURSE, u.INSPECT],
          "charter_terms": CHARTER_TERMS}


def identity():
    return {"version": VERSION, "policy_digest": runner.digest(POLICY)}


def require_configuration(scenario, player):
    if (player != "maris" or not u.enabled(scenario)
            or not ferry.occurrence_enabled(scenario)
            or scenario["ferry_process"]["arm"] != "H5-E"):
        raise ValueError("Treatment C requires the pinned AFD.2/TP.3a derivative")
    ferry.validate(scenario)


def _signals(view):
    """Record only actually scoped speech/details, not raw GM truth or claims as fact."""
    actor = view["actor"]
    # The two typed settlements are already accounted for by the scoped
    # contract view. Their exact admitted descriptive duplicates do not
    # require another model interpretation of the very same commitment.
    contracts = view.get("consequential_undertakings", {})
    known = set()
    if contracts.get("inspection"):
        known.add(u.contract_terms({"kind": u.INSPECT})["terms"])
    for invoice in contracts.get("charter_invoices", []):
        if invoice["reimbursement_pending"] or invoice["partial_reimbursement_credits"]:
            known.add(u.contract_terms({"kind": u.REIMBURSE, "invoice_month": invoice["invoice_month"]})["terms"])
    return {"incoming": sorted(r["id"] for r in view["communications"] if r["speaker"] != actor),
            "details": {key: runner.digest(row["description"])
                        for key, row in view["established_context"].items()
                        if not key.startswith((cycle.POLICY_PREFIX, cycle.REFUSAL_PREFIX))
                        and row["description"] not in known
                        and (actor in UNMODELED or not key.startswith(establishment.OCCURRENCE_PREFIX))},
            **({"headworks": runner.digest(contracts["headworks"])} if actor == "ridge" and "headworks" in contracts else {})}


def _refused(view, terms, *, current_only=False):
    # Actual shared 'not agreed' terms, not another party's private refusal reason.
    return any(row["label"].startswith(("Settlement not agreed:", "Own initiative declined;"))
               and row["description"] == terms
               and (not current_only or row["established_minute"] == view["minute"])
               for row in view["established_context"].values())


def _action(kind, terms, *, contract=None):
    return {"kind": kind, "terms": terms, **({"contract": contract} if contract else {})}


def _choice(packet, intent=None, limits=()):
    return fd.validate_choice(packet, {"packet_id": packet["packet_id"],
        "intent": intent, "limits": list(limits), "messages": []})


def choice(packet, view, interval, previous=None, last_exception_minute=None, *, routine_speech=()):
    """One explicit policy choice or a *pre-dispatch* independent-inference route.

    Previous is a private journal record for this faction only, not another
    faction's choice or an inferred commitment. Never use absence as consent.
    """
    actor = packet["actor"]
    if actor != view["actor"] or actor == "maris":
        raise ValueError("script choices require own NPC observation")
    seen = _signals(view)
    basis = {"signals": seen, "minute": view["minute"]}
    # Only explicitly reviewed immaterial deliveries may be handled without
    # spontaneous inference. Retain their identities for periodic review.
    ordinary = dict((previous or {}).get("uninterpreted_ordinary", {}))
    old_incoming = set((previous or {}).get("signals", {}).get("incoming", []))
    new_incoming = set(seen["incoming"]) - old_incoming
    routine = new_incoming & set(routine_speech) if previous else set()
    for ident in routine:
        ordinary[ident] = view["minute"]

    def model(reason):
        return {**basis, "mode": "model", "reason": reason}
    def script(reason, action=None):
        intent = action["terms"] if action else None
        response = _choice(packet, intent, (reason,))
        # In the opt-in exact-order window a modeled NPC may explicitly
        # authorize its own selected pinned contract now. The action-specific
        # selection above already checks scoped eligibility, reserve and prior
        # refusal; later same-window speech still requires fresh consent.
        # No counterparty authority, arbitrary new terms or player choice.
        if action and action.get("contract") and actor in ("towns", "guild"):
            order = next((o for o in packet.get("exact_orders", [])
                          if o["undertaking"] == action["contract"] and o["terms"] == intent), None)
            if order:
                response = fd.validate_choice(packet, {**response, "limits": [],
                                                       "exact_order_id": order["order_id"]})
        return {**basis, "mode": "script", "reason": reason, "action": action,
                **({"uninterpreted_ordinary": ordinary} if ordinary else {}),
                "response": response}
    # Only exact reviewed immaterial speech is exempted. Changed scoped
    # facts, pending intentions and unreviewed deliveries require interpretation.
    if (previous and previous.get("deferred_revisit_minute") is not None
            and view["minute"] >= previous["deferred_revisit_minute"]):
        return model("Actor-owned deferred objective is due for independent reconsideration.")
    if previous and previous.get("active_unmodeled_intent"):
        return model("An independently submitted open-ended initiative needs continuation or explicit reconsideration; do not erase it.")
    if (new_incoming - routine or (previous and (seen["details"] != previous["signals"]["details"]
                             or seen.get("headworks") != previous["signals"].get("headworks")))
            or (previous and old_incoming - set(seen["incoming"]))):
        return model("New unreviewed/material speech or changed scoped institutional facts; independent interpretation required.")
    if any(view["minute"] - queued >= POLICY["ordinary_speech_review_intervals"] * interval
           for queued in ordinary.values()):
        return model("Periodic independent review of previously reviewed routine correspondence.")

    if actor in UNMODELED:
        if last_exception_minute is None:
            return model("Initial independent ambition review: broader competitive investment/lending/water authority remains unmodeled.")
        if view["minute"] - last_exception_minute >= POLICY["unmodeled_review_intervals"] * interval:
            return model("Periodic independent reconsideration of the unmodeled institutional ambition; no new external deadline implied.")
        return script("No changed scoped opportunity since the last independent review; retain resources pending new evidence.")
    opportunities = view["consequential_undertakings"]["available_contracts"]
    if actor == "towns":
        service = view["ferry_service"]
        balance = view["values"][u.TOWNS]
        queue = view["reports"].get(ferry.Q, {}).get("value")
        # Protect the one-major-initiative limit. Already reserved work is
        # not a second choice to spend or allocate.
        if service["charter_committed_this_interval"] or service["crew_allocated_this_interval"]:
            return script("Honor the actual existing allocation; no duplicate commitment this interval.")
        charter = service["charter_offer"]
        if (charter and service["charter_affordable"] and
                balance - ferry.CHARTER_COST >= POLICY["towns_charter_reserve"] and
                type(queue) is int and queue >= POLICY["towns_charter_queue"] and
                service["current_external_service_change_lots"] < 0 and not _refused(view, CHARTER_TERMS, current_only=True)):
            return script("Protect disrupted current service while retaining the modeled liquidity reserve.",
                          _action("charter", CHARTER_TERMS))
        if balance <= POLICY["towns_recovery_threshold"]:
            for contract in opportunities:
                if contract["kind"] == u.REIMBURSE:
                    terms = u.contract_terms(contract)["terms"]
                    if not _refused(view, terms):
                        return script("Recover part of a real paid charter expense; no debt or counterpart funds assumed.",
                                      _action(u.REIMBURSE, terms, contract=contract))
        findings = view["consequential_undertakings"]["inspection"]
        # The inspection is a dated observation, not permanent knowledge
        # of hidden condition. Use only a report from the latest boundary.
        adverse = any(row.get("finding", {}).get("minute") == view["minute"] and
                      row["finding"]["channel_condition"] in POLICY["maintenance_severity"]
                      for row in findings)
        if (adverse or service["current_conditions"] == "rough") and not _refused(view, ferry.AUTHORIZATION, current_only=True):
            return script("Trade some current service for later reliability in light of current observed conditions.",
                          _action("maintenance", ferry.AUTHORIZATION))
        return script("Keep existing ferry service; no funded unmet charter, recovery or maintenance trigger warrants a new allocation.")
    if actor == "guild":
        contract = {"kind": u.INSPECT}
        terms = u.contract_terms(contract)["terms"]
        if (contract in opportunities and view["values"][u.GUILD] - u.INSPECT_COST >=
                POLICY["guild_inspection_minimum_remaining"] and not _refused(view, terms)):
            return script("Purchase independent service information within Guild means and seek the owner's exact permission.",
                          _action(u.INSPECT, terms, contract=contract))
        return script("Preserve scarce Guild resources; no affordable unattempted inspection remains.")
    raise ValueError("unknown Treatment C NPC")


def routine_review(exchange, plans):
    """No GM inference only for complete known actions and explicit null choices.

    Any speech, free-form player initiative or exception-model intention is
    interpreted by the LLM GM, not squeezed into a fixed action menu.
    """
    for actor, chosen in exchange["choices"].items():
        plan = plans.get(actor, {})
        if chosen["messages"] or (chosen["intent"] is not None and
                (plan.get("mode") != "script" or not plan.get("action") or
                 chosen != plan.get("response"))):
            return None
    actors = {}
    available = exchange["evidence_index"]["ferry:current"]["record"][
        "consequential_undertakings"]["available_contracts"]
    for actor, chosen in exchange["choices"].items():
        action = plans.get(actor, {}).get("action") if chosen["intent"] else None
        blocked = bool(action and action.get("contract") and action["contract"] not in available)
        # Private referee feasibility is not recipient knowledge. Do not
        # release a contract the runtime cannot construct or invent refusal.
        actors[actor] = {"disposition": "blocked" if blocked else "proposed" if action else fd.idle_disposition(chosen),
                         "assessment": "Exact contract cannot be released at this boundary; no consent or exposure implied." if blocked
                         else "Exact modeled initiative; still requires authorization." if action
                         else "Explicitly deferred own objective; no immediate initiative." if chosen.get("deferred_intent") is not None
                         else "Explicit submitted restraint; no new initiative.",
                         "proposed_terms": action["terms"] if action and not blocked else None,
                         "evidence": ["intent:" + actor, "ferry:current"] if action else ["intent:" + actor]}
    return {"exchange_id": exchange["exchange_id"], "actors": actors, "interactions": []}


def routine_draft(exchange, plans, review):
    """Unilateral allocations first; separate exact settlement for one initiator.

    Competing pending choices remain pending under the existing cycle; nothing
    is silently dropped. Select from independently submitted plans only.
    """
    actions = [(actor, plans[actor]["action"]) for actor, c in exchange["choices"].items() if c["intent"] and review["actors"][actor]["disposition"] == "proposed"]
    order = POLICY["release_order"]
    actions.sort(key=lambda row: (order.index(row[1]["kind"]), row[0]))
    if not actions:
        return {"kind": "unilateral", "actions": {}}
    actor, action = actions[0]
    if action["kind"] in ("charter", "maintenance"):
        return {"kind": "unilateral", "actions": {actor: {
            "terms": action["terms"], "effects": [], action["kind"]: True}}}
    contract = action["contract"]
    exact = u.contract_terms(contract)
    # Stable scoped settlement identity per exact offer and revision; a
    # declined attempt creates no agreement and may not silently reopen.
    ident = settlement.undertaking_identity(exchange, actor, contract)
    return {"kind": "settlement", "offer": {"id": ident, "initiator": actor,
            "parties": exact["parties"], "undertaking": contract}}


def authorization(packet, view, own_plan, release, *, previous=None):
    """A fresh, explicit scoped yes/no policy response, never inferred consent.

    Unknown or materially altered arrangements go to independent inference.
    The trusted host checks the native release's effect list, not rival data.
    """
    actor = packet["actor"]
    if actor == "maris" or actor != view["actor"]:
        raise ValueError("player/foreign authorization cannot be scripted")
    def reply(approved, reason):
        return {"mode": "script", "reason": reason,
                "response": settlement.validate_consent(packet, {"packet_id": packet["packet_id"],
                    "approved": approved, "reason": reason})}
    def model(reason):
        return {"mode": "model", "reason": reason}
    # Consent observes just-delivered speech from this same reviewed window.
    # Do not reuse the earlier policy choice if a party has new speech to interpret.
    if "observation" in packet and set(
            r["id"] for r in packet["observation"].get("communications", [])
            if r["speaker"] != actor) - set(_signals(view)["incoming"]):
        return model("New scoped speech delivered with the offer requires independent consent interpretation.")
    if own_plan is None and (previous is None or previous.get("active_unmodeled_intent")
                             or _signals(view) != previous["signals"]):
        return model("Off-window affected party needs independent review of new scoped evidence.")
    if own_plan and own_plan["mode"] == "model":
        return model("The independently interpreted initiative requires fresh independent authorization.")
    if "offer" in packet and "undertaking" in packet["offer"]:
        contract = packet["offer"]["undertaking"]
        terms = packet["offer"]["terms"]
        if actor not in ("towns", "guild"):
            return model("Offer is outside modeled NPC assent authority.")
        if contract not in view["consequential_undertakings"]["available_contracts"]:
            return reply(False, "No current scoped eligible contract or own affordable means.")
        if terms != u.contract_terms(contract)["terms"] or _refused(view, terms):
            return reply(False, "Not the exact current eligible terms, or unchanged previously refused terms.")
        if actor == "guild" and view["values"][u.GUILD] - u.INSPECT_COST < POLICY["guild_inspection_minimum_remaining"]:
            return reply(False, "The cost would breach Guild's modeled retained-resource preference.")
        return reply(True, "Exact eligible voluntary terms serve this faction's modeled interest; consent does not imply fulfillment.")
    if actor == "towns" and ("charter_allocation" in packet or "crew_allocation" in packet):
        action = (own_plan or {}).get("action")
        kind = "charter" if "charter_allocation" in packet else "maintenance"
        exact = {"terms": action["terms"], "effects": [], kind: True} if action and action["kind"] == kind else None
        if exact and release.get("actions", {}).get(actor) == exact and packet["terms"] == exact["terms"]:
            return reply(True, "Exact independently selected own allocation within the reviewed means and terms.")
        return reply(False, "Release differs from the independently selected exact native allocation; no additional terms authorized.")
    if (own_plan and own_plan.get("action") and
            ("terms" in packet or packet.get("offer", {}).get("initiator") == actor)):
        return reply(False, "The proposed release substitutes unmodeled terms for the exact independently selected initiative.")
    return model("Unmodeled descriptive or negotiated terms require independent faction judgment.")


def validate_script(phase, packet, response, scenario, state, *, window=None, choices=None):
    """Apply the exact existing validation at a deterministic output boundary."""
    if phase == "choice":
        return fd.validate_choice(packet, response)
    if phase == "authorization":
        return settlement.validate_consent(packet, response)
    if phase == "referee":
        return gm.review(scenario, state, window, choices, packet, response)
    if phase == "draft":
        from strategic.runtime import pilot_support
        return pilot_support.validate_draft(response)
    raise ValueError("no scripted response for this phase")

def referee_hint(plans):
    actions = {actor: row["action"] for actor, row in plans.items()
               if row.get("mode") == "script" and row.get("action")}
    if not actions:
        return ""
    import json
    return ("\nPrivate exact script-selected native initiatives (data, not additional evidence or consent): "
            + json.dumps(actions, sort_keys=True, ensure_ascii=False) +
            "\nFor a feasible modeled unilateral allocation release EXACT terms and only its native boolean with effects: []; "
            "for a modeled settlement select the exact contract and parties. Do not convert a script-selected action "
            "to different terms or imply action/consent before exact review. Resolve genuinely competing or unmodeled "
            "initiatives with ordinary evidence and affected-party review.")

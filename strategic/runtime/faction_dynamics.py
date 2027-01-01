"""AFD.1: bounded, private, deterministic NPC policy for the Strait Compact H5-E derivative.

Rank competing institutional priorities from committed actor-visible evidence.
Scores are authored ordinal preferences, not economic quantities, forecasts,
probabilities, hidden world facts, or permission to execute. The selected
direction drives the actor's interpretation; an independent actor may adapt or
decline for a stated material reason. Existing native review/consent still rules.
The profile and each assessment are private audit material, never player data.
"""
from copy import deepcopy

from strategic.runtime import runner, ferry_process, ferry_undertakings, faction_deliberation as fd, role_doctrine as doctrine
from strategic.runtime.observations import observe

VERSION = "AFD.1"
MARKER = "\nPrivate institutional direction (own faction only):\n"

# Values are intentionally small, ordinal and frozen for this experiment.
# (id, agenda, gain, exposure, time weight, relevant correspondents).
# Receipt of a message is only an opportunity to consider its actual content;
# it is NOT evidence of a new offer, demand, consent or available resources.
PROFILES = {
    "bank": {
        "desire": "Earn credible returns on lendable capital while protecting solvency.",
        "aversion": "Unfunded guarantees, unproven revenue, and compelled lending.",
        "options": [
            ("underwrite", "Seek or assess a concrete staged financing proposal. Ask for the actual borrower, repayment basis and costed terms; decide whether to advance or reject it, rather than promise finance.", 6, 2, 1, ("guild", "league", "maris", "ridge", "towns")),
            ("solicit", "Actively solicit named, commercially credible borrowers and scoped proposals, without promising funds. Establish what evidence and consent would permit an underwriting decision.", 6, 1, 0, ()),
            ("preserve", "Preserve lending capacity and reject inadequately supported exposure; identify what could reopen underwriting.", 4, 0, 0, ()),
        ],
    },
    "guild": {
        "desire": "Obtain compensated training and safe service arrangements with independent staffing authority.",
        "aversion": "Unpaid mentoring, unsafe coverage and dependence on a single patron.",
        "options": [
            ("negotiate_training", "Pursue an actionable paid-training or service arrangement: seek concrete compensation, staffing and safe-coverage terms from willing operators.", 7, 2, 1, ("league", "maris", "towns")),
            ("preserve_coverage", "Protect existing safe service and Guild autonomy; decline commitments that would consume unavailable mentors or duty coverage.", 5, 0, 0, ()),
        ],
    },
    "league": {
        "desire": "Attract commerce through a viable independent eastern inland connection.",
        "aversion": "Speculative duplicate infrastructure and subsidies without return.",
        "options": [
            ("compete", "Pursue a concrete nonexclusive eastern-route privilege or reversible commercial trial. Seek actual access, fees, demand and owner consent; do not assume a funded route.", 8, 3, 1, ("ridge", "towns", "guild", "bank")),
            ("preserve", "Maintain existing eastern commerce and preserve capital if a competing outlet is not commercially credible.", 4, 0, 0, ()),
        ],
    },
    "ridge": {
        "desire": "Protect water security and resilient market access for inland producers.",
        "aversion": "Unfunded upkeep and exclusive dependence on a single harbor.",
        "options": [
            ("water_security", "Prioritize a costed headworks upkeep or water security undertaking within own governance; identify missing evidence and what can actually be authorized.", 7, 2, 1, ("towns", "bank")),
            ("market_leverage", "Compare concrete nonexclusive offers for inland access and upkeep contributions; pursue better terms without surrendering producer access or promising water capacity.", 6, 2, 1, ("maris", "league")),
            ("preserve", "Keep current road and water operations and retain resources rather than accept unacceptable market or upkeep terms.", 4, 0, 0, ()),
        ],
    },
    "towns": {
        "desire": "Keep ferry access dependable and protect settlements and local land authority.",
        "aversion": "Lost service, flood exposure, and unsupported land or labor commitments.",
        "options": [
            ("service", "Keep the routine crew on available ferry service when not already allocated; seek concrete protection terms without assuming new works or rights.", 6, 1, 0, ("maris", "ridge", "league")),
            ("maintenance", "Seek an explicit allocation of the Towns' own routine crew to channel maintenance this interval, accepting the loss of some current service time for prospective later reliability. No guaranteed improvement or additional labor.", 3, 2, 0, ()),
            ("honor_allocation", "Honor the existing authorized crew allocation this interval; no duplicate allocation. Address other concerns only within remaining means.", 0, 0, 0, ()),
        ],
    },
}

# The profile is source-controlled and copy-bound to a private journal session.
def identity():
    return {"version": VERSION, "profile_digest": runner.digest(PROFILES)}


def require_configuration(scenario, player):
    # H5-D/E are frozen controls. AFD uses a separately labelled H5-E
    # derivative with the same native recurrence, not D versus E treatment.
    if (player != "maris" or set(scenario.get("actors", {})) != set(PROFILES) | {player}
            or scenario.get("ferry_process", {}).get("arm") != "H5-E"):
        raise ValueError("AFD requires persistent Strait Compact H5-E with Maris player")
    ferry_process.validate(scenario)


def _recent_contacts(view, correspondents, interval):
    # Actor observation has already filtered actual delivery. Count at most
    # one signal per counterpart, no reward for verbose/repeated messages.
    # Never tokenize untrusted claims into asserted world facts.
    cutoff = max(0, view["minute"] - interval)
    found = {}
    for row in view["communications"]:
        if (row["speaker"] in correspondents and row["speaker"] != view["actor"]
                and cutoff <= row["minute"] <= view["minute"]):
            found.setdefault(row["speaker"], row["id"])
    return sorted(found.items())


def _rank(view, interval):
    """Pure ranker over a single actor's authorized observation."""
    actor = view["actor"]
    profile = PROFILES[actor]
    # A diminishing-horizon/review preference only; not inferred losses,
    # an unpaid bill, unfulfilled undertaking, new deadline or treasury delta.
    time_pressure = min(3, view["minute"] // interval)
    service = view.get("ferry_service", {})
    report = view["reports"].get("ferry_queue", {})
    rough = service.get("current_conditions") == "rough"
    allocated = service.get("crew_allocated_this_interval") is True
    local_queue = report.get("value") if report.get("status") == "current" else None
    congested = type(local_queue) is int and local_queue >= 6
    completed = service.get("completed_service", [])
    growing = (len(completed) >= 2 and
               completed[-1]["remaining_lots"] > completed[-2]["remaining_lots"])
    candidates = []
    for ident, agenda, gain, exposure, rate, correspondents in profile["options"]:
        contacts = _recent_contacts(view, correspondents, interval)
        available = True
        signals = {}
        if actor == "towns":
            if ident == "honor_allocation":
                available = allocated
            else:
                available = not allocated
            if ident == "maintenance":
                signals["rough_observed"] = 9 if rough else 0
                signals["growing_observed_queue"] = 2 if growing else 0
                signals["busy_service_tradeoff"] = -2 if congested else 0
            if ident == "service":
                signals["busy_service"] = 4 if congested else 0
                signals["rough_service"] = 1 if rough else 0
        components = {"desire": gain, "exposure": -exposure,
                      "elapsed_opportunity_weight": rate * time_pressure,
                      "correspondence_opportunity": min(2, len(contacts)), **signals}
        candidates.append({"id": ident, "agenda": agenda, "available": available,
                           "score": sum(components.values()) if available else None,
                           "components": components, "contacts": contacts})
    # AFD.2 is selected by the pinned derivative, not a change to AFD.1
    # profiles or its ordinary treatment. Use only actor-local invoices,
    # affordability, actual queue evidence and explicitly available contracts.
    opportunities = view.get("consequential_undertakings", {}).get("available_contracts", [])
    if actor == "towns":
        invoices = [c["invoice_month"] for c in opportunities if c["kind"] == ferry_undertakings.REIMBURSE]
        if invoices:
            treasury = view["values"].get(ferry_undertakings.TOWNS)
            components = {"recovery_value": 6, "liquidity_exposure": 3 if type(treasury) is int
                          and treasury <= 20 else 0, "counterparty_uncertainty": -1}
            candidates.append({"id": "recover_charter", "agenda":
                "Seek actual partial reimbursement of an eligible paid charter invoice; negotiate an exact "
                "five-credit contribution without assuming a debt, Maris funds or new rights. "
                "Consider whether the recovery is worth prioritizing over service or maintenance.",
                "available": True, "score": sum(components.values()), "components": components, "contacts": []})
    elif actor == "guild" and any(c["kind"] == ferry_undertakings.INSPECT for c in opportunities):
        components = {"independent_service_information": 7, "own_cost_exposure": -2,
                      "elapsed_opportunity_weight": time_pressure}
        candidates.append({"id": "inspect_channel", "agenda":
            "Consider funding the three-credit independent channel inspection, with Towns' exact permission, "
            "to obtain actual dated condition evidence for future paid service opportunities. "
            "Compare the expenditure against keeping your scarce credits for other work.",
            "available": True, "score": sum(components.values()), "components": components, "contacts": []})
    # Stable profile order resolves exact ties. No random draw, hidden state
    # or missed-model-response fallback decides the actor's action.
    selected = max((c for c in candidates if c["available"]), key=lambda c: c["score"])
    reasons = []
    if selected["contacts"]:
        reasons.append("Recent correspondence from " +
                       ", ".join(a for a, _ in selected["contacts"]) +
                       " warrants considering its actual content, not presumed consent.")
    if selected["components"].get("elapsed_opportunity_weight"):
        reasons.append("Elapsed time reduces the remaining opportunity; "
                       "review what can be made concrete now, without assuming prior failure.")
    if selected["id"] == "recover_charter":
        reasons.append("An actual shared paid charter invoice remains eligible for a partial contribution. "
                       "Recovery is not owed and the counterpart's means are unknown.")
    elif selected["id"] == "inspect_channel":
        reasons.append("The own affordable inspection could establish actual condition evidence after a full interval; "
                       "the result and consent are not yet established.")
    if actor == "towns":
        if rough:
            reasons.append("Your own ferry crews observe rough conditions.")
        if congested:
            reasons.append("Your current queue makes lost service time consequential.")
        if growing:
            reasons.append("Your completed-service reports show the queue has grown.")
        if allocated:
            reasons.append("Your crew is already authorized for maintenance this interval.")
    return {"actor": actor, "minute": view["minute"], "desire": profile["desire"],
            "aversion": profile["aversion"], "selected": selected["id"],
            "candidates": candidates, "qualitative_basis": reasons}


def assess(scenario, state, actor, *, player):
    require_configuration(scenario, player)
    fd._check(scenario, state)
    if actor not in PROFILES or actor == player:
        raise ValueError("AFD applies to independently controlled NPCs, not the player")
    if ferry_process.current_weather(scenario, state) is None:
        raise ValueError("no precommitted H5 interval available")
    # Full scoped observation, NOT the referee view, future tape or rival profile.
    body = {**identity(), "revision": runner.digest(state),
            **_rank(observe(scenario, state, actor), scenario["turn_minutes"])}
    return {**body, "assessment_id": runner.digest(body)}


def render(assessment, *, ruthless=False):
    """Return only the own-faction qualitative directive, never scores or IDs."""
    selected = next(c for c in assessment["candidates"] if c["id"] == assessment["selected"])
    basis = " ".join(assessment["qualitative_basis"])
    if type(ruthless) is not bool:
        raise ValueError("explicit boolean NPC doctrine flag required")
    direction = (MARKER + "Institutional desire: " + assessment["desire"] +
            "\nProtect against: " + assessment["aversion"] +
            "\nCurrent strategic priority: " + selected["agenda"] +
            ("\nKnown considerations: " + basis if basis else "") +
            "\nInterpret this priority against your actual visible evidence and existing "
            "commitments. Seek a feasible, concrete next decision rather than another "
            "generic assessment when the means exist. Do not assume earlier work failed "
            "or succeeded; respect existing authorized initiatives and single-undertaking capacity. "
            "You may adapt or decline this direction for a material reason, and may choose "
            "restraint when warranted. No directive authorizes expenditure, performance or "
            "another faction's consent. Do not communicate the private direction, scores or "
            "mechanism; communicate only your own legitimate policy and offers. "
            "For this NPC decision only, return the normal choice fields (including optional deferred_intent) plus "
            "policy_response, an object exactly {disposition, reason}. "
            "Disposition is implement, adapt, or decline; reason is a concise material "
            "explanation (1–400 characters), not private chain-of-thought. "
            "Implement means intending to pursue the priority, not executing it.")
    if ruthless:
        direction = doctrine.replace_clause(
            direction,
            "You may adapt or decline this direction for a material reason, and may choose "
            "restraint when warranted. ",
            doctrine.NPC_RUTHLESS + "If you adapt or decline the selected priority, give the "
            "material basis and pursue a concrete feasible alternative where one exists. ")
    return direction


def augment_choice(prompt, assessment, *, ruthless=False):
    """Replace the four-field envelope instruction, not actor-provided data."""
    original = "Return exactly packet_id, intent, limits, messages."
    replacement = ("Return exactly packet_id, intent, limits, messages, policy_response. "
                   "The private institutional direction below specifies policy_response.")
    if original not in fd.ACTOR_GUIDANCE or not prompt.startswith(fd.ACTOR_GUIDANCE):
        raise ValueError("AFD requires the canonical faction choice prompt")
    direction = render(assessment, ruthless=ruthless)
    if "Optional exact_order_id:" in prompt.partition("\n{")[0]:
        direction += "\nThe optional exact_order_id remains available under its exact authorization conditions."
    return prompt.replace(original, replacement, 1) + direction


def validate_response(packet, assessment, response):
    """Keep exact policy response in private journal; return native choice only."""
    expected = {"packet_id", "intent", "limits", "messages", "policy_response"}
    optional = {"deferred_intent"} | ({"exact_order_id"} if "exact_orders" in packet else set())
    if not isinstance(response, dict) or not expected <= set(response) <= expected | optional:
        raise fd.ChoiceValidationError("AFD response: expected normal choice and policy_response")
    policy = response["policy_response"]
    if (not isinstance(policy, dict) or set(policy) != {"disposition", "reason"}
            or policy["disposition"] not in ("implement", "adapt", "decline")):
        raise fd.ChoiceValidationError("policy_response: expected disposition and reason")
    fd._choice_text(policy["reason"], "policy_response.reason", 400, private=True)
    native = fd.validate_choice(packet, {k: deepcopy(v) for k, v in response.items()
                                        if k != "policy_response"})
    if (policy["disposition"] == "implement" and native["intent"] is None
            and not native["messages"] and assessment["selected"] not in ("preserve", "preserve_coverage", "honor_allocation", "service")):
        raise fd.ChoiceValidationError("policy_response: active implementation requires an intention for this boundary or actual authorized speech; adapt or decline otherwise")
    return native

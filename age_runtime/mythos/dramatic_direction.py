"""Read-only pre-proposal review; no dramatic score or execution authority."""
import copy

from age_runtime.mythos import agreements, establishment, npc_agency, crucible_drives
from age_runtime.core import dxd_injury, dxd_conditions

QUESTIONS = (
    ("anticipation", "What earned uncertainty or impending consequence can the player anticipate, and what conditional stakes are perceivable?"),
    ("investment", "Which established person, obligation or player-confirmed goal matters here?"),
    ("pressure", "What independent development can change the situation through existing authority?"),
    ("recontextualization", "Does new evidence legitimately change the meaning of an earlier encounter or follow from a committed consequence?"),
    ("opportunity", "What feasible intervention, refusal or alternative could materially change events?"),
    ("consequence", "What actual cost, gain, loss or residual condition follows the proposed operation?"),
    ("contrast", "Would relief, ordinary humanity, quiet observation or earned closure serve better than further escalation?"),
)


def condition_context(pc):
    """Existing native thresholds, not a separate attrition mechanism."""
    concerns = pc.get("concerns")
    injury = pc.get("injury")
    result = {}
    if concerns:
        result["concerns"] = {k: concerns[k] for k in ("fatigue", "stress", "weariness")}
        result["degrees"] = dxd_conditions.degrees(concerns)
        result["capacity"] = dict(concerns["capacity"])
        result["condition_penalty_dice"] = {
            "ordinary": dxd_conditions.penalty_dice(concerns),
            "decision": dxd_conditions.penalty_dice(concerns, decision=True)}
    if injury:
        result["physical_injury"] = dxd_injury.projection(injury)
        result["injury_penalty_dice"] = dxd_injury.penalty_dice(injury)
    return result


def risk_context(state, rules, public):
    """Review only currently offered native methods; no predicted rolls."""
    from age_runtime.mythos.beats import outcome
    offers = []
    for offer in public.get("danger", []):
        cfg = rules["danger_beats"][offer["action"]]
        spec = cfg["approaches"][offer["approach"]]
        effects = {k: outcome(cfg, spec, k) for k in (
            "resolved_injury_on_dof", "hitpoint_loss_on_dof",
            "resolved_subdue_on_dof", "resolved_stun_on_dof",
            "concern_failure", "degree_failure_concern", "morale_on_injury")
            if outcome(cfg, spec, k)}
        offers.append({"action": offer["action"], "approach": offer["approach"],
                       "stakes": offer["stakes"], "seconds": offer["seconds"],
                       "failure_consequences": effects})
    return {"pivoton": condition_context(state["dxd"]),
            "available_danger_methods": offers,
            "guidance": [
                "Optimize routine methods, not the player's acceptance of material risk. Explain perceivable danger and safer alternatives before commitment.",
                "Use native consequences only for established exposures; no injury quotas, invented PC emotions, automatic Stress or arbitrary escalation.",
                "Review current conditions and thresholds before further exposure. Consider urgency versus actual safe recovery, assistance, delegation or withdrawal.",
                "After resolution, carry Injury, Stress, Weariness, impaired Tests and assistance into later choices and closure. Do not undo earned prevention."
            ]}


def relational_direction(ref, state, participants):
    """Select existing relationship evidence for consequential decisions.

    No new relationship value, reciprocal appraisal, or permission.
    """
    contexts = ref.get("relational_context", {})
    reminders = ref.get("contextual_reminders", {})
    result = []
    for nid in sorted(participants):
        shared = reminders.get(nid, {})
        appraisal = contexts.get(nid, {})
        obligations = shared.get("active_agreements", [])
        outcomes = shared.get("resolved_commitments", [])
        experiences = appraisal.get("experiences", [])
        current = appraisal.get("current", {})
        if not (obligations or outcomes or experiences or current
                or shared.get("shared_actions") or shared.get("utterances")):
            continue
        result.append({
            "npc": nid,
            "direction": {"observer": nid, "subject": "pc"},
            "demeanor": state["relationships"].get(nid),
            "subjective_appraisals": current,
            "significant_experiences": experiences[-2:],
            "active_agreements": obligations[:3],
            "resolved_commitments": outcomes[-3:],
            "shared_actions": shared.get("shared_actions", [])[-2:],
            "shared_utterances": shared.get("utterances", [])[-2:],
            "reciprocal_assessment": "not-inferred"})
    # Prefer people with obligations or consequential shared history over
    # merely recent speech, without assigning a new relationship score.
    result.sort(key=lambda e: (not bool(e["active_agreements"]),
                              not bool(e["resolved_commitments"]),
                              not bool(e["significant_experiences"]), e["npc"]))
    return result[:4]


def projection(state, rules, packet):
    if state.get("ending"):
        return None
    ref = packet["referee"]
    public = packet["player_surface"]
    flags = set(state["flags"])
    pressures = []
    live = state.get("narrative_events", {}).get("clocks", {})
    for key, spec in rules.get("event_clocks", {}).items():
        clock = live.get(key)
        if (not clock or clock["resolved"] or not spec.get("interval_seconds")
                or not set(spec.get("requires_flags", [])) <= flags
                or set(spec.get("excludes_flags", [])) & flags):
            continue
        from age_runtime.mythos.events import clock_eligible
        if not clock_eligible(state, spec):
            continue
        remaining = ((spec["segments"] - clock["marks"]) * spec["interval_seconds"]
                     - clock["seconds"] + clock.get("timing_offset", 0))
        pressures.append({"clock": key, "seconds_remaining_if_eligible": remaining,
                          "source": spec["source"],
                          "timing_locked": any(e.get("timing_lock") == key for e in state["narrative_events"]["ledger"]),
                          "timing_adjusted": any(e.get("adjustment") == key for e in state["narrative_events"]["ledger"])})
    pressures.sort(key=lambda p: (p["seconds_remaining_if_eligible"], p["clock"]))
    participants = {p["id"] for p in ref.get("participants", [])}
    goals = npc_agency.project(state)
    actors = []
    for nid, npc in sorted(state["npcs"].items()):
        active = [g for g in goals.values() if g["npc"] == nid
                  and g["status"] in ("active", "deferred")]
        if nid not in participants and not active:
            continue
        actors.append({"npc": nid, "local": npc["location"] == state["location"] and not any(
                           e["npc"] == nid and e["status"] == "traveling"
                           for e in state.get("npc_travel", [])),
                       "location": npc["location"],
                       "incapacitated": dxd_injury.incapacitated(npc.get("injury")),
                       "condition": condition_context(npc),
                       **({"opening_drives": crucible_drives.for_actor(rules, nid)}
                          if crucible_drives.for_actor(rules, nid) else {}),
                       "emotional_experiences": [dict(source={"kind": "emotion", "id": e["id"]},
                            emotion=e["emotion"], intensity=e["intensity"], cause=e["cause"],
                            expression=e["expression"], at=e["at"])
                            for e in state.get("emotional_episodes", []) if e["npc"] == nid][-3:],
                       "objectives": [npc_agency.objective_context(state, g) for g in active[:4]],
                       "journeys": [{"destination": e["destination"], "status": e["status"],
                                     "objective": e.get("objective"), "due": e["due"],
                                     **({"source": {"kind": "journey", "id": i}}
                                        if e["status"] in ("completed", "interrupted") else {})}
                                    for i, e in enumerate(state.get("npc_travel", []), 1)
                                    if e["npc"] == nid][-3:]})
    threads = [t for t in ref.get("mystery_graph", {}).get("threads", [])
               if t["status"] == "encountered"]
    commitments = [a for a in agreements.project(state).values()
                   if a["kind"] == "commitment" and a["npc"] in participants]
    memory = ref.get("contextual_memory", {})
    result = {
        "stage": "before_consequential_proposal",
        "revision": public["revision"],
        "questions": [{"dimension": k, "question": q} for k, q in QUESTIONS],
        "player_confirmed_objectives": list(establishment.pc_objectives(state).values())[-4:],
        "recent_player_evidence": public.get("discoveries", [])[-4:] + public.get("observations", [])[-4:],
        "encountered_threads": threads[:4],
        "commitments": commitments[-4:],
        "relational_direction": relational_direction(ref, state, participants),
        "active_pressures": pressures[:4],
        "consequential_risk": risk_context(state, rules, public),
        "actors": actors[:8],
        "memory_references": {k: [e["id"] for e in memory.get(k, [])][:6]
                              for k in ("player_recollections", "private_continuity")},
        "procedure": [
            "Before consequential proposals, review only relevant dimensions; do not perform seven mandatory checks on routine turns.",
            "Drive a high-drama Crucible: give independent characters urgent personal wants, Secrets, Lures and conflicting duties. Let ambitious, selfish, frightened, loving or desperate actors initiate consequential confrontations, bargains, betrayals, rescues and costly choices. Bring independent pressures and calamities together instead of serializing every problem into manageable tasks. Allow irreversible loss and credible surprises without an advance warning when the danger is genuinely concealed; do not invent outcomes or eliminate earned prevention. Opening drives are starting circumstances, not current resolution status or automatic modifiers. Do not default to reassurance, safe compromises or deferral when a more consequential development fits the established world.",
            "Actively seek daring credible ad hoc developments, unexpected interventions and converging complications; do not treat authored actions and clocks as the complete universe of possibilities. In Fear!, deliberately explore extraordinary danger, horrification, desperation and difficult Critical Decisions. Choose prospective developments and timing through GM Fiat, then persist their actual basis and consequences. If material authority is missing, identify the exact representation gap rather than inventing native effects or reducing all play to the menu.",
            "At materially new scenes and disturbances, consider ordinary DXD Minor NPCs whose lives are independent of the Pivoton. Review collateral exposure, environmental destruction, competing rescue obligations and persistent aftermath. Use existing incidental identities, GM Fiat and native authority at appropriate fidelity; do not invent committed casualties or undo prevention. A reason to accept risk matters more than the occurrence of Injury.",
            "For consequential interpersonal choices, recall actual shared conduct, fulfilled or broken obligations and actor-owned appraisals. NPC assistance has its own motive, availability and cost. Consider refusal, conditional help, competing duties and genuine reconciliation; do not infer PC affection, erase prior harm after recovery or impose a debt for unsolicited assistance.",
            "After a consequential loss, rescue or sacrifice, review affected NPCs and their own emotional experiences, current obligations and available means. An emotion may change an objective, priority or method through existing establishment; it does not automatically establish a new duty, incapacity or mechanical penalty. Consider independent follow-through, refusal, relief and gratitude; preserve prior consequences. Do not require a separate exchange for every background reaction.",
            "Choose an NPC objective and method from actor-owned evidence, capability, access and time. Reassess after committed outcome; never invent completed work.",
            "Prefer causal succession from committed choices, actor-owned motives and actual consequences; independent calamities remain legitimate. Establish attachments through lived interactions before threatening them. No arbitrary reversals or punishment for successful prevention.",
            "Use dramatic punctuation appropriate to the situation: decision, revelation, dilemma, opportunity, reversal, commitment, loss, anticipation, respite or resolution. Do not require a cliffhanger, further escalation or another choice after earned closure.",
            "For credible conditional cooperation, betrayal or competing duties, privately consider each actor's incentives, knowledge and alternatives. Convey foreseeable conditional stakes and uncertainty in-world, not hidden motives, payoff matrices or game-theory labels. Allow negotiation, withdrawal and feasible third options; do not manufacture a binary choice.",
            "Preserve player intent and ownership of consequential dialogue, promises, secrets, loyalties and irreversible actions. Prefer supported ordinary execution; disclose material trade-offs, feasible alternatives or actual limits instead of silently replacing the goal. A deliberative choice need not require a Test; use native Tests for actual uncertainty and mandatory rules.",
            "For hidden active purely timed pressure, GM establishment dramatic_timing may adjust the next mark once by at most half an interval. Record a causal basis before commitment; never change an established outcome or promised deadline. Before narrating a firm timing constraint, commit dramatic_timing_lock with clock and basis. Distinguish estimates and conditional progress from guaranteed deadlines; do not promise an exact wall-clock time for a conditional clock.",
            "Use existing proposal, establishment and native Test operations; verify results before rendering. A dramatic candidate is not permission or a committed event.",
            "Retain uncertainty, prevention, refusal, withdrawal, relief and independent actor decisions. No compulsory climax, PC emotion, guaranteed victory or scripted loss."
        ],
        "authority": "GM only. Private pressure and actor evidence are not player perception. No new state, dice, mechanical effect or authority."
    }
    from age_runtime.mythos import pivoton_experience
    if pivoton_experience.enabled(rules):
        result["questions"] = []
        result["procedure"] = [pivoton_experience.direction(rules)]
        result["consequential_risk"]["guidance"] = [
            "Expose the Pivoton to actual varied personal risk, including unforeseen external Events. "
            "Explain perceivable stakes before voluntary risk, apply native resolution and carry actual consequences forward."
        ]
    if pivoton_experience.unrestrained(rules):
        result["consequential_risk"]["guidance"] = [pivoton_experience.UNRESTRAINED_RISK]
    return copy.deepcopy(result)

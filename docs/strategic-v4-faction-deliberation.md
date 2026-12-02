# Strategic v4 P1a — independent expressive intentions

First bounded increment of V4-P1 after the [controlling v4 roadmap](strategic-experience-first.md#controlling-strategic-v4--contextual-direction-and-competing-faction-agency-2026-12-02). P0 #598 checks completed successfully; merge state was not visible on main when this branch was prepared, so P1a is additive and does not depend on or edit P0. Do not infer merge or independent behavior from CI. No change to frozen scenarios, existing matrix paths or authority.

## Contract

Use existing verified native state-only establishment/communication scenarios. Trusted orchestration chooses a genuine simultaneous decision window; not every actor needs a decision on every interval. Missing actors are not assumed to abstain. Freeze actor-local observations and private full-state revision; send only each actor packet, no world digest, other actors' plans or GM review. Existing scoped reminder index plus compact observation support independent institutional reasoning. The same model is used through separate stateless loopback inference calls, not a shared role-play conversation. Explicit player response is required; no automatic substitute. Each faction submits free-form intention, material conditions/limits and explicitly authorized messages (or deliberate restraint). No encoded action list is required. Messages are not proof, fulfillment or another actor's consent. Exact selected actor set, binding and revision are checked; failed calls stop without committing. Trusted GM receives the complete set after collection. No actor is shown another actor's undisclosed decision. Sequential negotiations require newly opened windows after actual legitimate delivery.

The private GM prompt is a non-executable interpretation handoff. A confirmed batch may stage only explicitly authorized speech through existing native communication and verification; nothing is saved or advanced by this helper. No automatic costs, commitments, mechanical effects, resource transfers or descriptive outcome edits. Private intentions and conditions remain private trace data, not authoritative completed facts. P1b must implement reviewed GM resolution and explicit affected-party consent for materially revised terms, evidence-linked persistence of declared strategies and actual consequences, atomic stage/commit and safe temporal handoff. Do not confuse P1a with a finished multi-agent game engine.

## Local use (trusted referee)

```python
from age_runtime.core import faction_deliberation as fd, runner
# scenario and state are verified native dictionaries.
actors = ["maris", "ridge", "league", "guild"]
player = fd.actor_packet(scenario, state, "maris")
# Obtain actual player authorization, not a GM-generated substitute.
response = {"packet_id": player["packet_id"], "intent": "Propose a trade forum.",
            "limits": ["No new expenditure."], "messages": []}
trace = fd.collect_local(scenario, state, actors, player_actor="maris",
                         player_response=response, model="YOUR_EXPLICIT_LOCAL_MODEL")
# Private only: inspect trace["gm_prompt"] and adjudicate through existing authority.
# If trusted referee explicitly confirms the exact speech batch:
candidate = fd.stage_communications(scenario, state, trace["window"],
    trace["responses"], trace["review"]["review_id"])
runner.verify_checkpoint(scenario, candidate)
# Save only after actual confirmation; no time advance here.
```

No remote fallback. Missing/invalid/stale response or native failure raises; caller may reopen/retry within finite policy, never silently replace the choice. Historical recall currently retains full scoped communications; targeted older-than-routine retrieval and persistent strategy records remain follow-up. Native message ID and storage ceilings remain. Scope protects the application packet, not against a misconfigured model server retaining contexts across requests.

## Evidence and next

Tests on the frozen Strait Compact opening exercise scoped packets, common revision, explicit player and three separate mocked adapter deliveries, withheld prior responses, invalid/missing/stale replies, native speech replay and non-disclosure, atomic failed stage, timeout and terminal rejection. Mock calls verify actual adapter inputs, not independent inference or improved gameplay. No new scenario or resumed terminal campaign. P1b NEXT: trusted GM interaction proposal and material consent/resolution writeback; integrate P0 private reminders at that boundary; then real isolated pilot before speculative P2/P3 expansion. Local endpoint and actual independent model behavior remain unqualified. Preserve V4-A–D comparison, existing source/UAT/full-stack/Grand Tactical gates. 


## P1b — private GM interaction proposal

#601 merged at b4d862cb3dd809db447ab327250c0ccd06bf6114; Tests and Chat runtime bundle passed. Integrate P0 contextual direction at the actual private interaction inference boundary via strategic_interaction.exchange/propose_local, with an explicit boolean opt-out for controlled arms. No actor packet changes. Private exchange binds exact opening revision, all submitted choices, actor-visible observations and indexed established facts/recorded claims. Each selected faction requires an assessment; null intent cannot be replaced with invented initiative, non-null intent cannot be erased into abstention. Interaction candidates cite existing evidence and known parties (including affected nonselected parties); compatible goals do not imply consent. Proposals and hypotheses are not execution. Review validates structural references and revision only, not semantic truth, fairness, or resource feasibility. No executable commands or writes accepted. Affected-party list is advisory, not a consent packet. Canonical actor ordering fixes speech-stage determinism when equivalent private window dictionaries arrive in different insertion orders.

```python
from age_runtime.core import strategic_interaction as gm
# trace is the private P1a collection from a verified common revision.
proposal = gm.propose_local(scenario, state, trace["window"],
    trace["responses"], model="YOUR_EXPLICIT_LOCAL_MODEL")
# Private only; proposal["review"] is advisory, never commit it as an outcome.
```

Regression tests cover exact actor coverage, no replacement of restraint, structural evidence and party validation, stale/tampered proposals, actual prompt passed to mocked adapter, P0 opt-out, failed inference and canonical speech staging. CI and real independent inference pending. P1c NEXT: derive strictly actor-scoped confirmation requests for concrete proposed terms; preserve exact consent and validate material authority; stage legitimate descriptive/native consequences atomically through existing authority. Do not expose private GM assessments or full-state hashes to factions, do not silently infer authorization from advisory review, and do not advance before legitimate response windows. P1d safe sequential temporal handoff, P1e actual independent pilot. No new authoritative ledger.


## P1c — scoped consent and descriptive settlement writeback

#602 merged at 80486aa196994a1a750f513e13ff5e7e72658973; both workflows passed. First authoritative consequence is a consensual descriptive agreement, not automatic fulfillment or a mechanical transfer. The trusted referee manually authors one concrete offer (stable new inc: ID, proposed initiator, parties, label, exact terms up to native 400 characters), verifies plausibility, means, actual obligations, material consenters and disclosure. Every related interaction party involving the initiator must be included; more parties may be required by the referee. This conservative first slice is not a general consent rule for adverse consequences or ordinary independent acts. A threatened faction cannot veto a legitimate adverse outcome merely by refusing consent. No automatic extraction of public terms from private GM deliberation or assumption that an affected-party candidate has authority. Private release approval binds the exact opening and reviewed proposal; actor packets contain only released terms, actor-local observation and own choice, including nonselected parties where required. Consent responses explicitly approve or decline exact packet; human is never inferred. No disclosure of other consent responses or private revision. Separate local calls; no remote fallback. Failure or refusal leaves state unchanged. A final trusted referee confirmation of exact receipt authorizes existing native establishment only; returned checkpoint is detached, replay verified, same time and native values. Terms must describe actual agreement, not completed projects or unearned resources; the referee is responsible for semantic judgment. Persist checkpoint AND private release/receipt/command with original P1a/P1b trace; native basis links receipt/review digests, native replay does not independently revalidate human/model signatures or semantic feasibility. Caller is trusted, hashes are revision/identity binding not security credentials. No automatic speech staging, time advance, private strategy persistence, existing-detail edits or generalized nonconsensual resolution.

```python
from age_runtime.core import strategic_settlement as ss
# Private trusted referee, using original state, P1a window/choices and P1b exchange/proposal.
args = (scenario, state, trace["window"], trace["responses"],
        proposal["exchange"], proposal["proposal"])
offer = {"id": "inc:survey_agreement", "initiator": "league",
         "parties": ["league", "ridge"], "label": "Survey agreement",
         "terms": "Agree to discuss a survey; no expenditure or work authorized."}
release = ss.prepare(*args, offer)
# Only after actual trusted disclosure/terms review:
packets = ss.consent_packets(*args, release, release["release_id"])
# Deliver separately; collect actual human/model replies against packet_id.
# For local inference use ss.collect_local with explicit player identity/response.
receipt = ss.review_consent(*args, release, release["release_id"], responses)
# Only if all consent and trusted referee explicitly confirms exact receipt:
result = ss.confirm(*args, release, release["release_id"], responses,
                    receipt["confirmation_id"])
# Persist result["checkpoint"] plus private trace/receipt; do not advance here.
```

Regression coverage: release/privacy/nonselected party, missing party, explicit refusal, wrong packet, native replay/scoped agreement and same time/values, altered/stale release, separate mocked consent calls and missing human, failure atomicity. CI pending; no real inference or human qualification. P1d NEXT: bounded sequential negotiation and temporal orchestration; generalized adjudication for independently authorized unilateral/nonconsensual descriptive outcomes and private strategy continuity are still needed before a substantive multi-agent pilot. Reuse existing native authority, distinguish commitment from fulfillment and actual costs; no opponent veto of ordinary adversity. P1e isolated pilot; retain other V4 gates.


## P1d — unilateral resolution and bounded decision cycle

#604 merged at 96749a29c0926ca83b4317c5b329f66ec043bc09; both workflows passed. New strategic_cycle module is a private trusted-referee adapter over P1a–c, not a new state authority. GM reviews a common opening, then referee specifies independently authorized initiatives with exact own terms and descriptive immediate effects. Only the initiating actors authorize their own terms; an affected competitor is not entitled to veto a legitimate adverse consequence. Actual voluntary multi-party commitments still use strategic_settlement. Review actual exposure, ownership, costs, plausibility, consent and disclosure before releasing terms; no automatic inference of resource feasibility, no voluntary burden on another party, no future fulfillment from intent, no native economic effect. Omitted proposed or clarification-needed actors remain unresolved. Explicit refusals block the batch; revise or open another legitimate decision rather than silently substituting abstention. Native detail/change validation and duplicate-identity guards stage on detached state; scope of changes stays fixed. Persist latest authorized initiative (not fulfillment) in a stable private native detail, update only when terms change. Retain exact release, authorization and receipt privately; native basis records provenance digest. Existing detail/communication ceilings and fixed audiences remain. Native replay does not establish semantic validity, model independence or consent signatures.

Private cycle: replay up to six same-boundary confirmed rounds (unilateral or P1c settlement), no new model calls during replay. A fresh window follows actual speech delivery or consequential shared descriptive changes, not an imagined conversation. Settlement round cannot silently discard submitted speech: stage speech first and use fresh observation before settlement. Track explicit required actors, newly delivered recipients, affected review audiences and unresolved proposals. New same-boundary information is reconsidered; recipients of delayed messages at the next boundary must be considered then. Conservative guard stops on any delivery strictly inside the next interval, or delivery at terminal closure; typed outstanding deadlines or unresolved referee-supplied response windows at/before next boundary also block. The referee remains responsible for identifying narrative response windows and decision needs (cannot derive all of them from free-form text); review and confirm exact next boundary, then run existing runner.advance once and verify replay. No bypass of native terminal/time gates, no generalized unattended scheduler. Direct runner APIs remain unchanged. If a scenario's meaningful window cannot be represented, stop or use a prospectively admitted finer interval; do not silently skip it.

Example private orchestration: prepare actions keyed by proposed actor, each containing terms (max 360) and effects (existing detail/change shape including short causal basis). Call strategic_cycle.prepare, authorization_packets, collect_local as appropriate, review_round, confirm_round. Supply explicit human response only if that human is authorizing an action. Preserve confirmed private round object with keys kind (unilateral), window, choices, exchange, proposal, release, approve (release_id), responses, confirmation_id; next round starts from actual returned checkpoint. For voluntary agreements use strategic_settlement.prepare/consent_packets/review_consent/confirm and the same round shape with kind settlement. Collect actual fresh actor decisions; no scripted future result. After current boundary is resolved, strategic_cycle.review_advance(scenario, opening, rounds, required_actors=[...], response_windows=[...], basis=...) and explicit matching confirm_advance(..., advance_id=...). Save returned checkpoint AND private trace through trusted caller; no writes to live files in this module. Separate review and approval hashes bind exact inputs, not identity/security credentials.

Regression tests exercise unilateral competition without rival consent, actor-local policy continuity, explicit rejection, stale/atomic staging, new message visibility, sequential settlement, outstanding actors and deadlines, duplicate rounds, mid-interval versus boundary delivery, actor-scoped local adapter and explicit human consent. These are deterministic fixtures/mocked calls, not independent gameplay. CI pending. P1e NEXT: actual independent pilot using available isolated loopback model, or a reproducible local handoff if unavailable. Qualify nonconsensual consequences, genuine competing choices, private strategy recall and GM attention in actual play; repair observed gaps before speculative P2/P3 expansion. Preserve H1–H4 and V4-A–D gates.

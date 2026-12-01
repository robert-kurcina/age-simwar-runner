# III.S3 — Adaptive strategic authority audit

Reviewed main tree 2ed15e95c0b3eb2dedcd99e65e597efbd107ab3a.
Static source audit; not an execution or penetration test. #520 Tests
46715340724 and bundle 46715340715 passed. No additional runtime authority
is admitted by this document.

## Existing owners and boundaries

| Authority | Existing owner | Constraint / next qualification |
|---|---|---|
| Scenario identity | runner.validate, private_play.verify | Compiled scenario digest and replay; actors, properties, catalogs and objectives are pinned. No in-play source rewriting. |
| Descriptive fiat | establishment.append, entities, view | Trusted referee, revision-bound runner.establish_context, actor audience, stable ID, exact prior description, bounded records, terminal rejection. Descriptions do not authorize effects. |
| Material order | runner.submit_reviewed, referee_exchange, novel_interventions | Detached review, explicit approval digest, owned accounts, authored capability envelope, bounded visible effects; persist intent/assessment/risks and component orders. No general precedent applicability or new material authority. |
| Faction decision | runner.faction_packet, accept_faction_choice | Exact actor-local packet and response, one decision/package per model faction per interval; communications/assessments/diplomatic records excluded from decision quota. |
| Resources | reserve_accounting, stock_accounting | Exclusive owned keys; external event writers rejected. Both validators explicitly reject economy projects, capacity actions, funding reserves, resource transfers, agreements and dynamic negotiation. Do not simply remove exclusions. |
| Matrix consequences | matrix_effects | Authored contribution after successful accounting; aggregate then clamp. Requirements checked before debits at the resolution boundary, not against earlier submission state. Private matrix rejects unconditional events/constraints; no earlier material writer in that supported path. |
| Dated developments | events.validate_dependent_events, resolve_dependent_events | Explicit current participant-visible guard, due boundary, bounded matrix update only; one shot in authored order. Threshold bounds not checked by this validator. Cannot create authority or spend owned stock. |
| Reviewed development selection | event_generator | Requires economy projects; reviewed template, dedicated unset outcome, scoped audience, optional active permission. Selection is not completion. Matrix compatibility is blocked upstream by accounting exclusions. |
| Independent agreement | actions.validate_agreements, resolve_agreements | Institutional slice permits only declared consent actions and outcome flags, rejects dependent events. Economic agreements use legacy transfers. Neither can simply be mixed with accounted matrix. |
| Negotiation | negotiation.apply, resolve | Reviewed terms, distinct proposer/recipient, issuer/grantee authority, explicit response, expiry/revocation/release. Transfers settle at due boundary using legacy writer. Matrix accounting excludes dynamic negotiation; private_play.resolve_turn and local_model.resolve_matrix_local additionally reject it. |
| Continuing undertaking | economy.resolve_projects | Authored sponsor, axes, stage counters, dependencies, permission checks; progresses automatically when eligible. Not dynamic admission or an actor-owned voluntary activity lifecycle. Incompatible with current matrix accounting. |
| Intelligence | communications, observations, diplomacy | Received statements, reports, subjective assessments and scope. Claims are not world truth. Avoid giving referee-only evidence to faction inference. |
| Recall | institutional_memory.recall, reminder_index, inference_context.project | Full authorized own orders and context; compact projection preserves current obligations and grouped recent rulings; old exact own-order turn recall. Counterpart filter is not general semantic precedent retrieval. |
| Continuation | phase_memory.derive, private_play.verify | Explicit stable actor and source/target digest mapping, completed predecessor and chronological successor. Historical records do not themselves grant live permissions/resources. |
| Terminal and replay | runner.verify_checkpoint, private_play.resolve_turn | Reconstruct ordered request origins and advances from initial state, compare exact digest; terminal private advance rejects. Core advance at terminal is an idempotent copy. Replay validates committed operations, not source entailment or semantic truth of descriptive prose. |

## Resolution ordering and risks

runner.advance first applies any dated unconditional event, then at interval
end reviews requests, checks matrix guards, resolves owned accounting and
aggregated matrix effects (or legacy review path), resolves agreements and
negotiation, then dependent events in authored order, generated developments,
projects, and checks. Private matrix admission currently excludes unconditional
events and constraints. Do not generalize opening-snapshot equivalence to
arbitrary mixed configurations. Same-boundary dependent events observe
earlier dependent updates; compiler should reject implicit same-boundary
read/write dependencies in its first slice, rather than silently relying
on list order. Matrix contributions and realized net changes are distinct.

observations.observe exposes matrix recent_developments only for the
designated participant and current minute; realized changes are filtered
to current visible keys. Other actors may see changed property reports
without seeing event identity. institutional_memory.recall retains top-level
developments from the separate template path, not full dependent-event
history. This is a concrete continuity gap: an old dependent event can
vanish from routine briefing and full institutional recall. Do not widen
the audience or infer event causation from public changes. Qualify exact
participant-scoped historical retrieval before claiming adaptive continuity.

Novel order guard implication is corrected in #517. The magnitude-per-cost
envelope still uses a separate candidate search from the per-effect support
check; a high-magnitude unrelated capability may subsidize a combination.
This is a conservative-model calibration/authority risk to reproduce, not
a claim of an exploitable observed failure. Do not loosen it further during
the first causal pilot.

Descriptive establishment and referee rulings are structurally validated
but text may contradict canon, imply consent or assert unearned resources.
Use trusted referee review and explicit typed operational references; replay
alone cannot establish semantic validity. Never parse prose as executable
authority. No unrestricted arbitrary state patch.

## Smallest representative vertical slice

Use the existing synthetic accounted matrix. Author a neutral conditional
process with explicit participant, visible bounded input, output and due
boundary. Compile to ordinary dependent_events and use existing scenario
validation, detached candidate review and deterministic replay. Preserve
baseline and compare prevention with adverse and beneficial consequences.
For first slice use distinct boundaries for dependencies, reject out-of-domain
thresholds and duplicate identities, and refuse writes to owned accounts or
unobservable conditions. No new scheduler, actor, resource or rules field.
Use a second synthetic configuration with different property/actor names
and time interval before claiming portability.

Next qualify descriptive establishment plus recorded reviewed order and
old-turn recall; add participant-scoped historical dependent-event recall
if demonstrated missing. Test supersession of descriptive facts separately
from mechanical commitments. The first actual institutional undertaking
should be represented by an existing actor and existing account/capability,
not by dynamic participant admission. An independent acceptance must use
an explicit supported operation, not a descriptive statement.

For negotiation, first isolate permission-only terms from legacy transfer
settlement. Examine whether a permission-only accounted scenario can be
admitted with explicit non-overlap validation and a sequential actor-local
exchange; keep all legacy transfer and project restrictions until separately
qualified. Determine how acceptance, response timing, simultaneous orders,
expiry and revocation affect packet validity and model decision quota.
Do not route an accepted permission directly into an unreviewed matrix
effect. Continuing activity must have separately validated capacity,
commitment and timing. No new project subsystem unless existing mechanisms
cannot represent a demonstrated material need.

## Negative controls and exit evidence

- Reject invalid identity, missing prerequisite producer where required by
  the candidate, out-of-bounds guard, unknown actor, hidden/delayed guard,
  unauthorized writer, conflicting same-boundary bindings, invalid horizon.
- Preserve earned prevention, beneficial outcomes, saturation bounds,
  accounting conservation, actual missed triggers and exact replay.
- Reject stale approvals, altered checkpoints, unauthorized scope, inferred
  consent, revoked/expired permission, terminal mutation, incompatible
  writer combinations and rule substitution. Include benign counterparts.
- Verify actor-local compact/full/history parity where relevant, fresh-process
  resume, old ruling retrieval and no hidden Event identity or rationale.
- Compare actual player affordances and decisions; structural correctness
  does not establish compelling gameplay or source fidelity.

III.S3 closes as an authority map only after review. III.S4a is the next
bounded implementation. Independent model play, private Corom calibration
and author UAT remain pending; no dynamic actor admission, generic
compiler framework, universal scheduler or new persistence store approved.

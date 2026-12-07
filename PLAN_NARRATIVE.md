# Narrative game development plan

## Purpose and scope

Develop AGE through actual RPG play: compelling, adaptive Adventures with distinctive characters, audacious GMing, emotional investment, meaningful choices and consequential continuity. AGE SimWar Runner is an experimental testbed, not a complete RPG platform. Current settings are Fear! and Sarna Len using native DXD. The [master plan](PLAN.md) governs shared priorities and delivery gates.

This is the sole active Narrative development queue. The [GM playbook](00_Meta/NARRATIVE_GM.md), [operations reference](00_Meta/NARRATIVE_OPERATIONS.md), [Chat gameplay guidance](00_Meta/CHAT_GAMEPLAY.md), [genre guidance](00_Meta/GENRE.md) and reviewed native sources govern play. The plan is not a second GM prompt. Earlier experimental documents and Git history are evidence, not standing instructions or active work queues.

ChatGPT plays both Pivoton and GM in exploratory development unless the author participates. AGE retains native authority, state, time, scoped knowledge, selection and replay. Record actor-visible intent before private GM material; render actual outcomes before the next intent. Same-context play is not independent role isolation, causal qualification or author UAT.

## Standing design commitments

- The GM Oath is to make the game interesting and fun. Exercise imagination and GM Fiat with audacity; challenge the Pivoton and create opportunities for wonder, achievement, relationships, humor, tragedy and triumph. Preserve canon, established Fiction, actual rules, player-owned decisions, earned accomplishments and legitimate adverse or terminal outcomes. Do not treat the prepared Adventure or action menu as a script.
- The Pivoton is pivotal to the experienced Story, not necessarily the cause of overarching Events. NPCs have independent knowledge, ambitions, emotions, relationships and actions. Use GM Fiat for compatible unestablished history and ordinary circumstances; persist material facts and their knowers. Use native authority for Tests and mechanical effects. Distinguish claims, beliefs, facts and established consequences. Do not require exhaustive off-screen simulation or native implementation of every Minor NPC.
- A Spotlight selects a meaningful experience. A Scene provides its circumstances. Neither is a unit of elapsed time, a prompt, a Test, a transaction or a fixed number of actions. A Spotlight may span several interactions; duration and boundaries follow the Fiction. There is **no fixed narrative-time cadence**. The values 12, 24 and 36 refer only to advisory completed-Spotlight allocations per Story in applicable profiles, not minutes; legacy counts remain valid for their configurations. Where private pacing is enabled, consult the existing No/Almost/Yes interface at meaningful boundaries and respect earned closure. Never expose or infer a hidden allocation.
- Use timeskips and montage between meaningful experiences where appropriate; skip uneventful routine rather than filling a clock interval. Preserve independent Events, deadlines, recovery, material choices and interruptions through supported time authority. Slow down for consequential encounters. Narrative focus and fictional time are separate.
- Dramatic Events introduce independent developments. Dramatic Primes stimulate possible developments. Semantic Primes stimulate exploitation of actual character Properties. Preserve AGE-owned selected-only delivery and existing treatment-specific triggers; they are not a Spotlight clock, mandatory realizations, redraw opportunities or a quota. Exploit Hooks & Cues, Leverage & Kompromat, Secrets & Lures, Desires, Demeanors, Psychology and Disability Traits, Heritage, Beliefs, Skills and relationships when relevant. Distinguish a creative association from a native entitlement, award or effect. Respect knowledge and consent.
- Propagate material consequences through the existing state, relationships, Events and Memory Book. Use native DXD outcomes, including opportunities for Hooks & Cues/XP, Favor, Drama, Inspiration, Stress, Fear! and Injury where supported, as creative material. Do not invent mechanical awards or spend optional resources without actual player authorization. Honor success; do not continually negate it to sustain tension.
- Deliver immersive, material-first prose: Gather, Develop, Grow, Braid, Paragraph Packing and Cold Critic as applicable; preserve viewpoint, distinctive dialogue, sensory and emotional material, whole feasible intent and actual results. No mandatory word count or compulsory dialogue. Retain native details on demand, not as a compulsory player-facing transaction log.

## Current findings

| Evidence | Finding and limitation |
| --- | --- |
| [Seal exploratory play](docs/narrative-v48-chat-experience-first.md#v49-execution-and-review--2026-12-07) | Three Spotlights; native continuity verified. GM introduced an accusation but mediated it conservatively. Preserve the continuation checkpoint. |
| [Second Whistle A/B](docs/narrative-v50-adversarial-gm.md#v52--n483b-executed-expanded-oath-b-2026-12-07) | Three Spotlights per arm; replay verified. Expanded Oath B produced more concrete lived circumstances, rescue and revelation; A had one native Test, B four. Both lacked explicit optional Favor consent. Major NPC Prime coverage gap remains. Same-context, fixed-order results cannot establish causal superiority. Preserve both checkpoints and the paired opening. |
| [Literary realization](docs/narrative-v43-live-literary-restoration.md) | Material-first narration can restore fuller prose; length is not experiential quality. |
| Human GM reference | Preliminary transcript sampling of ten Glass Cannon Time for Chaos S4 E7–16 episodes suggests interruption, consequence propagation, personalized adversity, NPC initiative, meaningful mechanical realization, relief and temporal compression. Existing AGE/DXD mechanisms already correspond to many observed techniques. Captions were retrieved, but not persisted as a reusable corpus; sampling is selective, speaker attribution uncertain, and published Adventure material is not proof of improvisation. No reliable population frequencies or independent evaluation yet. |

The major unresolved problem is consistently compelling dramatic behavior, not a demonstrated lack of generic engine features. The mistaken conversion of Spotlight counts into minutes demonstrates semantic drift in conversational summaries; ambiguous plan language and accumulated historical directives are additional risks. The [bounded fidelity audit](docs/narrative-semantic-fidelity-audit.md) found current character context and dramatic guidance preserved in both projection modes, with recoverable older facts; compact was larger in 12 of 13 sampled states. Confirmed issues are guidance ambiguity, missed interaction Prime opportunities, optional Favor allocation and narrative/reporting fidelity. General compaction causality remains unqualified.

## Current ordered implementation roadmap

| Order | Status | Work and exit |
| --- | --- | --- |
| SFA.1 | DONE (bounded audit) | [Semantic fidelity gap register](docs/narrative-semantic-fidelity-audit.md): 13 replay-verified state comparisons, native allocation/interaction/recall probes, 33 focused tests passed. Current Core manuscript path unresolved; pinned reviewed text used. No general compaction-causality claim. |
| SFA.2 | NEXT | Correct the confirmed Oath/Spotlight guidance ambiguities, interaction-level Prime facilitation and explicit optional resource allocation/ledger review. Clarify compact recall and actual omission diagnostics; verify affected behavior. Preserve existing runtime policies and historical treatments unless a specific change is justified. |
| HGM.3 | PENDING | Deepen human GM behavioral reference using the existing ten-episode corpus: persist permitted reference material privately, segment and annotate with time-linked evidence, distinguish GM/player/authored origin when knowable, map each technique to existing AGE/DXD affordances before proposing additions. Sampling can proceed without blocking native play if captions cannot be recovered. |
| N48.3c | PENDING | Resume Second Whistle C: exact expanded Oath B plus separate-in-purpose Cooperative/Adversarial proposals and Director selection on the original equivalent opening; three substantive Spotlights or genuine earlier closure. Preserve the A/B treatment conditions and explicit resource consent. |
| N48.3d | PENDING | Compare A/B/C on lived developments, characterization, agency, tension, personal significance, consequences, continuity and overcorrection. Decide whether either experimental supplement merits retention. |
| N48.4 | PENDING | Extend a promising or diagnostically useful trajectory beyond opening exchanges; exercise consequences, independent developments, timeskips, relief and payoff. Keep Seal available for contrast. |
| Q | PENDING | Independent inference, fresh-context handoff, representative generated Adventure, native/scoped integrity qualification, actual completed Adventures and separate author-led UAT. Compare vanilla LLM and AGE-augmented gameplay where useful. These are acceptance obligations, not prerequisites for current design iteration. |

### Semantic fidelity audit

Compare original author decisions and reviewed native source sections with the active GM playbook, operations reference, actual full/compact GM projections, targeted recall, host delivery and captured gameplay. Include at least:

| Area | Failure to investigate |
| --- | --- |
| Oath and Fiat | Creative authority reduced to procedural compliance; inherited experimental prohibitions or unnecessary permission checks; loss of affirmative responsibility for dramatic experience. |
| Spotlights, Scenes and time | Counts converted into durations or quotas; transaction-sized Spotlights; routine activity instead of timeskips; temporal boundaries conflated with Prime delivery. |
| Dramatic Events and Primes | Independent developments suppressed; creative provocations treated as mandatory, or neutralized after delivery; consequences not propagated. |
| Character affordances | Properties lost, reduced to dialogue flavor or conflated with rules; insufficient actor-specific context/Prime coverage, Leverage & Kompromat, Secrets & Lures and Hooks & Cues. |
| Mechanical and narrative authority | Optional expenditure without consent; unsupported effects, missing Test ledger inspection or unjustified Tests; native authority mistaken for a prohibition on ordinary GM Fiat. |
| Memory and projections | Material facts, independent actors, unresolved threads, permissions or character affordances omitted, distorted, stale or inaccessible; knowledge leakage. |
| Literary realization | Proposal mistaken for final player-facing prose; inconsistent viewpoint; missing meaningful reactions or whole-intent coverage. |

Classify each finding as confirmed, suspected, rejected or not assessable. Name the exact source and conflicting meaning only where necessary to verify the correction. Distinguish conversation summarization, documentation, projection/retrieval, facilitation and actual native implementation. Compare equivalent full/compact packets at real opening and consequential boundaries; inspect targeted retrieval and actual final gameplay, not packet size alone. Do not assume every omitted detail is a defect; test whether relevant information is available and used when required. Preserve author terminology. Maintain one concise authoritative guidance entry rather than accumulating amendments.

Do not retrofit completed A/B or historical controls. If an audit correction changes a treatment's creative instructions or native behavior materially, either execute C with the original frozen conditions and disclose the discrepancy, or authorize a fresh matched comparison; do not present changed conditions as equivalent. Record actual Test ledgers, resource decisions, scoped facts and Prime dispositions; verify native replay and paired integrity. No forced injury, Test, Prime use, calamity, escalation or conclusion merely to fill metrics.

### Human GM reference and Adversarial GM

Use observed techniques as creative possibilities, not a checklist or a new simulation subsystem. Investigate how existing Dramatic Events/Primes initiate interruptions, how the GM sustains and transforms consequences, how NPC Properties yield independent friction, how native results change circumstances, and when the GM chooses to skip time or allow relief. Track cliffhangers, revelations and payoff without making them mandatory at every Spotlight.

Use the [experimental Oath and role procedure](docs/narrative-v50-adversarial-gm.md) for the frozen comparison only. Cooperative GM seeks opportunities and achievement; Adversarial GM seeks audacious complications, unresolved threads, conflicting desires, personalized adversity and surprising developments. Director balances these contributions under the GM Oath without preemptively domesticating them or negating earned outcomes. AGE resolves actual native effects. These are conceptual creative responsibilities, not independently running agents. Retain only after review and author agreement.

## Deferred scope and acceptance

Defer local model deployment/benchmarking, custom inference harnesses, separate-agent orchestration, cross-project retrieval/database optimization, extensive Prime library expansion, exhaustive DXD coverage, generalized character design, additional settings, and new narrative subsystems unless a specific demonstrated need or explicit author decision warrants them. Keep the eight formal openings and all original experiment artifacts intact. Preserve author-approved deferred character-selection/personalization and import ideas as product possibilities, not current deliverables. Service/UI and Grand Tactical retain the master plan gates; Strategic remains independent.

Evaluate actual experience: anticipation, surprise, distinctive characters, personal significance, player agency, consequence, emotional investment, verisimilitude, pacing and payoff. Assess mechanical fidelity, replay, privacy and handoff independently. CI, same-context rehearsal, independent inference and author UAT are different forms of evidence. Do not claim AAA experiential qualification before demonstrated gameplay and author acceptance.

Keep this plan concise: update the queue and relevant findings in place. Do not append historical NEXT/WIP blocks, repeated PR/CI identifiers, obsolete implementation instructions or speculative tasks. Preserve useful experimental evidence in dedicated records and Git history; keep native source bindings, actual committed history and replay-critical provenance intact.

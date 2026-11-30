# Development plan — playable, consistent games

## Purpose — AGE experimental testbed

AGE SimWar Runner is a bounded executable testbed for Amazing Game Engine (AGE), not the definitive AGE implementation. Develop playable games to test, refine, reject or validate AGE concepts through actual use. Reuse applicable lightweight Property Sheets, stable IDs, scope facets, TickPolicy, Location/Event Sheets, simplified Event Generators and authoritative state semantics where useful; do not implement full AGE subsystems merely for architectural conformity. Record reusable findings, counterexamples and limitations in the existing plans or architecture notes, and propose upstream AGE changes separately when evidence warrants them. A successful runner experiment is evidence, not automatic adoption into AGE.

**AGE Enterprise is an entirely separate, future effort.** It is outside the scope of this project and is not a deferred SimWar deliverable. Neither the ChatGPT runtime nor the eventual full-stack SimWar service constitutes an AGE Enterprise implementation. Testbed findings may inform that future effort, but its architecture, roadmap, requirements and implementation must be established independently. Do not introduce Enterprise requirements into SimWar or treat the testbed's completion as Enterprise acceptance.

## Experimental sufficiency — author direction 2026-11-28

The runner is an experiment for learning what should inform full AGE, not a production implementation of AGE or a complete implementation of any native ruleset. An increment must address a material gameplay distinction, a testable architectural or experiential question, a demonstrated defect, or an existing qualification requirement. Prefer the smallest representative implementation; do not port whole catalogs, character-generation pipelines or rules families merely to increase coverage. Native correctness for supported actions remains mandatory. Unsupported mechanics remain explicit limitations, not invented prose outcomes.

**Narrative scope for this cycle:** Fear! first and Sarna Len second, both native DXD. SH44SER narrative gameplay, Mai Appollonia Yo! and Apocalyptic Seizure! are DEFERRED outside the current narrative exit gate. Preserve SH44SER strategic work, Great War strategic scope, shared provenance/retrieval and existing implementations. Cross-setting narrative qualification within one rules family is evidence of portability across those settings, not proof of support for arbitrary systems.

**Experimental closure and transfer:** record in the existing track checkpoints the question or hypothesis, smallest representative test, actual observations and counterexamples, supported boundaries, unresolved defects, and recommendation for full AGE (adopt, refine, reject or investigate). Prioritize state off-loading/long-play continuity, meaningful choice and consequence, source/character/institution fidelity, independent developments, literary/strategic presentation and the division of responsibility between LLM and deterministic scripts. Stop expanding features once the agreed representative experiments and material corrections are sufficient; no required percentage of native corpus coverage, exhaustive parity or speculative production refactor. Existing mechanical verification, author-led UAT, P3 service and P4 Grand Tactical gates are unchanged. Transfer findings independently; no assumption that full AGE must reuse runner code or schema.

**Sarna Len Phase II direction (author-approved):** use a heroic fantasy potpourri rather than intrigue alone. Exploration, companionship, political intrigue, heroic adversity, combat, magic, mystery, religion, rewards and wonder may interact organically; no mandatory encounter checklist or exhaustive native rules port. Solo City — Corom, “City of Shadows” — is a promising candidate test-bed, not yet a selected or compiled adventure. Review its canonical corpus and determine a bounded premise later; retain the single Sarna Len adventure scope and existing sequence. Visual UX remains Phase V.

## Principal design differentiator — adventure, not branching script

Author direction (2026-11-29): treat an AGE adventure as a tabletop RPG adventure interpreted by a GM and participants, not a finite dialogue tree. The gist, setting, established causal premises, characters, stakes and native rules give it identity; the actual sequence of encounters, methods, discoveries, alliances, consequences and ending unfolds through interaction. A fresh playthrough should offer genuinely different plausible experiences without requiring a player to reload a fork or repeat a scripted route. Distinct GMs, protagonists or groups may interpret the same premise differently. Variation is not mandatory randomization, arbitrary retconning or guaranteed novelty.

- Author situations, motivations, constraints, causal mechanisms, possible developments and consequences rather than mandatory paths. Authored opening scenes, conditional encounters, clues, dramatic beats and endings remain useful; none is a compulsory story checkpoint unless causally required. Preserve frozen scenario truth and established session facts.
- Accept natural-language intent as the primary action interface. Suggested choices are navigational affordances, not an exhaustive menu. Interpret unfamiliar methods using native authority and actual circumstances; when unsupported or infeasible, explain the real constraint or offer a grounded alternative, without inventing permission, outcomes, tests or capabilities.
- Let independent actors, time, evidence, commitments and native resolution alter subsequent opportunities. Permit missed clues, declined hooks, failed approaches, materially different objectives and legitimate terminal failure. Do not protect a predetermined plot by moving evidence, nullifying consequences or forcing a return to an authored branch.
- Distinguish deterministic replay (same pinned opening, seed and committed inputs reproduce state) from experiential replayability (new decisions and legitimately different GM judgments produce different causal histories). Save/resume is continuity, not a required branch-selection mechanic; deliberate alternate playthroughs may start anew.
- Qualification in existing Phases II–III: compare contrasting trajectories from the same reviewed adventure premise, including at least one feasible non-menu intent and one meaningful refusal, failure or changed approach. Record whether differences arise from actual state, actor decisions and resolved consequences rather than cosmetic prose or RNG alone; verify consistency, source fidelity, scope and replay independently. Include observed repetition, forced convergence, arbitrary variation and unsupported intent as counterexamples. Reuse existing scenario trials; no additional scenarios, branching-tree generator, procedural content subsystem, or Phase I feature expansion implied.

## Investigative momentum — author direction 2026-11-29

This is an application of existing native DXD, not an imported GUMSHOE methodology or a new resolution layer. Primary authority: [Book II — Tests](https://github.com/robert-kurcina/vault-sarnalen/blob/009cb52ab896097b4eeaa33408426b1e85db91bb/book-rewrite/02_Master_Manuscript_Entries/02_DXD_Core_Rules.md#SL_505_tests) and [Book VIII — Game Mastering](https://github.com/robert-kurcina/vault-sarnalen/blob/009cb52ab896097b4eeaa33408426b1e85db91bb/book-rewrite/02_Master_Manuscript_Entries/08_Game_Mastering.md), particularly the GM Oath, improvisation, Rule of Fun/Cool/Verisimilitude, Dynamic Narrative, Lore Drops, Running the Scene and Scenario Outline. GUMSHOE is a corroborating historical design influence; no core-clue entitlement or new clue currency is imported. Use the existing [GM protocol](00_Meta/NARRATIVE_GM.md) as operational guidance.

Retain only the practical clarifications: give authorized baseline observations and plainly known character information before Tests for additional uncertainty; prepare redundant independent clue paths for important deductions when plausible (Three-Clue heuristic, also documented for SH44SER Leverage); preserve earned observations, causal access, player interpretation and legitimate failure. These are applications of native Cues, Clues & Locks, Lore Drops, Tests, Degrees and Event Clocks. No mandatory clue count, moved clues, automatic success, forced plot advancement or fabricated alternatives. The Rule of Cool encourages memorable plausible outcomes, not reversal of committed consequences or plot armor.

Assess these behaviors within existing Phase II–III trajectories and [Chat play qualification](docs/narrative-chat-play-qualification.md), not a separate workstream. No new Phase I package, mechanics, schema, scenario or qualification campaign.

## Goal

Play a complete game in one ordinary ChatGPT conversation, from authorized GitHub sources or an uploaded standalone ZIP. ChatGPT interprets decisions and presents results; Python validates and commits state. Frozen configuration, engine revision, seed and recorded inputs must replay exactly.

Keep Python, JSON and existing CLI entry points. Favor playable vertical slices over infrastructure. Add a property or mechanic only when it changes a meaningful game decision, consequence or continuity requirement.

## Shared persistence and inference-context contract — 2026-11-28

Author-approved direction: the conversation is expendable, the simulation is
persistent, and inference context is reconstructible. One ordinary ChatGPT
conversation remains a usability target, not a persistence dependency. A
different conversation, provider compaction or compatible replacement model
must not invalidate a committed campaign.

Keep canonical knowledge, frozen scenario configuration, current authoritative
state, historical rulings/inputs/results and material institutional or character
memory available outside transient inference context. These are logical
responsibilities, not six new stores. Reuse the pinned compiled sources,
existing checkpoints, ledgers and scoped recall mechanisms. Persist relevant
qualitative intent, rationale, provenance and commitments as well as quantities
where consequential; do not promise recovery of unrecorded utterances or
unavailable source bytes. Derived summaries and compacted conversation text
are projections, never replacements for authoritative records.

Routine model exchanges should assemble current actor-scoped position,
constraints, goals, unresolved obligations and relevant historical precedents,
rather than retransmit the complete ledger or depend on conversation memory.
Use bounded recent context plus targeted older recall, with explicit access
checks and provenance. Permit additional retrieval when a consequential ruling
requires it; missing necessary evidence means unresolved judgment, not
fabrication or arbitrary truncation. Record model proposals only as appropriate;
accepted rulings and executed consequences must survive without re-inference.
Changing models may change future judgments, not prior committed outcomes.

Qualification: resume a pinned session in a fresh context using only its
authorized runtime artifacts; recover a material older fact omitted from the
routine packet; verify scope isolation and exact replay; compare routine packet
size and checkpoint verification cost at opening, intermediate and terminal
positions. Report model substitution separately from actual model testing.
Measure before optimizing; no fixed token ceiling, mandatory vector database,
new persistence service, compaction algorithm or speculative replay rewrite.
Use the existing narrative and strategic vertical slices and their native
pacing. Longer campaigns are an architectural objective, not a new release
gate or an excuse to expand the current scenario scope.

## Scenario configuration ownership — 2026-11-27

Author-approved: SimWar is a reusable testbed for multiple game systems, not a SH44SER-specific implementation. Expected source vaults include vault-sh44ser, vault-age, vault-fear, vault-may, vault-asrpg, vault-sarnalent, vault-great-war and vault-solo-city; additional vaults may be added. This list expresses potential future compatibility, not verified current support or a commitment to implement each setting in this cycle.

The runner owns scenario definitions, minimal derived faction/character/location properties, scenario-specific tests and packaging. Vaults own the full rules and lore and remain read-only dependencies. Extract only gameplay-relevant information with dated source references and distinguish canon, derived values and hypothetical assumptions. Freeze a self-contained compiled scenario for play; no live vault access should be required during adjudication. Reuse existing compiler, runtime and schemas before introducing any adapter. Preserve native system differences. Do not require a separate content repository, duplicate lore database or blanket vault export.

Store publication-approved scenario configurations in the runner under existing conventions; organize by system/campaign when useful without moving existing fixtures unnecessarily. Private source bytes and unapproved derived content must not enter this public repository, including Git history, CI logs and public artifacts. Local ignored staging and authorized private delivery are acceptable for restricted inputs; no separate repository is required. Review publication scope before committing actual content. A draft is not a reviewed playable registration. This supersedes conflicting historical ownership notes; no change to vault authority or existing reviewed scenarios.

## Shared game-length design

Author-approved game-length targets are 6 (Short), 12 (Standard) or 24 (Extended) consequential player decisions: Critical Decisions in strategic play and Spot-lights in narrative play. Narrative scenes and strategic simulation Turns are distinct from these pacing units. Intermediate actions, reading, clarification, mechanical resolution and autonomous developments do not automatically consume a player's decision budget. The 20-decision target is superseded; retain historical evidence and legacy fixture durations until deliberately adapted. Do not equate LLM exchanges or elapsed fictional time with the pacing budget. Each gameplay track owns its terminology and implementation.

## Shared consequential information and world establishment

Author direction (2026-11-27): share applicable implementation concepts across strategic and narrative gameplay. This section is the common design authority; track plans own domain-specific sequencing and evidence. Existing implementations are pilots, not proof that a shared API already exists.

### Common semantic contracts

| Concern | Shared invariant | Domain-specific interpretation |
|---|---|---|
| Objective state | Canon, reviewed opening assumptions and committed runtime facts remain distinguishable; reference existing authoritative properties rather than duplicating them. | Character/location/object state versus faction/infrastructure/resource state. |
| Communication | Stable material claim ID, speaker, explicit recipients, time, scope, proposition reference when available, causal/source references; retain corrections and contradictions without rewriting history. | Dialogue/disclosure versus diplomatic statement, report or intelligence exchange. |
| Epistemic state | Receipt, access, belief, suspicion, inference, stale information and speaker intent are distinct. No automatic propagation, belief, truth promotion or inferred player inner state. | NPC knowledge/stance versus faction intelligence/assessment. |
| Establishment | Referee may propose scoped, plausible new session facts under delegated authority; distinguish descriptions from consequential effects. Stable IDs, provenance, visibility, prior-value guards for changes. No canon edits or unearned evidence/resources/authority. | Local objects and details versus administrative bodies, facilities, reports or circumstances. |
| Commitments and permissions | Separate statement, intent, offer, authorized consent, active obligation/permission, fulfillment, refusal, expiry and revocation where supported. Consent must come from the actual authorized actor, not a model assertion on its behalf. | Custody/access/Keys versus grants, treaties, inspections and institutional obligations. |
| Consequential developments | Typed prerequisites, authorized effects, eligibility, timing, visibility and one-shot/idempotence rules where applicable. Event creation is not event fulfillment. | DXD Clocks/Locks/Triggers/Events versus strategic conditional developments and deadlines. |
| Persistence | One authoritative checkpoint/history per session; derive projections, current assertions and relationship history from recorded inputs and existing state. Exact mechanical replay does not require regenerating prose. | Preserve native time, RNG, pacing and mechanics in each track. |

Use a common two-pass interaction process: retrieve actor-scoped facts and relevant history; formulate proposed communication or developments; extract and classify consequential content; validate against current revision, actual authority, provenance, visibility and preconditions; commit atomically; reconcile with committed results before presenting. Do not advance time, consume RNG or change state for rejected batches or purely informational exchanges unless a native rule explicitly requires it. Free-text semantic truth and actual consent cannot be proven by structural validation; the referee must check grounding and the player's actual words. Persist only material information, not every utterance. Do not silently repair missing records by retconning established facts.

### Shared implementation coordination

| Workstream | Initial implementation lead | Reuse and acceptance |
|---|---|---|
| Claim/proposition identity, receipts, stance and scoped history | Narrative (existing v44–v46 pilots) | Strategic adapts faction reports and beliefs; extract small common helpers only after both use cases demonstrate compatible semantics. |
| Scoped establishment, entity properties and prior-state guards | Narrative (v47–v49 pilots) | Strategic adapts non-canonical descriptive facts; domain adapters own eligibility and material effects. |
| Consent, permissions, commitment lifecycle | Joint; strategic existing agreement/negotiation and narrative custody/permission pilots | Share authority/lifecycle validation where compatible, not domain resource or DXD adjudication. |
| Conditional developments, Event Generator and scheduling | Joint; strategic owns isolated generator qualification, narrative owns native clock/trigger integration | Compare existing event/predicate paths first; reuse typed guards/provenance, not a universal scheduler or effect DSL. |
| Revision-bound transactions, scoped projections, replay, persistence | Joint, existing core runtime | Share proven utilities, preserve versioned checkpoint compatibility or explicit migration/restart guidance. |

Each track must inspect the other track's current implementation and this contract before adding overlapping capability. Name the first adopter and intended second adopter in its PR; distinguish shared candidate, implemented in one track, reused by both, and qualified by both. For shared changes, include representative regression coverage for both modes or record the second adopter as pending; no claim of common qualification from one track alone. Coordinate overlapping files and use small coherent PRs; neither track waits for a universal abstraction. Avoid duplicate authoritative stores, speculative framework extraction, mandatory schema migration, general ontology, or new database. Retain portable JSON and existing read/save boundaries; the author-approved narrative SQLite read-only projection is an existing exception; defer durable database authority or other storage until the service gate or measured need. Record compatibility and known semantic limits in the relevant plans.

Priority: existing release blockers and narrative P0 experiential work retain precedence; strategic P1 information/interaction vertical slice runs alongside source compilation and roster work. Shared contract work is PENDING until implemented and qualified; existing pilot evidence remains in track plans. No new upstream canon or AGE Enterprise scope.

## Historical technology and capability fidelity

Author-approved direction (2026-11-27): use recognizable real-Earth technology through the 2003 divergence except where dated SH44SER canon specifies an override. After the Conflagration, use the setting's own chronology, not a presumption of real-world technological diffusion. Distinguish existence, access, maturity, operational readiness, infrastructure, personnel, resources and legal authority. Do not solve a historical problem using a later technology or institution. Apply this check to scenario preparation, generated claims, established facts, permissions and proposed developments in both tracks. A claim about a capability is not proof of access or readiness.

For early Conflagration consim, rely on existing native project capacity axes, stocks, reporting delays and scoped availability. Historical fidelity is P2 generally and P1 when it materially constrains a decision; no comprehensive equipment database or technology simulator. Preserve compatibility with Native GTL, signed domain JTL, provisioned access, maturity and CTL where relevant for later Reconstruction and post-Reconstruction scenarios. Dedicated mechanics are DEFERRED until a concrete scenario needs them. See [strategic technology direction](PLAN_STRATEGIC.md#dated-technology-and-capability-direction). Do not expand SH44SER merely to support the runner.

## Contextual recall and decision support

Author-approved (2026-11-27): do not require players to remember the conversation transcript. Proactively surface materially relevant previously accessible information when it becomes relevant again; before consequential decisions, recall earlier commitments, contradictory reports, unresolved matters, constraints, opportunities and actual decisions. Offer read-only on-demand recall and resumption briefings. Preserve actor-specific access, provenance and dates; never disclose hidden truth, private counterpart intentions or unreceived information. Do not invent past interactions, infer player beliefs or force consistency with past decisions. Deliberate reversal remains possible subject to native adjudication. Do not mechanically advance time, consume decisions or mutate state merely for recall.

P0 standing presentation/qualification requirement across both tracks; P1 incremental retrieval implementation. Derive from existing authoritative records; no duplicated memory store or comprehensive transcript persistence. Prefer concise relevance over repeated exhaustive history. Use actual resumed-game and contextual decision samples for acceptance; mechanical projection tests alone do not qualify reminder quality. Narrative owns character-scale cues and notebook/relationship recall; strategic owns institutional staff-style briefings. Shared helpers only where compatible. The author-approved narrative SQLite index and contextual ranking are implemented; optimize only after measured need.

## Priority and status discipline

Use this master plan as the shared priority authority; PLAN_STRATEGIC.md and PLAN_NARRATIVE.md maintain their own ordered deliverables and evidence. PLAN_GRAND.md records the deferred cross-scale track. Keep one shared engine with independent gameplay modes. Apply the following vocabulary in the master plan and all three track plans:

| Status | Meaning |
|---|---|
| DONE | Deliverable meets its stated exit criteria; record evidence (PR, test, actual play or author acceptance as applicable). |
| WIP | Actively being implemented or qualified; state remaining exit criteria. |
| NEXT | Highest-priority ready work in the relevant track; promote to WIP when started. |
| PENDING | Accepted backlog item, not yet selected. |
| BLOCKED | Cannot proceed until a named dependency or decision is resolved. |
| DEFERRED | Deliberately postponed until a stated gate or demonstrated need; not active work. |
| REJECTED | Explicitly declined approach or scope; record rationale, reconsider only with new evidence or author direction. |

Priority is independent of status: P0 = release/qualification blockers; P1 = current playable vertical slices; P2 = subsequent accepted gameplay improvements; P3 = deferred post-qualification delivery; P4 = Grand Tactical, the lowest master-plan priority. Within a priority, dependencies and demonstrated gameplay value determine order. Keep WIP small, use the existing two track plans rather than a new tracker, and update status/evidence at each meaningful checkpoint. Do not mark gameplay DONE merely because a PR merged or CI passed. Split implementation, mechanical verification and experiential acceptance when their statuses differ. A blocked task does not prevent independent work. Avoid promoting deferred infrastructure ahead of the Chat gameplay gate.

## Historical status — 2026-11-26 (superseded; evidence only)

- DONE: deterministic clock, actor views and objectives, resource accounting, scheduled events, checkpoints/replay, source compiler, participant profile compiler, campaign catalog and selected scalar continuity.
- DONE: four short public civic fixtures; PR #80 adds one-shot conditional institutional events with visible prerequisites, guarded debits and recorded outcomes.
- DONE: Fear! Boothbay v15, Castine v8 and Ram Island v3, shared bounded DXD, derived Attributes, Concerns, Favor, Inspiration, Morale and Psychology. PR #78 tests and bundle CI passed (45814058341, 45814058241). Player-led Boothbay Chat trial completed with negative gameplay feedback; execution verified, experiential qualification WIP. PR #79 inline icons merged. See [DXD migration](docs/dxd-migration.md).
- DONE: scripted Fiji 12-turn strategic alternatives, resource guards, actor visibility and exact replay (vault-sh44ser #993, run 45873529443; export step failed separately).
- DONE (mechanical): strategic decision support and one-turn resolution (#97), connector source adapter (#99), Critical Decision pacing (#102; CI 45881735000/45881734972), and actual private portable scenario qualification (vault #995, run 45882376581, artifact 15147307624). Fiji is a mechanical regression fixture, not the standard consim design.
- DONE (mechanical): strategic cooperation and negotiation (#124, #126), consequential diplomatic decisions (#127), and bounded same-project strategic continuity (#131; Tests 45902970747 and bundle 45902970730).
- NEXT (P0 strategic): repair merged #273 CI regressions, audit reusable resource accounting and reconstruct the 1524–1523 BCE Great War opening for the approved Twilight Wars matrix campaign. Conflagration mechanical drafts retained; canonical compilation blocked and author UAT deferred. See [strategic plan](PLAN_STRATEGIC.md).
- WIP (P1): strategic experiential qualification (author-led testing deferred at author request) and dependency ownership migration. Follow scenario configuration ownership above; migrate generic SimWar-specific tools out of SH44SER only after a verified replacement. Do not expand mechanics merely to hit a decision quota.
- DEFERRED (P2): first bounded Sarna Len scenario, until the narrative foundation is qualified.

## Development phases and immediate priorities

**Controlling roadmap — revised 2026-11-30.** Phase numbers describe product maturity, not priority classes. This seven-phase roadmap supersedes earlier Phase I/II labels and historical ordering in all track plans. P0–P4 remain defect/priority classes; do not infer priority from phase number. The objective is AAA-caliber experiential design within the limits of an LLM-driven testbed, not a claim of AAA production value. Evaluate agency, writing, pacing, coherence, interaction friction, reliability and sustained engagement rather than feature count.

| Phase | Status / priority | Deliverable and exit gate |
|---|---|---|
| I — Engine closure and playable baseline | DONE (CI) | #405 merged; Tests 46384681846 and bundle 46384681871 passed. Representative native integration, actual expenditure, persistence/replay and packaged delivery qualified. No author experiential acceptance implied. Conditional unsupported mechanics remain deferred until demonstrated need. |
| II — Adventure and campaign experience | WIP P1 | Finish reviewed playable Boothbay, The Last Dry Road and one Sarna Len heroic fantasy adventure. Freeze Boothbay content; close the Last Dry Road through bounded emotional/support recovery, distinct relief protagonist, practical agency, source review/admission and contrasting complete rehearsals. Then review Corom for the single heroic fantasy slice. Strategic feature freeze: retain Great War and Conflagration structural evidence. Exit: reviewed playable delivery, contrasting complete mechanically verified trajectories with legitimate endings and non-menu intent, native/source fidelity, documented limitations and AGE findings. Independent model experience and author acceptance belong to Phase III. |
| III — Chat-first polish, continuity and acceptance | PENDING P1/P0 acceptance | Measure retrieval, context/replay costs and fresh-session continuity; reduce demonstrated friction, redundant recaps and mechanics exposure. Exercise actual independent LLM moderation, free-form intent, choices, reminders and narrative/strategic presentation. Prepare UX requirements, journey sketches and illustrative controls in Chat only, not a service or frontend. Exit: mechanical qualification, transferable AGE findings and separately recorded author-led UAT approvals for both modes. UAT remains author-deferred until resumed; report development readiness separately and stop speculative feature work while awaiting it. |
| IV — Interactive gameplay UX vertical slice | DEFERRED P3 | After dual Chat-first author approval, author-review low-fidelity workflows, then implement minimum authoritative service/browser vertical slice for narrative and contrasting strategic play. Prioritize readable scene/dialogue, meaningful options plus free-form intent, evidence notebook, characters/resources, strategic decision workspace, progressive disclosure and revision-bound confirmation. Exit: author can start, play, inspect, recall, decide and resume each mode with same mechanical results and no secret leakage. |
| V — Visual presentation and spatial experience | DEFERRED P3 | After Phase IV vertical slice, implement hierarchical physical geography and reproducible script-driven maps at appropriate scales (region, settlement, local site, interior, tactical and thematic views), stable reviewed visual anchors, optional image-generation decoration, small contextual modules and revisitable Memory Book assets. Existing topology remains gameplay authority; reviewed physical geometry must preserve route constraints, terrain, elevations and scale consistency. Generate layouts deterministically from authored constraints and pinned seeds; preserve established geometry when progressively elaborating locations. Script owns geometry, labels, current position and visibility; image provider owns decoration only. Travel costs alone do not establish physical distances. Reuse stable asset IDs and separately render changing state overlays. No secret geography in player-facing render inputs. Exit: consistent, useful, accessible visuals with preserved state and text-only fallback. |
| VI — Product-quality refinement and delivery | DEFERRED P3 | Iterate on observed usability, accessibility, responsive layout, responsiveness, error/recovery, save/resume, privacy/authorization and stable distribution. Establish consistent visual/interaction language; optional audiovisual assets only if specifically justified. Exit: author-led service usability acceptance of both independent modes, reproducible replay, reliable complete play and documented operating boundaries. No implied AAA asset budget, full ruleset port or production platform. |
| VII — Grand Tactical exploration | DEFERRED P4, lowest | Separate optional cross-scale experiment, not a prerequisite for independent modes or service completion. Reconsider only after both independent author-led UAT approvals and completion or explicit deferral of higher-priority delivery work, with explicit author authorization. No speculative prerequisites. |

Phases I–III may progress independently in narrative and strategic tracks; do not force the strategic track to wait for narrative or reopen completed strategic mechanics. Phases IV–VI retain the existing dual author-led Chat-first approval gate. Phase VII is optional. Keep a single active bounded package per track; new work must repair a demonstrated material defect, satisfy a named exit criterion, or receive explicit author approval. Otherwise defer. No fixed PR count, completeness percentage or speculative feature work.

**Phase II scope freeze (author-approved 2026-11-30):** One remaining representative emotional recovery/support increment, not exhaustive Psychology coverage; implement only source-supported effects, state any unresolved Index Minutes or temporary-floor semantics, and do not invent a permanent cure or force a hug, crying, or consent. Then prioritize adventure content, source review, authorized playable delivery and terminal rehearsal over runtime expansion. Broader referents, actor-specific gated NPC movement, general schedulers, transportation and comprehensive trait support remain deferred unless required to close a material adventure defect. Mechanical readiness does not prove literary quality; Phase III must exercise actual independent LLM play, fresh-context continuity and separate author UAT for both modes. No new prerequisite for strategic readiness or service entry.

**Separate future research (DEFERRED, not a new phase or exit gate):** After Narrative qualification, consider an automated single Pivoton using actor-scoped intent input, then only if useful an autonomous ensemble separating actor, controller and POV. Preserve single-PC death/catastrophic-failure terminal behavior. Evaluate causal coherence and literary value independently; a plausible simulation may be dramatically uninteresting. AIGen Storygen retains thematic, compositional and editorial authority. Consider a versioned simulation artifact contract only after evidence of benefit; no direct coupling, multi-PC refactor, production integration or mandatory Storygen dependency in this cycle. Strategic history may eventually supply dated provenance-backed inputs, not a merged engine.

**Experience priorities:** (1) dependable agency and consequence; (2) compelling character/world continuity and credible escalation; (3) understandable choices and timely recall without mechanical micromanagement; (4) distinct, authored-quality scenario experiences; (5) low-friction interaction and recovery; (6) presentation polish. Validate through real play and observed failures, not just automated tests or attractive mockups. Preserve death/catastrophic failure as terminal. The LLM interprets and narrates, the engine adjudicates and commits; retrieval scores are advisory. Track CI, scripted rehearsal, actual model play and author acceptance separately.

The [narrative roadmap](PLAN_NARRATIVE.md#current-ordered-implementation-roadmap--2026-11-27) and [strategic roadmap](PLAN_STRATEGIC.md#current-ordered-roadmap--2026-11-28) provide controlling execution packages. Earlier checkpoints remain evidence, not active tasks. Native DXD narrative scope remains Fear! and Sarna Len; no additional setting or campaign expansion.

## Grand Tactical entry gate — lowest priority (P4)

Grand Tactical is a separate, deferred cross-scale experiment. It must not compete with Narrative or Strategic development, stabilization, qualification, or UAT. It is the lowest priority of this master plan, including relative to P3 delivery work.

**Mandatory entry gate (AND):** both [PLAN_NARRATIVE.md](PLAN_NARRATIVE.md) and [PLAN_STRATEGIC.md](PLAN_STRATEGIC.md) must record explicit author-led UAT approval of their respective independent gameplay modes. Mechanical completion, merged PRs, passing CI, facilitator trials, deferred UAT, or approval of only one track cannot satisfy this gate. Until both approvals are recorded, PLAN_GRAND.md remains DEFERRED; do not start cross-scale implementation, prototyping, integration or speculative prerequisite refactoring. Do not make Grand Tactical a prerequisite for either independent track or the existing full-stack entry gate.

After both approvals, reconsider Grand Tactical only at the lowest master-plan priority; the gate permits consideration, not automatic promotion to NEXT or authorization to begin. Preserve the independent engines and request explicit author direction before activation.

## Consistency and verification

Reuse existing JSON records: scenario metadata/objectives, factions or narrative participants, locations, events, rules and session state. Resources, projects and relationships may be simple properties; separate records only when necessary. Persist what affects future decisions. Preserve stable IDs, source revisions, visibility, relevant reporting delays and deterministic order. Record model-proposed decisions as resolved inputs. Use existing tests and actual gameplay, not generated narration as proof. CI alone does not qualify independent Chat play. Keep private content out of public archives.

Content dependency direction: `age-simwar-runner` consumes `robert-kurcina/vault-sh44ser` as an explicit versioned, read-only content dependency for SH44SER games. SH44SER does not depend on SimWar. Resolve exact commit/path bindings through the existing source compiler and authorized connector or Git checkout. Other settings retain their own source dependencies. SimWar-owned scenario definitions, adapters, qualification and packaging belong to SimWar; retain private scenario data only in authorized private storage. Do not embed private canon in public bundles or require a local checkout.

Source authority: SH44SER uses its native system; vault-sarnalen DXD governs Sarna Len, Mai Appollonia Yo!, Apocalyptic Seizure! and Fear!. Use vault-age as the broader AGE design reference and potential recipient of validated testbed findings, not a mandatory implementation architecture. Keep historical equipment vocabulary deferred until needed; the modern `meta-dxd` draft (`a9dd1966a4a3d68db9595209c82c3664354d9176`) is a working reference, not accepted canon.

## Deferred / rejected scope

- DEFERRED: durable database authority, service hosting, browser/MCP integration, multiplayer and additional persistence infrastructure until Phases IV–VI or demonstrated need. Existing JSON checkpoint and rebuildable SQLite memory projections remain supported; fresh-context resumption is a Phase III qualification requirement. No commitment to any particular infrastructure.
- REJECTED for current scope: mandatory SH44SER corpus expansion, universal property catalog, exhaustive inventories, individual-agent simulation, global economic simulation, full ruleset ports, formal standards compliance, universal DSL, full CAL/LMS-Graph, distributed partitions, mandatory PACE or Storygen integration, and operational military targeting. Supported execution remains bounded fictional investigation and civilian/institutional simulation, not predictive claims. Add mechanics only when a demonstrated gameplay need warrants them.

## History

[Previous plan](https://github.com/robert-kurcina/age-simwar-runner/blob/9c0b0c5bb9f10893c7bfa71fe7ac48823d0ff283/PLAN.md) preserves earlier milestones and verification history. [ADR-001](docs/adr/001-canonical-source-references.md). Update this plan at meaningful development checkpoints when status, milestones, evidence or priorities change.

## Phases IV–VI — interactive service and delivery (DEFERRED, P3)

**Entry gate:** The author confirms that AGE SimWar is runnable to satisfaction entirely within ordinary ChatGPT, with both strategic and narrative gameplay qualified, authorized scenario selection, meaningful decisions and consequences, native rule fidelity, correct visibility, completion/resumption and reproducible mechanical replay. CI alone cannot satisfy this gate.

Only after this gate and resolution of outstanding accepted Chat-first project work, begin the full-stack service phase to test the same engine and scenario packages in a service delivery context. This is another AGE testbed phase, not an undertaking to implement the complete AGE platform or AGE Enterprise. AGE Enterprise remains an independent future project; completing this service completes only the SimWar testbed's service delivery phase. Define the smallest useful client/server delivery architecture at that time, including a service interface, browser client, session persistence, authorization for private content, deployment and end-to-end verification as warranted. Reuse the existing authoritative engine; do not fork adjudication or introduce a mandatory server dependency into Chat play. Select hosting, database, authentication and deployment technologies only against demonstrated service requirements. Multiplayer and other optional expansions are not implied.

### Phase IV — interactive gameplay UX (author-approved direction, DEFERRED P3)

UX is a substantive full-stack deliverable, not a chat wrapper or a prerequisite to current Chat-first experiments. Phase IV names the UX vertical slice, Phase V visual presentation, and Phase VI product qualification and refinement; retain existing P0–P4 priorities, both independent mode acceptance gates, and the experimental scope. The demonstrated inline interactive controls motivate a richer application experience, not a required dependency on ChatGPT UI implementation.

- Narrative workspace: readable scene and dialogue presentation, unrestricted natural-language intent, contextual choices and reviewed alternatives; character sheet, native Attributes/Skills/Traits, Concerns, inventory, relationships, objectives and relevant recall. Offer contextual native Test previews with explicit player-controlled expenditures (Drama Dice, and other resources only where native rules and accepted policies permit), before/after pool values, applicable modifiers and consequences. No hidden NPC facts, GM-only clocks or unearned evidence in player views.
- Investigation workspace: earned evidence notebook, source/recipient/time distinctions, player hypotheses, contradictory reports, maps and chronology; visualize player-known relationships and questions without rendering the referee's hidden Mystery Graph as truth. Provide player-authored notes distinctly from committed facts.
- Strategic workspace: map and faction-scoped staff briefings, resources, projects, commitments, intelligence, competing options and decision preview/confirmation; preserve simultaneous/independent actors, uncertainty and native matrix-game adjudication. No narrative UI imposed on strategic play.
- Narrative-first mechanical visibility: default to immersive prose and meaningful player choices; configurable narrative/balanced/detailed presentation with per-Test, per-Spotlight and session overrides. Resource reminders remain concise and consequential; no automatic exposure of hidden facts, no forced mechanical micromanagement, no loss of authoritative records. Presentation preferences never change adjudication or player knowledge authority.
- Common interaction patterns: progressive disclosure, keyboard navigation, responsive layouts, readable typography, light/dark themes, accessible controls, clear action/confirmation boundaries, loading/error recovery, session start/save/resume and explicit game-session closure. Use illustrative HTML-like interactive prototypes and representative flows to establish usability before selecting production frameworks.
- Authority: UI renders scoped engine projections and submits validated, revision-bound intents; no duplicate adjudication, client-owned dice/results, client-side hidden payloads, inferred player consent or implicit time advancement. Previews are non-mutating; accepted actions commit once; stale requests rejected/reconciled. Keep GM/referee workspace separate and authorization enforced at service boundary, not merely hidden by CSS.
- Delivery order after entry gate: (1) inventory actual player workflows and usability pain points from UAT; (2) low-fidelity prototypes and author review; (3) minimum service contract and narrative vertical slice (including Drama Dice); (4) contrasting strategic vertical slice; (5) persistence, authorization, accessibility, responsive behavior and end-to-end tests; (6) author-led usability acceptance. Select front-end stack, hosting, database and model interface only after requirements and architecture review. No production platform, multiplayer or exhaustive authoring suite implied.

Acceptance: demonstrate that a player can understand the current situation, find relevant evidence, inspect a legal Test and explicitly spend permitted resources, submit a free-form intent or a contextual option, understand the result, and resume without losing committed state. Verify equivalent mechanical replay to Chat execution, no duplicate mutation on retries, no unauthorized private data in network responses, and no mechanical costs for viewing or cancelled previews. Qualify narrative and strategic workflows separately through actual author-led use. Record observed friction and changes; visual polish or passing CI alone is insufficient.

**Exit gate:** The service can start, play, resume and complete qualified scenarios with the same validated mechanics, information boundaries and replay behavior as ChatGPT, and the author accepts the service. No full-stack implementation before the entry gate.


## Resource ownership clarification (author direction, 2026-11-27)

All acquisition orchestration, scenario generation, compilation, qualification, gameplay execution and distribution belong to age-simwar-runner. Vaults (including SH44SER, AGE, Fear!, Mai Appollonia Yo!, Apocalyptic Seizure!, Sarna Len, Great War and Solo City) are read-only resource providers, not execution hosts. Do not install runner workflows in a vault or introduce reverse dependencies. Selectively retrieve pinned resources through authorized connector exports or Git access, with local files as a transport only when provenance can be verified. Additional runtime context may be retrieved as needed without silently altering authoritative state. Keep private source bytes and derived private distributions outside public Git and CI. Chat-first and final author acceptance gates unchanged.

## Shared Opportunity Latitude (author-approved)

Permissive, balanced (default), strict: configure facilitator initiative, not mechanics or difficulty. Scenario defaults and explicit initialization overrides are pinned for the session; resumption preserves the choice. Distinguish method failure, opportunity closure, objective failure and terminal failure. Seek credible alternatives proportionate to the setting, constrained by timing, physics, logistics, resources, psychology, factional needs, authority and consent. Unsupported solutions remain proposals until adjudicated. Never erase consequences, fabricate progress or infer terminal failure from a single closed modeled route. Both strategic and narrative engines use the shared policy; strategic integration first, narrative integration tracked separately.

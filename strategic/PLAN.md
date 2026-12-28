# Strategic game development plan

Status: Strategic v4 reopened after earned S5b closure; contextual GM attention and independent faction agency are approved development directions, not qualified features. Shared constraints, source approval and full-stack gates remain in [PLAN.md](../PLAN.md). Author UAT remains required and uncompleted.

## Controlling Strategic v4 — contextual direction and competing faction agency — 2026-12-02

The [Strategic v4 execution queue](docs/strategic-experience-first.md#controlling-strategic-v4--contextual-direction-and-competing-faction-agency-2026-12-02) is the sole active Strategic roadmap. #595 merged; S5b manual paired rehearsal completed at earned Month 48 closure. H1 anchoring, H2 expressiveness, H3 contextual dramatic direction, H4 emergent agency and author-approved **H5 Autonomous World Dynamics** are complementary research hypotheses. V4-P0 initial GM attention and P1 free-form independent faction deliberation have implemented experimental slices; live qualification remains separate. P2 synthesis, P3 targeted recall/context cost and the [author-approved creative persistence increment](#creative-persistence-and-retrieval--v4-p1p3-author-approved), P4 independent A–D qualification plus the bounded H5-D/E contrast, P5 deferred lore/native/transfer and human UAT. The [H5 amendment](#autonomous-world-dynamics--h5-author-approved) and [Strait Compact H5 experiment](docs/strait-compact-h5-experiment.md) establish the next minimal selective native-process contrast without making it a prerequisite to existing independent-play qualification. [Strategic Wildcard Events](#strategic-wildcard-events--h3h5-proposed-experiment) proposes a separate privately prepared selected-only injection probe within P2/P4. Use existing Narrative direction and matrix faction exchange patterns without importing PC mechanics or restricting free-form intent to matrix actions. Preserve source/authority/visibility/replay gates, qualifying actual independent inference and ordinary text-first qualitative command. Apply [mechanical opacity](#mechanical-opacity--author-approved) to all new Strategic player-facing presentation, retaining private audit evidence. The [Northern Line comparison](#northern-line--comparative-experience-experiment-author-approved) complements rather than replaces Strait Compact or the existing V4/H5 treatments. The [temporal progression amendment](#temporal-progression-and-consequential-undertakings--v4-p1p2h5-author-approved) enabled the first successful H5-D/E one-month smokes. The [Autonomous Faction Dynamics amendment](#autonomous-faction-dynamics--h4h5-author-approved) adds an independent opt-in direction treatment within H4/H5, not a new prerequisite or change to the H5 controls. The [experience-first course correction](#experience-first-course-correction--2026-12-27) restores H2/H3/H4 and P4 as independent near-term research, not work contingent on H5 completion. No Grand Tactical work or full-stack expansion. All earlier queues are history; no automatic runtime change from this plan.

## Mechanical opacity — author approved

**Author direction (2026-12-27):** AGE is intended to hide the mechanisms of play in every facet while arbitrating realistically and dynamically. Mechanical integrity and mechanical transparency are distinct. The player experiences a strategic situation, not the engine operating behind it. Apply this principle to Strategic; Narrative and Grand Tactical implementations are not changed by this amendment.

- **Player presentation.** Give the player actual or legitimately assessed circumstances, intelligible opportunities and constraints, the likely kinds of risk and trade-off, observed consequences, and meaningful qualitative progress toward their objectives. Conceal dice, random draws, resolution formulas, modifiers, internal rating/track scales, hidden thresholds, scoring, event schedules, seeds, branching logic, mechanical IDs and raw packets. Do not ask the player to roll dice, calculate modifiers or manipulate game state. Realistic known quantities (e.g. an owned inventory with units, a budget, repair time, a public vote count or an explicitly known deadline) are legitimate character/faction knowledge; do not conceal these merely because the engine represents them numerically. Distinguish actual, estimated, stale, unknown and contested information. Express plausible uncertainty without inventing exact probability. Give clear strategic objectives and genuine consequences without requiring players to discover the scoring implementation.
- **GM and runtime.** The GM interprets free-form intent, arguments, independent initiatives, causality, uncertainty and dynamic consequences. The runtime manages native calculations, checks and admissible stochastic resolution as appropriate; not every decision requires a roll or a modeled factor. Where stochastic adjudication is used, commit the applicable rationale, inputs and allowable effects before drawing/revealing the result to the adjudicator, and record the actual outcome once. No re-rolling to fit a proposed story, after-the-fact modifier adjustment, backdating or rubber-stamping. GM Fiat remains a legitimate reviewed alternative when no model is warranted; record the actual ruling and basis rather than fabricate a mechanical justification. Explain the material outcome in-world without exposing the recipe.
- **Scope and audit.** Preserve deterministic integrity, authority, explicit consent, chronology, replay, underlying evidence and genuinely hidden world truth. Private GM/runtime/authorized research artifacts may contain the exact algorithms, rolls, evidence, rules, state and adjudication receipts needed to supervise, diagnose and verify results; do not mix them with ordinary player output. Actor-model prompts receive only authorized actor knowledge and internal protocol necessary for that isolated role (not future/hidden data or referee truth); the LLM staff/presentation layer translates evidence into the player-facing experience. A debug or experimental control may explicitly expose mechanics to a consenting evaluator, but is never the default AGE gameplay contract. Masking is a presentation boundary, not permission to conceal real consequences, fabricate knowledge/authority, weaken accounting, or evade provider requirements.
- **Qualification.** In a meaningful live decision episode, compare actual player-facing briefings against exact private committed results and scope. Verify no mechanical or hidden-state disclosure, no omission of decision-relevant known constraints, realistic differentiated outcomes with appropriate uncertainty and dynamic opportunities, and no loss of private audit/replay. Prefer a small presentation/role-boundary change over rebuilding decision mechanics. Preserve frozen experimental prompts and controls, including Northern Line NL-A; apply new presentation to explicitly labeled derivatives, not by overwriting the comparison baseline. Distinguish mechanical fixture checks, observed model behavior and human UAT. Implementation or satisfaction is not inferred from this design statement.

## Creative persistence and retrieval — V4-P1/P3 (author approved)

**Author direction (2026-12-26):** Apply the functional controls already exercised in AGE Narrative to Strategic's LLM-generated establishments, role exchanges and consequential developments. This extends H1/H2 and supports H3–H5 within the existing V4 queue; it is not a sixth hypothesis or parallel roadmap. The LLM supplies interpretation, creative initiative and adjudication proposals; AGE preserves and validates the accepted facts, decisions, knowledge and consequential state. Record meaningful developments, not every decorative sentence. Keep the H5 process contrast distinct from the persistence contrast.

**Authority and reuse.** Narrative's [Memory Book](../narrative/runtime/narrative_memory.py) is a rebuildable relational SQLite projection over the verified checkpoint (currently in-memory); [RoleHistory](../narrative/runtime/role_history.py) is a durable, revision-bound SQLite exchange journal, not a second world-state authority or existing bounded semantic retrieval system. [GM facts](../narrative/runtime/gm_facts.py) illustrate stable identity, basis, chronology, supersession and earned disclosure. Preserve existing Narrative controls, source pins, treatments, role semantics, frozen outcomes and qualification order unchanged. Reuse the semantics rather than import Narrative runtime into Strategic; any later shared primitive must be track-neutral, independently justified and regression-qualified, not another R6 reorganization. No DXD/Pivoton or Prime mechanics in Strategic.

- **Role exchange journal (V4-P1).** Adapt RoleHistory for trusted referee, player faction and independently scoped counterpart factions: session/source/revision binding, stable role/actor/exchange ID, exact delivered observable packet and digest, accepted observable response, disposition and linked native receipts. Distinguish prepared, delivered, accepted, admitted, realized and rejected artifacts; never store private reasoning or treat model acceptance as world truth/consent. Stage/reconcile the actual Strategic native request/ledger transition (which can be a reviewed batch), not Narrative's single-history-append assumption. Retry recovers pending/accepted records without resubmitting a committed exchange; preserve verified paired private backups/forks. Model/worker access is projection-only, never a private journal or raw checkpoint.
- **Creative Memory Book (V4-P3).** Build the smallest revision-bound relational SQLite index of existing accepted Strategic establishment, communications, propositions, diplomacy, agreements, development/project and resource records. Keep stable native IDs, time, kind, linked participants/entities, provenance, audience and relation; build separate actor-local and referee payloads. Retrieve exact IDs and bounded older counterpart/topic/type/time/obligation/correction references, then bounded text lookup if materially useful; no embedding/semantic system by default. Separate actual world facts, claims/report age, beliefs, conditional intentions, commitments and realized effects. Retrieve the current or scoped last-known version without leaking unknown successors, private status or causes. A derived index is disposable and rebuildable; it may not change knowledge or create a competing truth store. Use existing establishment and disclosure authorities; qualify the smallest missing earned disclosure/supersession operation only if actual play demonstrates a consequential gap.
- **Delivery and consequence (V4-P2/H5).** Connect scoped recall and the private GM attention projection to actual GM/faction exchange boundaries; track what was actually delivered and used, not just what was prepared. Before a consequential advance, review relevant older commitments, changed means, hidden conditions and due developments. Persist materially consequential creative developments with source/basis, actor/domain/location, chronology, guards and response window using existing prospective native authority when possible. A descriptive fact is not an account mutation, permission, action fulfillment or unearned disclosure. A prospective development may resolve, remain latent, be prevented, expire or fail; creative cues do not automatically become mechanical events; no compulsory shock or action quota.

**Source and evidence (baseline).** The focused review at main `9495f1754a5ffe4d2653f3912a95a3baf16676be` (#953) compared Narrative's Memory Book, RoleHistory and GM facts with Strategic `establishment.py`, `institutional_memory.py`, `communications.py`, `observations.py`, `strategic_attention.py`, `dynamic_developments.py`, `runner.py`, `stock_accounting.py`, `reserve_accounting.py` and `causal_compiler.py` under their canonical runtime locations. Strategic already has scoped establishment/change history, actor-local recall and revision-bound faction/GM review; no equivalent durable role journal or SQLite memory projection was identified. Establishment changes retain the original audience; do not infer disclosure from a changed description. The prior local focused suite passed 38 tests; synthetic stock-owner probes rejected an owned-stock guard and an account write through dynamic development. These are baseline evidence, not new implementation or experiential qualification. #954 (main `88f0ef244939376c33b6863fb6e0bc48dd9883ab`) is documentation-only and already establishes the H5 logistics protocol below.

| Increment | Status / existing queue | Deliverable and exit evidence |
|---|---|---|
| CP.0 | Focused baseline audit DONE; H5.0 scenario-specific authority preflight DONE; live recall pending | Preserve pinned evidence; test consequential older retrieval (record an actual miss if encountered) and reproduce the blocked account-guard/write case with existing authorized fixtures. Distinguish absent representation, retrieval, delivery, interpretation or authority. Do not claim live gameplay from fixtures. |
| CP.1 | CP.1a/b merged; CP.2a pilot integration implemented; live qualification pending — V4-P1/P3 | Minimal Strategic role journal and scoped, rebuildable Memory Book over existing accepted records. Verify two or more faction scopes plus referee/player, stale/changed response and duplicate rejection, actual delivery binding, no cross-scope leakage, hidden successors, interruption before/after native commit, reconcile/backup/fork, replay and equivalent index rebuild. No changes to Narrative. |
| CP.2 | CP.2a opt-in pilot integration implemented; live qualification pending suitable episode — V4-P3/P2 | Actual scoped retrieval and exchange delivery at meaningful decision/advance boundaries. Demonstrate a fresh-context handoff with an older consequential commitment, corrected report, actor-created fact or known Concern influencing the next decision; log exact evidence, response and interpretation, missed retrieval and context/workload cost. Preserve existing independent P1/P4 pilots; this is not a blanket new prerequisite. |
| H5 | H5.0 preflight DONE; H5.1 narrow native/authorization/pilot integration implemented and mechanically tested; H5.2 earlier pairs stopped before advance; [TP.0–TP.2](#temporal-progression-and-consequential-undertakings--v4-p1p2h5-author-approved) implemented; both corrected ChatGPT one-month smokes completed at 52165e7; fresh six-month pair NEXT, TP.3 evidence-gated — existing V4-P2/P4 contrast | Qualify the minimal consequential logistics process below using the existing Strait Compact H5-D/E pair, not a new fixture. Both derivatives use equivalent persistence, role delivery and scoped retrieval once adopted; separate H1 anchoring from the H5 process/attention increment. Introduce a narrowly reviewed additional flow/threshold operation only if the approved process and existing authority demonstrate necessity. |

**CP.1a (2026-12-27):** [Actor-local Memory Book](runtime/strategic_memory.py) derives one private in-memory SQLite index per authorized actor from a replay-verified checkpoint and the existing full observation/recall. Exact record/kind/counterpart/time filtering, deterministic bounded result counts, stale-revision/scope rejection and equivalent rebuild are implemented for established details (including disclosed revisions), communications, propositions, proposals, agreements, own decisions, reported developments, reports and own diplomatic records. No raw DB, private revision or other-scope count is model-facing. The native checkpoint remains authoritative; no new writes, actor disclosure, scenario edits or Narrative imports. At main `d0a7c6f3e8cd3e26cb2baf2a08c0be02b25bb304` (#956), 9 focused tests and 13 existing faction, institutional recall, establishment and development tests passed locally using exact pinned source files. A seven-revision synthetic Strait Compact history demonstrated recovery of two older changes absent from the five-revision routine projection, not an actual model recall failure or evidence of experiential advantage. Referee projection, project/resource history breadth, durable role journal with actual exchange reconciliation, real delivery and token-budget qualification remain pending. CP.0 scenario-specific preflight and independent inference remain separate.

**CP.1b (2026-12-27):** [Strategic Role History](runtime/role_history.py) durably binds a private journal to source, scenario, session, checkpoint and player. The host opens a native faction window, records exact scoped dispatch/delivery and validated observable raw/normalized replies, collects the private GM review and released unilateral/settlement authorizations, then stages only the corresponding native reviewed round. Explicit approval and replay of journaled admitted rounds govern advance. An uncertain dispatch or invalid delivered response cannot be silently repeated/replaced; rejection preserves the actual disposition. Pending detached candidates are recovered against exact before/after checkpoint digests, native request/ledger receipts and existing replay; no-op rounds require explicit settlement. Verified settled private pairs can be backed up and forked with distinct bindings. The [Referee Memory Book](runtime/strategic_memory.py) separately indexes actual native establishment, speech (not proof), requests, proposals, agreement terms/results, admitted development and accounting evidence; actor books retain only scoped project results, reported matrix developments and own stock/reserve observations. At main `6a006e1bf8cde6eecf0e50b5ca825d202e048f9e` (#957), 10 new and 49 existing focused tests passed, including pre/post-save interruption, three-record native batch, refusal and settlement, fresh response window/real native minute advance, exact scoped delivery via synthetic transport, invalid/duplicate/stale rejection, private fork and accounting scope. The narrow state-only journal is a host API, not a new authority or general matrix scheduler. Actual pilot wiring (staff briefing, released draft, isolated local/relay transport, model/settings evidence and scoped recall delivery), human/independent inference and context costs remain CP.2 qualification, not claimed here. A single trusted host must serialize native writes; no OS worker sandbox or arbitrary external writer recovery is asserted. CP.0 scenario-specific preflight remains open.

**CP.2a (2026-12-27):** The [existing V4-D pilot](../docs/strategic-v4-agent-pilot.md#cp2a-persistent-pilot-opt-in) now has an opt-in `--persistence` path. It journals the actual isolated local/relay staff, faction choice, private GM interaction/release draft and exact authorization deliveries, with explicit approval and recorded interventions; admitted rounds and advances use CP.1b native transition reconciliation. At decision boundaries the [pilot support](runtime/pilot_support.py) restores up to four exact older actor-visible records omitted by the routine projection (6,000 UTF-8 bytes of added record payload; chronological selection, not semantic relevance); staff already receives full scoped observation. The GM receives bounded separate native evidence absent from ordinary established-fact/speech inputs, without widening native evidence IDs. No automatic inference of consent, model reply substitution, role-history dump, extra model call or change to the frozen opening. The private trace records actual prompt/digest/bytes, responses, model/settings/timeout, elapsed calls, approvals and linked journal receipts; settled monthly checkpoint/SQLite pairs are retained. Configurable local timeout retains 120s default. At main `2ef61d67869cbda7d4d1913995ec8b5f1cdb15ff` (#958), 67 focused tests passed (five new; 62 existing), including synthetic transport through actual pilot speech/authorization/fresh decision/one verified native month, isolated relay prompt and interrupted dispatch, and fresh scoped delivery of older revisions omitted from the routine actor packet. The nine-call quiet control prompts/settings matched pinned source byte-for-byte. No live model endpoint was reachable in this environment (loopback refused), and mock choices do not establish real recall, gameplay quality or causal superiority. CP.2 live independent run, evidence of actual use/misses and context/workload assessment remain pending a suitable episode; no automatic interrupted-round CLI resume (the private journal supports explicit host reconciliation). Preserve CP.0 live recall and H5/Wildcard contrasts.

**Acceptance:** Compare the existing V4-A–D anchoring/agency contrasts and H5-D/E recurrence contrast on their own frozen terms; if a persistence comparison is needed, use a bounded matched fresh-context episode with fair control history/recap, not another indefinite full campaign. Record actual model/settings, delivery, retrieval/use, accepted effects and replay, agency/decision quality, unsupported inventions, scope leaks, token/workload cost, prevention and ordinary quiet intervals; report negative or blocked results without treating same-context mediation as independent inference. No new production setting, generalized transcript or world database, separate service, automatic scoring or mandatory expansion of existing experiments.

## Autonomous World Dynamics — H5 (author approved)

**H5 hypothesis (author-approved 2026-12-26):** Keeping selected world circumstances and hidden variables evolving independently of player attention and LLM narration creates more consequential, credible strategic opportunities and constraints while improving continuity without sacrificing free-form player and faction agency.

- **Represent what matters.** Reuse stable Properties, owned Stocks and Flows, capacity/conditions, dated Events, commitments and causal prerequisites. Treat fuel, munitions, logistics, weather, industrial activity, popular opinion and other factors as scenario-selected decision-relevant state, not a universal inventory. Use descriptive, ordinal or quantitative fidelity as warranted; unknown is not zero.
- **Advance what exists.** Establish an opening state, authorized inputs, chronology, deterministic or explicitly recorded stochastic processes, finite bounds, causal dependencies and source/sink effects. Processes may evolve with no new player order; a failed, aborted or purely informational exchange must not mutate the world. Record inputs and outcomes once in the authoritative checkpoint/history and replay without model re-inference. Actual state is distinct from claims, actor perceptions, conditional forecasts and player-facing presentation. No shadow authoritative ledger.
- **Manage genuine hidden variables.** World truth may be unknown to every faction until observation or credible disclosure; maintain scope, dates, provenance, access/ownership, uncertainty and report delay independently. Actor agents receive only their own authorized observation and recall; neither an underlying fact nor an event cause becomes faction knowledge merely because its consequence is visible. Support creative GM-established new conditions prospectively, with native authority where effects matter; never silently retcon, invent consent or alter a prior commitment. Derive staff guidance from observed consequences and private GM attention from material actual trends, without leaking privileged values, plans or predictions.
- **Preserve role boundaries.** The engine owns recurring calculations, bounded effects and chronological validation; the LLM GM interprets state, creates new developments and adjudicates novel actions; independent factions choose their own strategies; the player retains material decisions. Do not require GM memory or repetitive prompt reminders to make physical/economic time matter. At the same time, not every plausible detail needs a dynamic process: artistic intervention, quiet, prevention and earned success remain legitimate; do not force calamity, artificial reversals or modeled decision quotas.
- **Consequential logistics.** For material resources distinguish consumable Stocks (units, inflow, outflow, loss, unmet demand), renewable/committed capacity, infrastructure/conditions, consented transfers versus actual fulfillment, and true balances versus dated observed estimates. Use owner-authorized accounting, explicit resolution order, units, bounds, conservation, competing writer rejection and response windows; unknown quantities may remain descriptive. Native accounting owns resource effects; never use a prose estimate or generic dynamic event to write protected accounts. A shortage or loss of capacity may become a reviewed read-only guard/derived signal at an actual boundary; add this narrow bridge only if the existing H5 process/projection cannot express the consequential interaction. If prospective disruptions require changing flows, use a validated single accounting writer, stable purpose/ID, owner/source authority, effective interval, bound and cancellation/expiry; prevent double application and preserve replay. No universal logistics optimizer, speculative dynamic-flow API or forced shortage.
- **Qualification before expansion.** Current source has typed values/visibility and delays, stock/reserve ledgers, one-shot events, bounded matrix causal developments and contextual GM attention; independent free-form deliberation currently excludes matrix effects, recurring state-dependent stock flows are not provided by dated flows, some hidden triggers require actor visibility, and fixed boundaries constrain response timing. Reuse and test before changing guards. Existing stock accounting also requires complete intervals. The focused baseline review above also confirmed that causal developments cannot directly read owned-stock thresholds or write owned-account values; those safeguards are not bugs to bypass. See the pinned audit and concrete test contract in [Strait Compact H5](docs/strait-compact-h5-experiment.md). No generalized scheduler, exhaustive economic/weather/combat model, new service, database authority or reorganization.
- **Experiment status: H5.1 narrow native recurrence and paired pilot paths implemented; actual comparative qualification pending.** Establish one paired contrast derived from the existing six-faction Strait Compact control: H5-D descriptive GM-managed dynamics versus H5-E selective native recurring cargo/throughput and hidden obstruction process with material attention. Preserve original S5a/S5b blobs and outcomes; identical initial facts, exogenous input, doctrine, independent agency and knowledge, then independent decisions. Verify the exact process and scope first, then actual six committed months (extend to 12/24 only if useful); compare decision quality, consequences, continuity, prevention/initiative, surprise, information access and workload. This is a narrowly authorized exception to the fixture freeze, not a new campaign library or production admission. Keep the existing P0/P1 and P4 gates; H5 is the bounded P2/P4 contrast, not an additional prerequisite to every A–D trial. Report failure to play honestly. H5 is not the historical III.H5 selective-adjudication arm or the deferred V4-P5 transfer package.

**H5.0 authority preflight (2026-12-27): DONE for the targeted native path, not recurrence or gameplay.** At merged main `d65ed27ff2719e49b8358aaa111ff0e80a5d8816` (#959), [four focused in-memory derivative tests](tests/cases_strategic_cycle.py) under the existing cycle suite exercised the frozen six-faction opening, static scheduled stock debits/arrivals as preflight stand-ins, private scalar truth, owner visibility, Maris's delayed/initially unknown report, exact scoped role packets/Memory Book, two reviewed and confirmed native intervals, unchanged same-minute staging, rejection of altered confirmation and deterministic replay. The probe intentionally uses different static second-interval counts to distinguish actual and stale values, not the H5 reference trajectory. Demonstrated that the extra original bookkeeping minute is incompatible with stock accounting; owned stock writes and accounted causal stock guards remain prohibited; an undiscovered descriptive establishment cannot have an empty audience; actor-local prompts exclude the latent condition, and the referee Memory Book can retrieve exact world truth, but the existing CP.2a GM prompt/recall did not deliver that latent value in the probe. The accounted matrix path is rejected by the independent free-form cycle; its release schema cannot submit a typed native order. A one-slot existing spend/recover reserve rejects the second of consecutive spends and thus does not model the independently renewable interval crew specified in H5. 71 focused tests passed (four new, 67 previous); actual endpoint still refused connection; fixture and opening blobs unchanged. See the [H5 authority preflight details](docs/strait-compact-h5-experiment.md#h50-native-authority-preflight--2026-12-27).

**H5.1 (2026-12-27): IMPLEMENTED / focused mechanical qualification, live H5.2 pending.** At merged main `e6029381093d9eb06f77a815bc71060a23582b23` (#960), the [scenario-local ferry process](runtime/ferry_process.py) derives separate H5-D and H5-E scenarios from the exact pinned S5a source and common opening extension, preserves the 48 complete 30-day intervals, and admits only six precommitted current weather inputs. No competing writer, generalized process API, stock flow patch or exposed latent variable. Towns alone may authorize an explicit single-interval maintenance allocation in the existing free-form unilateral release; exact consent includes the allocation and foreseeable loss of service time. The same native ledger and replay own completed crossings, arrivals and bounded obstruction once per confirmed native interval, including quiet intervals and zero-capacity maintenance; omission/refusal/duplicate/stale/altered response cannot create a second allocation or imply fulfillment. H5-D requires a separately supplied current arithmetic ruling validated against the common causal rules (incorrect/missing results are not corrected or executed); H5-E computes it and derives private material-attention candidates. Both receive identical actual private process truth and current inputs; Towns receives observed current queue/conditions and completed service, Maris receives the native delayed report, other actors do not receive hidden/future values. GM review and release prompts now carry the actual private evidence; actor Memory Book and referee Memory Book index their distinct observed/actual results. Staff prompts for H5 apply mechanical opacity; live semantic compliance is not mechanically certified. The [journaled pilot](../docs/strategic-v4-agent-pilot.md#h51-paired-ferry-pilot-opt-in) accepts `--persistence --ferry-arm H5-D|H5-E`, retains private derivative scenario, extension, exact role calls and paired checkpoints. D's manual arithmetic is entered by the trusted operator with recorded adjudicator/source and checked; it is not yet an automatically journaled independent GM inference. Do not claim a matched live model comparison from this interface alone.

**Evidence:** 80 focused tests passed (nine added, 71 previously), including six complete native intervals for no maintenance, consecutive M3/M4, all-normal and zero-capacity M6 maintenance; exact D/E reference parity with independently supplied synthetic manual values, rejected altered/missing/manual-substitution input, forbidden writers, actor scope/unknown report age, actual GM prompt delivery, exact maintenance/refusal/stale/duplicate authorization, actual journaled pilot path for two native intervals per arm with synthetic transport, and pre/post-native-save interruption reconciliation without reapplying a flow. The pinned original scenario/opening blobs are unchanged; the frozen default V4-D nine-call control prompt/request tuples matched byte-for-byte. No LM Studio endpoint reachable; no independent inference, valid human experience, or H5 superiority claimed. The six-input tape is deliberately exhausted after month 6 (not campaign terminal); do not silently extend or draw future inputs. Unsupported material interventions (withdrawal/reallocation after an admitted maintenance commitment, other capacity/arrival/obstruction changes and typed earned inspections) need reviewed minimal authority only if actual play requires it. No generalized model of logistics, new game-authority database, or automatic CLI interrupted-round resumption.

**H5.2 qualification (three local pairs and one ChatGPT smoke pair stopped; temporal correction then fresh smoke and paired rerun next):** paired actual six-committed-month H5-D/E gameplay under the frozen conditions and qualified transport. The manual D source/operator workload must be explicit; a competent D must actually manage the common rules, and evidence must distinguish operator-entered arithmetic from an independently generated GM result. Compare actual play, not just mechanical convergence; retain actual CP.2 fresh-context qualification and human UAT, assess scope/presentation, material discovery/mitigation/initiative and novel blocked interventions. Extend only after reviewing evidence and precommitting an approved further common input sequence and compatible native authority. CP.2 can still proceed independently; H5 is not a blanket prerequisite.

**H5.2 run preparation (2026-12-27):** #961 is merged at `6f863ba0ec6e8d0fd06f0af1feadc30edb1da48e`. The host preflight could not reach the local model endpoint (`127.0.0.1:1234`, connection refused); no independent model dispatch or paired gameplay began. To remove the repeated manual arithmetic relay, the pilot now optionally accepts `--ferry-d-source model` for H5-D only: a separate calculation-only private GM request sends current inputs, records the exact dispatch/prompt/output and candidate revision in the fsynced private trace and links the reviewed result to the native advance ID. The verifier must reject an incorrect result rather than repair it. All faction/GM decision exchanges and approvals still use the existing journal and native authority; the auxiliary calculation is trace-linked, not a fabricated journaled decision round. Operator-supplied D remains the default; no substitution or retry after failed model calculation. See the [H5.2 local tmux run protocol](../docs/strategic-v4-agent-pilot.md#h52-local-paired-qualification) for the matched run and evidence handoff. The extra D inference is an explicit workload difference. 83 focused Strategic tests passed (three new; 80 previous), including two synthetic model-supplied D intervals with exact trace-to-native receipt linkage, wrong arithmetic, timeout, malformed transport, no fallback and D-only option gating. Original scenario/opening blobs unchanged. Both arms must still complete actual independent play for qualification; 0/6 committed months in each arm at preflight is not a gameplay result.

**H5.2 actual attempt and response contract repair (2026-12-27):** At merged #962, `90f713d3b7d82678dda055fdc596c3ec5a4cd8f8`, the author's local `openai/gpt-oss-20b` (LM Studio 0.4.29+2, 32,768 context, temperature 0) ran sequential isolated D-model/E-native sessions. The private archive `age-h52-90f713d3-pair.zip` (SHA-256 `c883c8fd98d20ff3ac9a3cf410c75e91656a0f7a81a834b3df364f9033bfffcb`) verifies six real requests and outputs per arm (including one player staff briefing, five faction decisions), with identical delivered prompt digests and observable replies, 42.583s/34.800s inference, no Towns dispatch, no GM review or native advance. Both working checkpoints replay at minute 0, both SQLite integrity checks pass. Ridge's single private 384-character conditions string failed the 240-per-entry limit despite only 757 characters of combined private prose; the other actors' independent intentions were valid, not binding. This was an envelope rejection, not an evaluator or world-dynamics result. See [actual attempt and repair](docs/strait-compact-h5-experiment.md#h52-first-live-pair-and-response-contract-repair--2026-12-27). Adopt one shared 1,760-character intent+limits budget (equal to previous 800+4×240), up to eight condition entries, ordinary private prose formatting, no truncation/re-inference; preserve distinct native speech limits, exact schema/packet IDs, consent/authority, visibility, and fail-closed rejection. The field-specific diagnostic contains only safe field paths, counts and reasons, not raw model text. Applied equally and prospectively to independent Strategic deliberation, including the ordinary V4 prompt; earlier revisions and evidence remain frozen. All ten archived faction replies revalidated read-only with their original packets, exact intent/limits preserved; neither historical run resumed. 87 focused tests passed (four new, 83 previous) including both arms through one synthetic committed month, exact journal/GM delivery, and hard-envelope rejections. No live rerun yet. Run both arms afresh on the same corrected merged revision and local model/settings, retaining original failed artifacts. Do not claim H5.2 success until actual elapsed play and qualitative comparison. CP.2 independent recall and human UAT remain open.

**H5.2 corrective rerun and GM provenance correction (2026-12-27):** Merged #963 at `3ee0b568d06de47e9c2c52f899d9399a172f42f4`; author's private archive `age-h52-3ee0b568-pair.zip` (SHA-256 `92a96271c7839aff10bbe83835fd7a18f774e7192794dec108c0d1497546cdf5`) verifies eight actual model outputs per arm, all six faction choices and staff accepted, first seven prompts/replies identical; D/E GM replies differ but each rejected. Actual inference sums 67.862s/59.669s, both working minutes 0, SQLite integrity OK. The delivered GM prompt **already required** a proposed actor's intent key. Both GMs cited relevant background details but omitted the current-choice identity for all 11 proposed rows (5 D/6 E) and all 10 interaction rows (6 D/4 E). Adding only proposed-row IDs in a read-only counterfactual exposes the next participating-choice check. Distinguish mechanical identity from evidence of semantic support. For a nonempty valid evidence list containing only non-intent records, bind the verified current submitter (proposal) or selected named participants (interaction) in separate `host_choice_bindings` on the private normalized advisory review; preserve raw model response, actual citations, exact revision/choice/party checks and fail closed for unknown, duplicate, empty required or explicitly misattributed intent references. No new source claim, semantic validity, consent or enactment follows; authority gates unchanged. Clarify prompt with concrete current actor→intent keys and both rules, and emit safe GM field diagnostics. Both archived raw GM replies now validate read-only without changing terms/citations; neither run resumed, no actual draft/release/consent or ferry advance. Separate read-only counterfactual speech staging in memory represented all 15 submitted messages in each arm with all six factions pending and no elapsed time; actual release/response remains untested. 98 focused tests passed (five new plus 93 prior, including six existing interaction tests now in focused scope), synthetic both arms to a committed month and explicit rejection/visibility/journal checks. See [GM attribution evidence and correction](docs/strait-compact-h5-experiment.md#h52-corrective-rerun-and-gm-provenance-correction--2026-12-27). The referee must still distinguish fiscal limits from offers and conditional plans from realized effects; physical expansion is not an implemented H5 writer. Repeat fresh local D/E from corrected merged source/settings; no H5.2 or CP.2 independent recall qualification or author UAT claimed.

**H5.2 third actual pair and advisory-output recovery (2026-12-27):** Merged #964, `f6cae43538ad90819cbadad9d2eb30855f8ec1a2`; private archive `age-h52-f6cae435-pair.zip` (SHA-256 `b832fad5158d606a1a6594f4dac1ce1eaa1a9967d782f8af5f522768f0ec49ff`). Both arms accepted six choices and GM review. D admitted 15 actual messages at minute zero after rejecting unsupported Towns maintenance; subsequent staff advice conflated existing agreement expiry with proposed duration, nominal capacity with observed throughput, and conditional financing with a deadline. The player never received that briefing. E stopped during draft 9 with a JSON decoding error; the old trace does not distinguish HTTP envelope from final model content. D/E 10/9 requests, 10/8 returned responses, 0/6 committed months, verified minute-zero checkpoints and SQLite integrity. No material or ferry consequences. Adopt a common explicit recovery option: withhold inaccurate staff advice, retaining exact original digest and private reason, and deliver only the verified current actor-local observation plus scoped recall to a fresh independent player. On confirmed malformed final release content, expressly approve only actual submitted speech via an empty native unilateral release; no invented actions, effects, maintenance, settlement or consent, pending intentions preserved. Unknown delivery, malformed API envelope, no speech, invalid choice/authorization and D arithmetic remain fail-closed. Typed safe final-content diagnostics and private journal events; no malformed raw content or reasoning. Optional structured draft envelope is a syntax aid, not semantic certification, and requires exact local compatibility preflight; no automatic fallback. 101 focused tests passed including synthetic one-month D/E recovery and rejection of a valid proposed maintenance action through that recovery. [Evidence and operator protocol](docs/strait-compact-h5-experiment.md#h52-third-actual-pair-and-advisory-output-recovery--2026-12-27). The then-next one-month smoke is documented below. No H5 gameplay qualification, CP.2 independent recall qualification or human UAT yet.

**H5.2 ChatGPT smoke (2026-12-27):** At merged #965, `756c583c323b5e65b4f812bb68ad5541115f0c2c`, private archive `age-h52-chatgpt-756c583c-smoke-private.zip` (SHA-256 `1cb2a82a18a9e373197094e315b7e9dc1eb11806ed71bf7bec5a21a15f4fa826`), the trusted orchestrator delivered 44 actual separately initialized ChatGPT sub-agent requests via the existing relay/RoleHistory. D/E requested 26/18 calls, returned 26/18 exact JSON files (pilot recorded 25/18 outputs), accepted 12/8 faction choices, 2/1 GM reviews and drafts, 7/6 authorizations and one admitted native round each. Each round admitted 13 actual communications plus six administrative details and six latest authorized initiative records; all six factions were immediate recipients. Both working checkpoints verified at minute 0 and SQLite integrity passed; zero committed months, ferry results or ledger transfers. E rejected a 427-character claim against the native 400-character cap, not a malformed model JSON envelope. D's second-round Guild approval was generated and validates read-only, but a workspace acknowledgment file race stopped delivery before journal admission; the as-run harness and prospective atomic fix are archived, no failed run resumed. The workspace-only relay gate adjustment enabled staff withholding for the ChatGPT relay, not structured draft; agent isolation was operator-attested, not OS-enforced, same model settings/seed not independently verified. No repository changes. D's second draft authorized six continuing assessments with no added effects. Actual accepted opening round replay rejects advancement in both arms because all six actors remain pending. This demonstrates a concrete pacing bottleneck, not that reaching month one is impossible; both runs stopped earlier than the bounded round limit. Independent interests and financing trajectories diverged before any H5 process executed, not a treatment effect. [Detailed evidence](docs/strait-compact-h5-experiment.md#h52-chatgpt-smoke-and-temporal-progression-finding--2026-12-27). No six-month qualification, human UAT or independent CP.2 recall claim.

## Temporal progression and consequential undertakings — V4-P1/P2/H5 (author approved)

**Author direction (2026-12-27):** The world continues to develop independently of the player's attention. Player interaction occurs when a consequential decision warrants that attention. Separate **elapsed simulation time**, **communication delivery**, **material decision/consent windows**, **continuing undertakings** and **player-facing Critical Decisions** without creating multiple authoritative clocks or masking real stakes. This amendment implements the existing [Punctuated Strategic gameplay and Dramatic Obligations](docs/strategic-experience-first.md#punctuated-strategic-gameplay-and-dramatic-obligations--2026-12-02) direction. The successful preservation of intent and consent is necessary, not sufficient for compelling strategic play. Use the existing single V4 queue; TP increments below are targeted P1/P2/P4 work, not a separate roadmap, H6 hypothesis, production scheduler or new gate on every other independent experiment.

**Verified architectural finding:** At `756c583c323b5e65b4f812bb68ad5541115f0c2c`, [strategic_cycle.py](runtime/strategic_cycle.py) requires the initial six H5 faction choices, then adds recipients of every same-boundary newly admitted communication to pending, irrespective of its materiality; `review_advance` rejects any pending actor, due response/deadline at or before the next boundary, or mid-interval delivery it cannot represent. [communications.py](runtime/communications.py) models actual delivery independently; delay alone is not authorization or resolution. [runner.py](runtime/runner.py) advances complete native intervals, including existing dated events and project resolution; [ferry_process.py](runtime/ferry_process.py) requires a complete interval at the original turn/minute boundary and owns recurrence once per interval. The verified opening rounds retrigger all six actors. Continued information requests and authorized assessments do not produce findings while time remains at minute zero. Do not misrepresent this as an observed six-round deadlock; no actual pair completed the first month.

### Active increments

| Increment | Status / order | Deliverable and exit evidence |
|---|---|---|
| TP.0 | DONE — read-only archived failure reproduction and atomic publication preflight | Reproduce the exact archived admitted-round advance rejection read-only, the 427-character actor claim, and the relay race; identify affected native validators, journal/replay, existing standing policy/project/response-window authority and scenario constraints before writes. Keep original and corrected policies distinguishable, archive unchanged. |
| TP.1 | IMPLEMENTED / mechanically qualified — fixed native intervals and material response windows (P1/P2) | Keep Strait Compact's original 30-day native intervals and all six independent opening choices. Routine communications and information exchanges remain delivered, remembered and available for the next legitimate decision; do not make every recipient automatically block the whole interval. Explicitly review standing or delayed consideration versus a material response opportunity required before a due commitment, meaningful change or expiry. Reuse native reviewed round/advance, response windows and journal; qualify the smallest missing revision-bound record for disposition, recipient, evidence, due boundary and unresolved obligation. No fabricated reply, consent, refusal or changed delivery time. |
| TP.2 | IMPLEMENTED / mechanically qualified — response resilience (P1/P3) | Address E's actual 427/400 rejection across the native speech path and role envelope, not merely prompt guidance. Prefer an aggregate speech budget preserving the current total 1,600-character maximum (four 400-character entries), with a documented bounded per-entry ceiling that admits the archived 427-character message; preserve exact text, sender, recipients, packet IDs, count and consent. Audit downstream native text fields before changing shared boundaries. Keep the scope to the relevant Strategic speech contract; do not change Narrative. No truncation, automatic resampling, fabricated consent or silent retry. Apply equally to D/E prospectively; private atomic relay handoff preflight is independent. |
| TP.3 | Evidence-gated — standing authority and continuing undertakings (P1/P2/P3); not a blanket prerequisite to smoke | Preserve independently issued standing orders across intervals: owner, objective, scope/limits, resources, effective/expiry time, delegation, prerequisites and material-change/renewal conditions. Reuse latest authorized initiative and native project/establishment/ledger where supported; distinguish authorization, scheduled/underway progress, credible findings, interruption, completion, refusal and actual effect. Demonstrate one bounded assessment/undertaking that produces decision-relevant information after elapsed time, without claiming works, transfer or acquired rights merely from prose. Reauthorize only when a new material decision exceeds standing authority, revises scope, costs, deadline, risk or affected consent; unrelated routine updates do not force repeat authorization. |
| H5.2 | One-month ChatGPT smoke pair DONE at 52165e7; fresh six-month comparison NEXT after selected-backend preflight | Both fresh smokes completed with common temporal and envelope policy and actual independent decisions. The [first-month evidence](docs/strait-compact-h5-experiment.md#h52-successful-chatgpt-paired-smokes--2026-12-27) warrants the fresh six-committed-month H5-D/E comparison; keep AFD disabled in both controls. If a material missing undertaking capability prevents play or consequence, implement only that demonstrated TP.3 slice before the affected rerun. Keep actual D independent calculation and E native recurrence, common inputs and all original process/knowledge/mechanical-opacity controls. Record failures and actual elapsed results; no qualification from synthetic/replayed records. CP.2 independent qualification may proceed separately. |
| V4-P2/P4 H3 and wildcard | Independent near-term experiential research; no elapsed H5 prerequisite | Run the exploratory High Volatility doctrine comparison when an appropriate independent GM/player path is available, then use the existing [Strategic Wildcard Events](#strategic-wildcard-events--h3h5-proposed-experiment) selected-only experiment, including a separately labeled **High Volatility** treatment of substantially greater magnitude/frequency. Do not conflate this with H5, preselect a required player reaction or silently change frozen arms. |
| TP.4 | Deferred — event-driven Strategic progression (P2/P4) | First attempt sequential existing native intervals with compressed presentation and standing authority; open Critical Decisions at relevant changes, actual due deadlines, independently initiated action or discovery. If live evidence demonstrates unrepresentable genuinely urgent intermediate boundaries, design the smallest reviewed response-boundary extension preserving one authoritative chronology, complete resource/accounting periods, exactly-once recurrence, actor scopes and deterministic replay. Do not make partial intervals run monthly stock/ferry calculations twice or bypass native safeguards. |

**TP.0–TP.2 implementation checkpoint (2026-12-27; based on merged `3f33b6360af3c0a819158a61f5a6a1a8cf5b7148`, #967):** The private smoke archive hash was reverified (see [actual evidence](docs/strait-compact-h5-experiment.md#h52-chatgpt-smoke-and-temporal-progression-finding--2026-12-27)). Both original admitted-round previews reproduce all six pending; exactly 22 D / 21 E immediate recipient deliveries remain unconsidered, no other pending actor at those replayed boundaries. E's exact response fails the old 400-character claim limit and passes the new envelope unchanged. D's Guild response exists and is valid JSON; its journal status remains dispatching and the console shows an empty acknowledgment parse error. Direct publication of an empty acknowledgment reproduces the race; 100 deterministic staged reply-then-ack publications passed using atomic replacement. This is external host preflight, not actual independent relay qualification. No archive modified or resumed.

- [Cycle](runtime/strategic_cycle.py) separates newly unconsidered speech from required opening decisions, unresolved initiatives and affected-actor review. Opt-in persistent H5 `--material-speech-review` presents exact private unconsidered delivery IDs, recipient/sender, claim and delivery time. Referee supplies only explicitly reviewed ordinary deliveries with recipient and reason; unknown/unclassified/material speech remains pending. The private advance digest binds each disposition, original delivery evidence and next consideration minute; Role History persists it with the native advance receipt. Old strict path remains default; no deferral of opening-boundary deliveries, effects, real deadlines, missing consents, unknown materiality or unrepresentable intermediate deliveries. All six still decide next native month. Scope to H5; no new scheduler/authority. No automatic adjudication of whether an offer is material: this requires actual trusted referee review.
- [Faction deliberation](runtime/faction_deliberation.py) uses at most four claims, 800 characters each and 1,600 total counting raw lengths, aligned with [native communication claim](runtime/communications.py) validation at 800; other native text bounds unchanged. This prospective shared Strategic speech change updates the ordinary independent-role prompt too; old frozen experiment prompts/revisions remain evidence, not byte-identical current prompts. No truncation, automatic retry or substitute decisions; existing recipient, replay, claim-not-truth and private scope guards preserved. The prior workspace-only staff omission workaround is now an explicitly supported H5 relay staff-omission option via `--advisory-recovery`; structured draft and confirmed malformed-final-content recovery remain local-only, no inferred recovery for uncertain relay delivery.
- 106 focused tests passed, including five new tests covering aggregate speech, native stage/replay, pending/altered/urgent/affected-review guards, next-window scope, journaled actual pilot path with synthetic independent transport in both arms, and atomic relay response publication with recorded staff withholding/uncertain stop. The affected-review negative control also passed on the final added assertion. 82 source/test/fixture blobs used in the local subset matched the pinned base. Original scenario/opening unchanged. Read-only mechanical counterfactual with synthetic deferrals and D reference arithmetic reaches minute 43,200 in each arm with one native ferry result; these are not semantic dispositions, actual decisions, independent D calculation, resumed play or H5 evidence. The next action is fresh real one-month H5-D/E smokes on the merged revision with the common explicit protocol. TP.3 remains evidence-gated; H3/Northern Line are independent.

### TP.1 advancement contract

- Open independent faction decisions at each required native boundary. Accept and admit communications and authorized initiatives under existing exact packet/review/consent gates. In the existing private GM review, categorize incoming messages by whether they convey information, exploratory negotiation, a concrete material offer/obligation or an immediate actionable risk; the classification is a reviewed pacing disposition, not an authorization or world fact. Ordinary speech does not require a new same-minute inference simply because delivered. A recipient can deliberate at the next legitimate boundary; preserve the message, source/recipient delivery time, scoped recall and unresolved response. No global conversational quiescence requirement.
- A GM may request a fresh same-minute decision only when a material response is actually necessary before the next valid advancement boundary, including genuine deadlines, materially changed terms, required consent or immediately consequential actions. Record why and affected actor(s), exact known evidence/time and disposition; no invented urgency, discretionary skipping or automatic acceptance. Unknown materiality remains fail-closed. TP.1 addresses the demonstrated same-boundary recipient gate only; retain the existing unrepresentable mid-interval delivery/deadline guards until a separately reviewed later extension. Do not infer that a recorded delayed delivery is itself a completed response. Do not treat an invitation to negotiate, incomplete assessment or pending ordinary correspondence as an ultimatum. Unresolved consent cannot become action, spending or fulfillment through advance. When deferring an ordinary ongoing matter, preserve all actor-known information and a scheduled consideration opportunity.
- Keep the existing fixed native monthly advancement and deterministic calculations. Require explicit reviewed boundary approval, check unresolved material windows and all authority, and reject an altered/stale review. No increasing the round limit as the principal fix, direct clock mutation, shifting delivery times solely to evade a guard, breaking the pinned scenario, inventing closure or using a SQLite shadow clock. A bounded same-time sequence that still contains unresolved material issues stops honestly; routine conversation does not stall the world.
- Verify a representative ordinary-negotiation fixture derived from the admitted-round shape advances once with all six valid independent-role choices represented (synthetic test, not live inference), durable scoped communication and no invented commitment; a genuine urgent window, withheld authorization or unknown materially actionable delivery prevents unsafe advance. Include owned resource/maintenance negative controls, delayed reports, interruption/reconciliation and exact replay with prior saved state, original native control behavior and terminal boundary. In live tests report calls, native months, actual committed effects, missed/overclassified opportunities, authority refusals and the experience of meaningful decisions rather than a reduction in call count alone.

### TP.3 and later causal progression

A strategic institution may choose to commission a credible assessment under available delegated capacity rather than request the same decision repeatedly. Record an authorized prospective scope and applicable timing/resources; the earliest legitimate elapsed boundary may generate a reviewed result or progress report from evidence and GM adjudication that gives another actor a new option, risk or cost. Keep unobserved truth private; do not assert a fictional precise cost, completed repair or financial commitment without basis. A genuinely unchanged standing instruction may continue without repeated player approval, but that is not automatic assent to a new NPC choice or counterparty terms. Keep all six independent H5 boundary decisions initially; changes to their cadence require a separate qualified delegation design. Exercise a deferred, interrupted or refused undertaking and a changed exposure/authority that requires renewed decision, rather than treating scheduled completion as proof of fulfillment. Preserve refusals, quiet progress, prevention and earned success.

Acceptance is **experience-first**: legitimate elapsed world change and evidence-linked new options, credible independent pressures and anticipation, meaningful tradeoffs and discoverable information, no compulsory accounting menu. The player is directing an institution, not participating in an endless administrative meeting. The independently scheduled High Volatility treatment deliberately tests stronger surprises; neither H5 completion nor High Volatility completion is a prerequisite to the other. Comparisons remain separate across model/backend and treatment policy; no causal claim from the ChatGPT smoke or a single successful synthetic checkpoint. Qualify mechanical opacity and human UAT independently.

## Autonomous Faction Dynamics — H4/H5 (author approved)

**Author direction (2026-12-27):** Manage NPC institutional desires, competing interests and decision stakes with offloaded, game-theoretic policy scripts behind the mask; the LLM interprets the resulting direction instead of repeatedly inventing a faction's motivation. The H5-D/E ChatGPT smokes at main `52165e773013f43e4cf77971d8010263c4b7d416` each advanced one native month with independent faction agency and scoped logistics, but all six factions authorized preparation or negotiation rather than material expenditure or crew reallocation. This suggests a concrete experiential hypothesis (not evidence that waiting was irrational): persistent endogenous incentives, opportunities and costs of inaction can promote self-interested, consequential play without gratuitous calamities. This is an extension of H4 independent agency and H5 autonomous dynamics within V4-P1/P2/P4, not a sixth hypothesis, replacement roadmap or dependency for the original H5 contrast.

- **Decision ownership:** At preparation freeze scenario-authored institutional desires, aversions, plausible competing priorities, subjective relative utility and exposure tolerance. At legitimate decisions, evaluate known developments, available means and commitments, competing interests, and opportunity costs of delay. Use actor-local evidence; hidden world truth must not become faction knowledge. The script selects a priority using deterministic, private, bounded weights. The independently scoped actor LLM interprets that priority into actual free-form intentions, terms, reservations and communications; it may adapt or decline for a material reason. The GM adjudicates only actual submissions and credible consequences; native authority and independently confirmed consent still govern execution. Do not treat an engine recommendation as consent, a completed project, an automatic adversarial act or a forced player decision. Self-interest may rationally favor cooperation, restraint, success, defeat or credible risk.
- **Mechanically opaque causal feedback:** Obtain signals from verified native state, authorized observations, actual delivered speech, chronology and committed outcomes, never from arbitrary GM assertions or rival private profiles. Recompute on the real boundary and relevant same-minute changes, never accumulate pressure per model invocation. A script-generated policy is not a second state authority. Persist profile/version, chosen and alternative priorities, component inputs/weights, source/observation references, boundary and exact prompt/response disposition in the private Role History; do not reveal these diagnostics to the player or unrelated factions. A change in physical, economic or political state requires existing native authority or a separately qualified process. Inaction costs must correspond to credible opportunity or elapsed conditions, not hidden fictitious financial charges. Where real objective completion is not represented, do not assert failure, invent stock balances, or reset urgency because a faction merely talks.
- **AFD.1 minimal implemented treatment:** [faction_dynamics.py](runtime/faction_dynamics.py) defines five private NPC profiles for Strait Compact (Maris remains the player). A bounded ordinal ranking evaluates desires less exposure, capped elapsed opportunity weighting, and distinct known relevant correspondents; message content remains claims rather than confirmed terms. Towns evaluates its own observed rough conditions, current/completed queue evidence, and the opportunity cost of allocating the single routine crew. An existing allocation disables competing crew proposals; the selected direction never allocates the crew itself. Other four NPCs lack typed economy/goal fulfillment in the frozen scenario, so ranking uses authored incentives, time and scoped correspondence, not fabricated revenue, debts, market share, deadlines or projects. Weights are deliberately experimental design choices, not calibrated probabilities, actual utility units or a solved strategic equilibrium.
- **Integration:** The persistent H5-E pilot's explicit `--faction-dynamics` flag (requires `--persistence --ferry-arm H5-E --material-speech-review`) selects AFD.1, separately identified in the journal and result. Both baseline arms remain unchanged by default; the original scenario/opening and native recurrence are unchanged. Direction and disposition appear only in independent NPC choice exchanges; the actor supplies one extra private `policy_response` (implement/adapt/decline and concise material reason). The journal preserves the raw response and admits only its validated native choice fields; no substantive rewrite or automatic replacement. Explicit referee and authorization paths are unchanged, no AFD content in player staff, player decision, or ordinary authorization prompts. Bind each assessment to the private verified checkpoint revision, packet, prompt digest and profile version, and verify it again at acceptance.
- **Mechanical checkpoint:** 111 tests passed in the available pinned-source Strategic suite (five new AFD cases, including a synthetic two-month live-path transport fixture with Towns choosing routine service, then maintenance under rough conditions; explicit independent fixture authorization drives the native effect, not the script itself). Preserve the distinction between fixture and actual gameplay. Full repository CI and fresh live qualification remain pending.
- **Qualification sequence:** (1) AFD.1 source and synthetic mechanics tests: deterministic recomputation, scoped knowledge, changed observable triggers/rank, no duplicate allocation, no clock/stock mutation, exact raw-to-native handoff and explicit refusal/rejection. (2) Run original fresh six-month H5-D/E separately with AFD off; also run a clearly labelled short matched H5-E versus H5-E+AFD.1 contrast on the same source/model/settings/opening/tape/temporal/recovery policy. Both must reach a genuine material decision episode (e.g. rough ferry at month 2); extend to six months if both qualify. Do not compare H5-D to AFD as a single-factor experiment. Evaluate actual distinct self-interested choices, time/initiative, concrete offers and commitments versus repeated preparation, costs and consequences, justified adaptation/refusal, actor knowledge, GM accuracy, scope, verified progression, workload and desire to continue. Compare opportunity/policy choices against actual outcomes; mocks and scores alone are not gameplay qualification. If the script merely adds verbosity, imposes stale preferences, motivates fictitious expenditure, reduces creative agency or fails to improve meaningful decision pressure, simplify or reject it. (3) AFD.2 evidence-gated: add only a demonstrated missing persistent causal signal or objective condition (e.g. actual market share, stock, constituency trust, standing undertaking progress), using existing checkpoint/ledger/Role History rather than another general simulation framework. AFD.1 does not implement generalized payoff matrices, equilibrium search, automatic spending, invented deadline events or generalized faction generation. Keep independent High Volatility, Northern Line, CP.2 and H1–H4 work available; preserve mechanical opacity and separate human UAT.

## Strategic Wildcard Events — H3/H5 (proposed experiment)

**Author direction (2026-12-26):** Establish future independent Events during matrix-like scenario preparation, drawing on Narrative's Event injection. A Strategic world must be able to surprise its participants with developments they did not initiate, anticipate or even know were possible. Developments outside the immediate crisis — elections, institutional changes, leadership succession, diplomatic realignment, market shocks, breakthroughs, disasters and unexpected opportunities — may materially transform the situation several turns later. Allow audacious, high-impact departures from the opening equilibrium, not merely a succession of local complications. These are fictional scenario developments, not predictions or assertions about actual people or governments.

- **Distinguish three origins.** Autonomous processes (H5) evolve established conditions; independent factions (H4) initiate their own strategies; Wildcard Events (H3/H5) introduce new independent external circumstances. A read-only GM attention reminder is none of these by itself. Wildcards supplement rather than replace ordinary GM invention, faction initiative or recurring processes. They may be beneficial, adverse, ambiguous or a major change of strategic context. Do not select them to punish success, guarantee conflict, maintain a predetermined balance or prescribe a campaign arc.
- **Prepare privately at scenario inception.** Have the scenario-generation LLM propose several diverse, plausible, potentially consequential Events for the fictional time horizon, including developments outside the initial theatre or faction roster. Freeze reviewed candidate identities, premise/basis, external actors/domains, occurrence or eligibility window in fictional time, conditional guards (when applicable), disclosure conditions and potential decision significance before player/faction choices. An Event may be a committed future external occurrence or a conditional candidate eligible for selection; distinguish the two explicitly. Do not prewrite a participant's reaction, an agreement, a mechanical result or a subsequent victory. The opening brief and continuing faction packets must not contain the pool, seed, future timings or latent alternatives.
- **Select and deliver.** Prefer an AGE-owned, reproducible selection at eligible native time boundaries using recorded seed/input and selection receipts; select only from eligible unopened candidates. The trusted preparation/orchestration role retains the private pool; a separate actual GM inference receives only the selected Event when due, its relevant actual world context and applicable response window. An Event already committed to occur is delivered when due rather than redrawn. Do not redraw for convenience, silently defer an unfavorable selection or count prompt exchanges as turns. Recheck conditional eligibility, record nonoccurrence/prevention/expiry as applicable, and recover the same pending delivery after interruption. Keep future candidates out of the GM's routine context and all unearned actor knowledge; a common-context demonstration cannot establish this isolation.
- **Realize, disclose and persist.** The GM establishes the compatible independent occurrence and interprets its consequences in the actual world. A selected cue is not an automatic stock mutation, unearned disclosure, actor order or fulfilled agreement. An external election or leadership change may change available institutional circumstances; an independently controlled faction still decides its own response. Where a hidden occurrence matters, persist its actual time, fact/basis, authority and audience before dependent adjudication; actors can discover it via differing dated reports, observable consequences or investigation. Use native time/action/permission/accounting authority for consequential effects, allow the occurrence itself to be an irreversible surprise, but open meaningful response opportunities before subsequent avoidable or participant-authorized commitments; stop rather than skip a required window. Store the material candidate/selection/disposition, admitted fact, scope and actual effects with stable IDs and replay/recovery evidence; CP's SQLite role journal and Memory Book record delivery and index accepted evidence, not a second world authority. No requirement to simulate all off-screen institutions or implement a new general-purpose scheduler.
- **Reuse before extending.** At main `9c7308ef87bd4b8b67402ddbf852b17902404e08` (#955), [Narrative's dramatic control](../narrative/runtime/dramatic_control.py) pins private scenario seed tables, delivers selected-only offers and recovers/settles them against native evidence. [Strategic's revelation trial](runtime/strategic_revelation_trial.py) already has seeded cue selection, but explicitly lacks scheduler/state authority; [event generator](runtime/event_generator.py) has reviewed one-shot eligibility/permission and due-boundary checks with scoped reporting, limited to civilian project templates and dedicated flags. Neither is a general private wildcard system. Reuse their semantics and existing time/establishment authority; test the smallest missing composition or delivery bridge, not direct Narrative imports, unreviewed account writes or a generalized event mechanics taxonomy.

**Minimal Strait Compact probe (proposed, V4-P2/P4):** Separately from frozen V4-A–D and H5-D/E, use the same synthetic six-faction premise and independently scoped GM/player/factions after minimum transport preflight. In matched short derivatives, keep ordinary GM creativity, dynamics, opening, model, persistence and initial knowledge equivalent. One derivative enables the privately prepared wildcard pool; the other does not receive the additional selected-only injection (ordinary independent developments remain legitimate). As an initial test, privately prepare a few competing external developments, with at least one selected/due within the initial horizon and at least one still unopened; e.g. an external maritime insurance authority unexpectedly changes eligibility for trade cover, creating competing diplomatic, logistical and economic responses. The actual pool is generated at setup, not this example mandated as the outcome. Advance through the due boundary and at least one consequential response/aftermath interval; aim for six committed months per arm if useful, not six prompt exchanges. Verify replayable selection, private isolation, conditional prevention/expiry and interruption recovery, chronology, scoped reports and actual consequences before evaluating effects on play. Measure novel decision opportunities, player/faction initiative, surprising but coherent changes, downstream effects and whether the change sustains engagement; count over-accommodation, arbitrary reversal, coincidence/farce, disclosure and authority failures separately. Record actual event, decisions, response windows and subsequent results, not just event counts. Include potentially transformative events in the initial pool. The separately labeled **High Volatility** doctrine probe can begin independently of elapsed H5 and of implementing this private wildcard selector; see the [course correction](#experience-first-course-correction--2026-12-27). A subsequent selected-only wildcard contrast may test stronger event frequency/magnitude with the same scope and causal safeguards. Hold GM doctrine constant when testing the selector; hold the exogenous input/selection policy constant when testing doctrine. Do not silently add either treatment to H5-D/E or equate a single exploratory pair with causal superiority. No runtime implementation, fixture modification or qualification is claimed by this plan.

## Experience-first course correction — 2026-12-27

**Review at main `1b600022f3f9bbfaae16d1b399416b474e753e30` (#966):** The five V4 hypotheses and authority contract remain valid, but execution has over-concentrated on the engineering of H5. Three local pairs and one independent ChatGPT smoke pair all stopped at month zero (zero of eight starts); the ChatGPT pair alone made 44 requests. The earlier S5b manual four-year rehearsal proves a different advancement path, not independent play. Actual independent strategies and admitted same-minute communications are promising but are not month-level consequences or evidence of H5 benefit. The current cycle still adds all immediate speech recipients to pending, and the ferry process requires one complete native interval. See the pinned [actual smoke evidence](docs/strait-compact-h5-experiment.md#h52-chatgpt-smoke-and-temporal-progression-finding--2026-12-27). H5 is one representative process experiment, not the product or the critical path for all research.

- **Immediate engineering priority:** TP.0 read-only preflight, TP.1 legitimate elapsed monthly progression and TP.2 native speech envelope/reliable transport. Qualify the narrow fixes against actual rejected artifacts and negative controls, then attempt fresh one-month H5-D/E smokes without waiting for all TP.3 undertaking capabilities (completed at 52165e7; see H5.2 successful evidence). Reuse authorized existing work and GM adjudication. Report actual changes, independent decisions and their consequences at the next observed boundary, not just a committed clock. If an undertaking cannot credibly progress under existing authority, stop the affected action and identify that specific TP.3 gap. Do not generate fake completion or block unrelated supported play. If both smokes complete, review experience and proceed with the fresh six-month comparison; if not, diagnose the specific stop rather than add a speculative subsystem.
- **Response recovery:** Distinguish transport/envelope or mechanical formatting from semantic adjudication and authority. TP.2 first admits the archived exact 427-character speech within a bounded shared envelope. Consider the smallest deterministic lossless canonicalization/identity binding if a further demonstrated formatting defect warrants it; preserve raw bytes, result, provenance, exact scope and substantive intent, never truncate or guess missing terms. For invalid/undelivered responses, investigate an explicitly authorized, bounded recovery policy as a separate prospective change only when needed: never repeat an uncertain dispatch or a committed exchange, preserve rejected originals and actual independent responses, distinguish formatting clarification from a new material decision, require independently confirmed meaning/consent where ambiguous, and pause if it cannot be verified. No silent retry, model-choice substitution, semantic rewrite by the host, or relaxed native authority. Preserve original failed archives, freeze matched policy equally across future arms and disclose recovery workload/confounds.
- **Independent experiential priority (V4-P2/P4):** Start the High Volatility GM-doctrine probe as soon as an appropriate separated player/GM path is available, even while the runner is blocked. Use an existing authorized premise (Strait Compact or the frozen Northern Line comparison if suitable), same opening and model/settings where feasible, same exogenous inputs and adjudication/role configuration. Label ordinary versus intentionally extreme dramatic doctrine. In the extreme arm encourage audacious, frequent, transformative and compound developments, cliffhangers, dilemmas and new opportunities, including external shifts, not merely incremental complications or routine updates. Suspend ordinary *creative discouragement* of escalation, calamity or reversal in this arm; measure implausible coincidences, excessive pressure, frustration and loss of strategic coherence as possible failures, rather than preemptively tempering the treatment. Preserve fictional chronology, established truth, player/faction choice, hidden information, realistic constraints and consequences. No predetermined faction reaction, invented authorization or guaranteed player victory/defeat. A standalone or manually mediated exploration is not native integration, independent-faction qualification or causal evidence about the wildcard selector. When the runner path qualifies, use the same bounded doctrine contrast in an appropriate native derivative if informative. Separately test the private selected-only Wildcard Events mechanism only if it adds a consequential distinction; do not require H5 first or bundle doctrine, selector and logistics into a supposed single-variable experiment.
- **Evaluate experience, not activity:** At meaningful episodes ask what changed, what was known to whom, why it mattered, what distinct feasible decisions were available, how independent opponents responded, what lasting effects followed, and whether a player wanted to continue. Include quiet, earned gains, losses, restraint, partial success, surprising information and genuine cliffhangers; do not demand an artificial number of decisions or reward mere escalation. Use actual transcript/state evidence and independent feedback, not GM self-grading. CP.2 fresh-context recall and V4-A–D H1/H2/H3/H4 qualification remain independent, not dependent on H5. Human author UAT remains separate.
- **Stop expansion:** Strait Compact is engineering qualification; Northern Line and the separately labeled High Volatility derivative are complementary experiential probes. No generalized scheduler (TP.4), new logistics domains, broader orchestration, extra retrieval optimization or native subsystem without a demonstrated material gameplay gap. Preserve prior controls, source/replay/scoping, mechanical opacity and the Narrative/Strategic human UAT AND gate. Fix only demonstrated blockers; adopt, refine, bypass or reject by gameplay evidence. The existing V4 queue remains sole roadmap; this is reprioritization, not another queue or a claim of implementation.

## Northern Line — comparative experience experiment (author approved)

**Source and status (2026-12-27):** The author supplied ClaudeAI's *NORTHERN LINE: A SIX-TURN MATRIX GAME* standalone prompt (Finland-centered strategic crisis) in conversation, and approved it as a complementary comparative experiment under V4-P4/P5. The user-supplied scenario and statements about actual people/events are input premises, not independently verified historical facts or forecasts. Preserve the exact original prompt as an authorized private frozen comparator; record source, date, bytes/hash and explicit premise/news mode before running. The source has not been published to this repository or frozen by this document. Do not retrieve or regenerate it from this summary. No production geopolitical campaign, baseline fact endorsement or automatic live news feed is approved.

Its useful features include a fixed six-turn calendar with a terminal debrief, five strategic decision domains with custom orders, explicit arguments/counterarguments, three resolution bands including partial success, independent-interest guidance and explicit terminal objectives. Its limitations include a common-context GM playing every opposition role, visible dice and quantitative evaluation tracks, dice disclosed before the GM settles modifiers/risk, constrained third-party activity, largely unmodeled/possibly forgotten hidden conditions and potential objective-score optimization. The visible mechanics are a property of the external control, **not** an AGE player-facing feature. Preserve the legitimate external comparison even if its simplicity produces better gameplay.

| Arm | Experimental configuration |
|---|---|
| NL-A | Claude's exact standalone prompt, including player dice submission/optional simulated roll, its five visible tracks and original argument/roll sequence. External comparison only. |
| NL-B | AGE-supported persistence and hidden, privately recorded adjudication. Preserve original six-turn premise, evaluation bands/criteria and plausible free-form choices as far as compatible; commit argument assessment/conditional effects before an engine-owned draw, expose only in-world information and outcomes. B combines changes to adjudication, opacity and persistence; A/B cannot isolate their individual contributions. |
| NL-C | B plus independent role deliberation and scoped exchanges for material factions; do not allow the GM to replace faction choices or infer voluntary consent. |
| NL-D | C plus bounded Autonomous World Dynamics and privately prepared Wildcard Events. Meaningful hidden or emerging circumstances may change opportunities independently of the player, including major beneficial/adverse/ambiguous developments. Where a new circumstance changes the validity of an evaluation rule, predefine the rule or record the comparison limit; never move goalposts retrospectively. |

**Experimental discipline.** Use the same authorized and frozen opening, six actual calendar turns, player role, common objective/evaluation definitions, model/settings and relevant contemporaneous external inputs where feasible. Freeze news off or precommit the same dated external source tape; mark unverified or fictional premises as such and avoid retroactively changing the fictional timeline. A live-news run is a separate uncontrolled treatment; do not present future scenario developments as actual news. Preserve independent decisions and legitimate early closure/failure rather than force matching choices or fabricate turn completion. Use the same dice sequence where practicable without disclosing future outcomes to model/GM/player; record actual model settings, intervention, scope, decisions, adjudication and terminal results. If meaningful evaluation requires isolating opacity, determinism or recurrence from the bundled A/B or C/D changes, run a targeted matched contrast instead of assuming causation; do not turn four configurations into mandatory gates or implement a universal scoring subsystem.

**Success criteria.** Compare actual completed turns and calendar, substantive distinct choices, independent opposition, surprise/coherence, meaningful costs and partial outcomes, initiative, consequences of waiting, continuity and understanding of stakes without hidden-state/mechanical leakage, GM interventions, operational failures, workload and the player's desire to continue. Review qualitative evidence and specific decision episodes; compare terminal criteria as a secondary evaluator, not a universal AGE public scoreboard. Use fresh runs and human UAT; no claimed superiority from source inspection or mocks. Treat NL-A as an external experience control and NL-B–D as separately labeled exploratory derivatives; no rewriting original prompt/control, forced geopolitical implementation or new development queue. Strait Compact remains the bounded engineering qualification of CP/H5/Wildcards. Run frozen NL-A independently when the exact authorized private prompt and controlled premise/news mode are available; it does not require the AGE runner, TP or H5. Its experiential baseline can inform later AGE-supported derivatives without making their implementation a gate to play. NL-B–D remain evidence-led, not mandatory before H5 or CP.2.

## Historical long-horizon anchoring queue — 2026-12-02

The [Strategic experience-first roadmap](docs/strategic-experience-first.md#controlling-architecture-correction--long-horizon-anchoring-2026-12-02) was the active Strategic queue before V4. S5a/S5b manual rehearsal is complete; isolated recall and independent inference remain unqualified. See the [Strait Compact opening and evidence limits](../docs/strategic-strait-compact-s5a.md). The purpose of AGE is to anchor internally consistent LLM decisions and narrative information across dozens or more game turns while preserving a capable GM's creative judgment, fluid agency and consequential factional conflict. S0–S2, S3a and S3p are implemented/reported exploratory history with distinct evidence limits. S3 frozen causal convergence remains outstanding but deferred; the remaining S3b–d experiential principles are integrated into S5/S8 as naturally occurring opportunities, not separate gating trials. S4 consolidation folds into evidence-led S6. S5b long-horizon and genuine fresh-context comparison, S6 repairs, S7a lore/S7b selective adjudication, S8 contrasting transfer and S9 independent play/author UAT follow. Preserve all historical/source/authority/replay gates and Narrative/Grand Tactical scope. Earlier NEXT/WIP instructions and short-trial sequencing below are historical, not competing work queues. No new runtime or acceptance claim follows from this amendment.

**Strategic product identity (author clarification, 2026-12-02):** Primarily text-based strategic command through abstract reasoning and free-form player/LLM initiative, not a reproduction of a graphical grand-strategy simulator. Native mechanics and precise logistics are selective supports, not the limits of plausible intent. Future full-stack visuals and animations support orientation and immersion while respecting scoped authoritative state; they do not prescribe actions or establish new facts. See the [controlling product identity](docs/strategic-experience-first.md#product-identity--expressive-strategic-command-not-a-graphical-grand-strategy-simulator). Preserve deferred service and independent UAT gates.

## Controlling hypothesis-first experiential amendment — 2026-12-01

Author direction: return to the central AGE hypothesis. Off-load durable world
state and deep lore; let the LLM retrieve relevant context, interpret state
and state change, improvise and adjudicate, and persist newly established
facts and consequences outside the conversation. The intended advantage is
greater internal consistency and continuity without sacrificing the LLM's
native creativity, judgment or player-facing experience. Tools provide
computation and native constraints where materially necessary; they do not
replace ordinary GM reasoning. A matrix is a supported adjudication tool,
not an exhaustive representation of everything that can happen.

**Historical hypothesis-first ordering (2026-12-01):** the following table retains provenance; the controlling 2026-12-02 experience-first queue above supersedes its NEXT/P0 sequencing. Retain the preceding implementations,
CI regressions and native/source/visibility/replay safeguards as assets.
Freeze speculative feature expansion, additional handcrafted qualification
fixtures, additional generic trial infrastructure, automatic scoring and
advanced UX. An untested capability is unqualified, not a failed capability.
Do not optimize a maturity score or count of merged PRs. Test the original
hypothesis before investing in more mechanics. Existing Great War/private
Corom source approval, independent-model and author UAT gates remain
distinct; no widened setting, cross-scale, service or Enterprise scope.

| Order | Status | Deliverable / exit evidence |
|---|---|---|
| III.H1 | Partial — state-only rehearsal executed; III.H1p reviewed; III.H1s.1–4 reported complete; S0 implemented; S1/S2 reported exploratory complete; NEXT S3p punctuated gameplay and Dramatic Obligations, then frozen S3 / III.H1s.5, remaining S3b–d and S4; follow S0–S9 | Run a matched vanilla and external-state trial using the approved Constantinople experimental premise; deliberately introduce previously unspecified people, relationships, facts and commitments. Record exact player intents, GM output, before/after state, context resets, what was retrieved and how the next GM judgment used it. Label execution mode accurately. |
| III.H2 | Partial — communication integration and experiential constraints identified | Audit the observed retrieval–interpretation–persistence loop against the [hypothesis qualification protocol](../docs/strategic-hypothesis-qualification.md). Locate the first actual failure: missing representation, failed retrieval, misinterpretation, unjustified mechanic restriction, failed persistence or poor presentation. Test contradiction, supersession, visibility and fresh-context recall. |
| III.H3a | Merged (#552); prior reported focused regression passed; independent qualification pending | Integrate existing material communication records into independent matrix decisions, player messaging and scoped briefing; no new state schema. Preserve sequential information visibility, explicit actor routing, atomic rejection, consent and replay. |
| III.H3b | DEFERRED until matched play demonstrates a retrieval failure | Qualify knowledge propagation and contextual historical retrieval; fix only demonstrated gaps, not a general knowledge subsystem. |
| III.H3c | P1 — guidance refinement after experiential replay; runtime changes conditional | Refine player-facing strategic interpretation and GM dramatic direction through guidance and actual gameplay; avoid additional mechanics unless evidence warrants. |
| III.H3 | Continuing constraint | Prefer GM doctrine, semantic retrieval, existing descriptive establishment and scoped memory before runtime changes. Qualify the minimal missing state expressiveness only if an actual consequential fact cannot be represented/retrieved. Reuse existing record authority; no second truth store, arbitrary state patching, or specialized subsystem for ordinary fictional facts. Repeat the failed interaction and its negative control. |
| III.H4 | Pending | Add contextual deep-lore retrieval to the external-state trial using an authorized, pinned setting corpus. Compare with the same opening facts but no on-demand corpus access. Record exact source basis, relevance, use, erroneous retrieval and missed opportunities. Synthetic fixture knowledge alone is not deep-lore qualification. If private sources are unavailable, mark this arm blocked independently. |
| III.H5 | Pending | Add existing selective native adjudication to the state-plus-lore arm. Compare whether the rules/engine improve material consistency without reducing feasible improvisation. Optionally test additional independent-faction or Concern orchestration one at a time if they address observed deficiencies. Retain, simplify, bypass or defer each capability according to evidence. |
| III.H6 | Pending | Repeat a sufficiently long, contrasting campaign with unseen generated circumstances; verify that off-loaded state survives resets, semantic lore retrieval remains relevant, and the LLM produces coherent dramatic play and closure. Qualify generation on actual play, not a larger fixture library. |
| Gate | Pending | Report comparative observations, failures and cost; make an explicit adopt/refine/reject recommendation for AGE. Independent model play and author UAT are separate requirements; historical approval is not implied. |

**Historical 2026-12-01 sequencing (superseded):** S3p, frozen S3, remaining S3b–d and bounded consolidation preceded matched qualification. III.H1p qualitative premise review is complete; see the [recorded findings and comparison contract](../docs/strategic-constantinople-state-only.md#iiih1p--premise-qualification-review-2026-12-01). Preserve the frozen opening; strategic leverage and secondary faction ambitions remain experiential questions. The author-approved [1453: The Last Siege state-only experiment](../docs/strategic-constantinople-state-only.md) supersedes Disputed Succession as the primary comparative reference case; retain the latter for regressions. C1–C2 bounded premise and initial state are implemented, C3 manually mediated six-interval native state-only execution passed replay, but controlled A/B, independent inference and fresh LLM context qualification remain open. C4–C7 correspond to III.H4–H6 and transfer: deep lore, selective adjudication, comparison and generalization. No historical outcome is prescribed; no siege-specific runtime expansion. The author-supplied Kashmir and 1453 controls are documented in [Strategic experiential controls](../docs/strategic-vanilla-control-review.md). Their fluid diplomacy and counterfactual closure contrast with earlier reported matrix friction, but different scenarios cannot isolate a causal effect. Freeze further speculative implementation. Compare the bounded Constantinople reference premise with ordinary textual state versus durable scoped retrieval/writeback only; hold GM guidance, opening, initial probes and context budget comparable. Keep native computation optional until its separate arm. Preserve a thinking opponent, consequences grounded in plausibility, actual resource limits where material, meaningful defeat and professional staff presentation. If vanilla is superior, isolate and simplify, bypass or defer the offending mechanism; do not preserve a feature merely because it exists. The explicit experimental reference-case exception does not admit a production historical setting or authorize other historical scenarios.

Reuse the existing Chat-first interface, checkpoint,
trial harness and local CLI as appropriate; a manually supervised ChatGPT
dual-role rehearsal is valid exploratory evidence if labeled, but not an
independent-model trial. Do not block all experimentation on loopback access.
If execution is unavailable, report the exact blocker and a reproducible
handoff rather than substitute scripted tests or another launcher for
gameplay. Do not wait for private Corom access to test source-independent
state continuity; equally, do not claim deep-lore fidelity without sources.

### Author-directed calamity overload experiment — 2026-12-01

**III.H1s.1–4 — reported complete. NEXT: S3p — punctuated gameplay and Dramatic Obligations; S3 / III.H1s.5 remains outstanding under frozen guidance.** The [stress protocol and reported findings](../docs/strategic-calamity-stress.md) record six intervals, 14 of 15 attempted cues admitted, 41 records, and reported replay and scope checks. Extraordinary developments sometimes created valuable leverage; unrelated coincidence accumulated into farce. The GM also introduced an unauthorized player apology and premature information. Preserve these as negative controls, not successful play. No new native verification in this amendment.

| Order | Status / objective |
|---|---|
| III.H1s.1 | Reported complete — initial overload seed. |
| III.H1s.2 | Reported complete — different seed, identical pools and density. |
| III.H1s.3 | Reported complete — exceptional and absurd wildcard emphasis. |
| III.H1s.4 | Reported complete — opposing-faction disruption; reused trial 2 deck. |
| III.H1s.5 | P0 outstanding — causal connections versus independent shocks, fixed attempted density. |
| III.H1s.6 | Exploratory R0/R1 and explicit Initiative runs reported; independent qualification pending. |
| III.H1s.7 | Reported exploratory complete — combined asymmetric power, variable initiative, seeded chaos and consequential revelations; full current-build and independent qualification pending. |
| III.H1s.8 | P0 — S0 implemented; S1/S2 reported exploratory complete; S3p NEXT, S3/.5 outstanding, S3a reported complete, remaining S3b–d payoff-dilemma qualification, then S4 bounded consolidation. |

Maintain the frozen premise, ordinary GM guidance, player authority, scoped knowledge and native state-only records. Precommit each deck and treatment, distinguish independent calamities from their consequences, preserve blocked draws and early terminal outcomes. No hidden rerolls, forced player actions or invented consent. Do not tune frequency prematurely or introduce runtime machinery. These are bounded exploratory trials, not independent-player or causal qualification. After the series, return to matched A/B, fresh-context and subsequent deep-lore qualification; ordinary Concern doctrine remains unchanged.

### Reciprocal initiative — author direction 2026-12-01

**Exercise of factional power can create opportunities for other factions to exercise theirs.** Inspired by Jensen's Fighting Formations Initiative expenditure, not a success-based equalizer. Separate accumulated Power, capacity/readiness to act (Initiative), and situational Leverage. Actual commitments, attention, exposure and resource use create potential responses; efficient or unsuccessful activity may produce different openings. No automatic punishment of success, invented resources, compulsory counters or equalization. A bounded numeric track is authorized solely for the combined experiment; production adoption remains evidence-gated. Preserve independent ambitions and scoped knowledge. Test the [Harbor Compact](../docs/strategic-reciprocal-initiative.md), a synthetic non-catastrophic commercial rivalry, in matched ordinary versus reciprocal-initiative GM-guidance arms with the same native state-only opening. Conditional combined external development arm follows. This narrowly author-requested contrasting fixture is an exception to the fixture freeze, not production setting admission. No runtime expansion. Retain ordinary matched vanilla/AGE, independent inference, deep-lore and author UAT gates.

### Consequential revelations — controlling experiential direction 2026-12-01

**Create compelling factional conflict through consequential new information that invites intelligent player responses.** Absolute power or agency balance is unnecessary. Initiative governs competitive tempo, not entitlement to victory. Independent ambitions, chaos and causal convergence change circumstances; fog of war and GM Fiat govern credible disclosure; the player decides how to respond; AGE preserves consequences. No guaranteed recovery, compulsory reversals or artificial equalization. The [combined trial](../docs/strategic-consequential-revelations.md) is implemented and reported replayed; prioritize adaptive decision quality and terminal consequences through the [experience-first roadmap](docs/strategic-experience-first.md). Retain .5 and all independent, source and author gates. Judge materiality, uncertainty, actionable responses, opponent adaptation and lasting consequences rather than equality or outcome alone.

### Controlling Strategic mission — factional conflict

**Build compelling games of conflict between factions.**

- **Player:** directs a faction to achieve its ambitions.
- **Opposition:** independent factions pursue their own ambitions.
- **Game:** competing ambitions, constrained power, strategic leverage and lasting consequences.
- **GM:** interprets circumstances, directs independent actors and adjudicates plausible outcomes.
- **AGE:** supplies relevant deep lore, preserves authoritative state and supports consequential adjudication.
- **Success:** intelligent decisions matter; gains are earned, losses are real, and outcomes emerge from play.

Conflict may be military, political, economic, ideological, religious or diplomatic.
Catastrophe is optional; consequential opposition is not. Cooperation, negotiation
and internal cohesion matter through their effects on factional conflict.
Personal relationships and individual motives matter where they shape factional
behavior. Strategic is not a general-purpose storytelling engine, romance
simulator or philosophical exploration. Narrative remains personal Pivoton
experience; Grand Tactical remains the deferred combination of personal
experience and factional authority. No change to either track's scope.

### Premise generation and qualification — author direction 2026-12-01

**Generate a situation worth contesting, not a story to be enacted.**

Every Strategic premise must answer five questions:

| Requirement | Qualification question |
|---|---|
| Ambition | What does each consequential faction seek? |
| Conflict | Why are their objectives incompatible or contested? |
| Constraint | What prevents unilateral imposition of each faction's will? |
| Leverage | How can intelligent player or opponent choices change the balance? |
| Consequence | What valuable gains, losses or enduring commitments can result? |

Asymmetry, scarcity, uncertainty, temporal pressure, interdependence, named
individuals and causal convergence are supporting affordances, not mandatory
ingredients. Stakes without leverage produce helplessness; leverage without
consequential opposition produces trivial play. A premise may support
asymmetric victory, compromise, limited success or defeat without forcing
any of them. Qualify feasible alternatives, not a predetermined plot.
A promising premise is a hypothesis about playable conflict, not proof of
player enjoyment.

Use a concise **Premise Qualification Review** as an LLM authoring practice:
identify weak or passive opposition, missing ambitions, implausible constraints,
illusory leverage, trivial or predetermined outcomes and unsupported lore.
Revise the premise before establishing opening state; do not secretly rewrite
established facts during play. No numeric premise score, new runtime subsystem,
generic storytelling requirements or additional mandatory fixture library.

Separate three experimental variables: premise quality, GM doctrine and AGE
augmentation. Hold premise and doctrine constant in the matched state-only
comparison; hold the support architecture constant when comparing alternative
initializations of the same conflict concept. Historical familiarity and
implicit pretrained lore are confounds, not evidence of AGE retrieval.
Use actual play to test whether premises sustain decisions and opposing
initiative. Record counterexamples, including an apparently dramatic premise
that offers little leverage and a non-catastrophic conflict that offers
consequential competition. Quiet intervals and successful prevention remain
valid outcomes.

| Work | Priority |
|---|---|
| III.H1p — Premise review | DONE — qualitative review recorded; premise retained, leverage and secondary ambitions to be tested in play. |
| III.H1a–c — Play and recovery | P0: qualify the existing choice doctrine and matched state-only comparison; do not confound a better premise with better persistence. |
| III.H4 — Lore-assisted initialization | P1: test grounded premise generation separately from in-play lore retrieval, with authorized sources and explicit provenance. |
| III.H6 — Generalization | Test a contrasting non-catastrophic factional conflict (e.g. commercial rivalry or political ascendancy) and alternative initializations of the same concept. Reuse supported settings and existing state authority; no blanket admission of new settings. |

The testbed exists to identify transferable AGE capabilities. Do not pursue
standalone discovery, reconciliation, routine administration or literary
themes as Strategic qualification targets unless they directly serve a
contested factional objective. Do not add mechanisms merely to increase
dramatic intensity. Prioritize compelling, consequential factional play.

### Experiential quality qualification — author direction 2026-12-01

The exploratory Constantinople rehearsals established that state-only play
can preserve diplomatic continuity without requiring a matrix. They did
not establish compelling entertainment, independent opposition, replayability
or superiority to vanilla. The next increment is premise review and shared GM-doctrine qualification
through comparative replay, not new runtime machinery.

| Order | Priority / status | Deliverable and evidence |
|---|---|---|
| III.H1a | P0 — NEXT | Apply the choice and human-stakes doctrine below to the existing Constantinople premise. Prepare the same GM instructions for both arms; replay a six-decision state-only campaign as a smoke rehearsal, then conduct a matched vanilla/state-only comparison. Preserve opening facts and horizon, player priorities, initial intent probes and context budget. Do not treat an improved prompt as evidence of a state-system benefit. |
| III.H1b | P0 | Examine actual choices, independently motivated opposition, earned accomplishments, credible setbacks, and consequential closure. Preserve representative player-facing briefings and actual decisions, not merely summaries or numbers. Identify dominated, redundant, unavailable, cosmetic or artificially constrained options. Include proactive and unconventional orders. |
| III.H1c | P0 | Exercise a fair fresh-LLM-context recovery in both arms, with equivalent recap opportunity and scoped state retrieval in B. Test a named person's stakes, an earlier limitation or promise, a corrected report, an earned accomplishment and their effect on the next decision. A Python reload alone does not satisfy this gate. |
| III.H2 | P0 — evidence review | Compare quality and friction against the earlier rehearsals and matched controls; isolate doctrine/presentation from representation/retrieval and material adjudication. Record actual failures, trade-offs and counterexamples. If B is worse than A, simplify or bypass the demonstrated cause. |
| III.H3c | P1 — guidance first | Refine causal convergence, opportunity reachability and closure only from observed play; no mandatory dramatic events, success quotas or new subsystem. Reuse existing descriptive and communication records. |
| III.H4 | P1 — separate increment | Add pinned, scoped contextual deep lore and qualify its effect on choices, institutions, motivations and plausible consequences. |
| III.H5 | P2 — conditional | Introduce selective native computation only where actual play exposes consequential adjudication uncertainty; ablate independently of lore and state. |

#### Strategic GM doctrine for compelling choices

- **Materiality:** choices should plausibly alter circumstances or prospects;
  distinguish a statement, intent, commitment, attempted action and outcome.
- **Exclusivity:** present genuine competing uses of time, authority, scarce
  assets or goodwill when circumstances warrant; do not invent arbitrary
  incompatibilities or make all domains compulsory.
- **Uncertainty:** convey what is known, uncertain or disputed; avoid both
  guaranteed success and surprise based on information the player could
  reasonably have acquired but was arbitrarily denied.
- **Legibility:** state why a decision matters, its salient costs and risks,
  and the feasible alternatives. No requirement to expose internal machinery.
- **Personal investment:** give significant individuals plausible independent
  responsibilities, loyalties, relationships, limits and concerns. Let them
  communicate and initiate action. Persist meaningful commitments and changes
  in cooperation using existing records, without universal numeric relationship
  ratings or importing Narrative combat/emotional mechanics.
- **Consequence:** let decisions produce lasting changes, including earned
  successes and preventable losses. Revisit a prior consequence when relevant,
  not as a mandatory reference each turn.

Use the professional staff turn structure and five-domain menu as the
reference presentation: results, independent opposition, assessment, two
meaningfully distinct options per domain, optional communication and custom
orders. Where options are constrained, explain why rather than fabricate
a false choice. Custom initiatives receive the same plausibility standard as
menu options. Multiple compatible orders are permitted.

A compelling campaign is not an uninterrupted deterioration curve. Generate
credible opportunities as well as threats from the circumstances and actors'
interests: assistance, political bargains, preservation of valued institutions,
unexpected discoveries and local accomplishments even in defeat. Opportunities
must be feasible and their successes consequential; never guarantee a rescue,
invent consent, or award a success merely for pacing. Opposition acts proactively
toward its own objectives, may adapt, refuse or compromise, and need not
escalate or oppose every action.

Ratcheting stakes and powder-keg conditions arise from interacting causal
pressures (material scarcity, coalition strain, uncertain relief, independent
decisions). Forewarn when evidence permits; give players a real chance to
prevent or redirect convergence. Preserve quiet periods and decisive successes.
Dramatic Direction Review is a qualitative GM practice, not a drama meter,
mandatory complication scheduler or permission to override plausibility.
Historical reference outcomes are not scripted deadlines.

Closure distinguishes primary objective achievement, meaningful secondary
accomplishments, costs, lost opportunities, unresolved obligations and
remaining uncertainty. A terminal experimental horizon is not necessarily
a resolved crisis. No artificial victory, defeat or negotiated concession
to satisfy the turn count. Retain the established no-post-death constraint
where an embodied Pivoton is involved.

#### Acceptance evidence (not automated scoring)

Capture concrete decision episodes: what the player knew, the competing
alternatives, chosen or custom intent, independent actor response, GM
adjudication basis, resulting state and later consequences. Assess all six
choice criteria, human investment, opposition initiative, opportunities for
accomplishment, pacing, closure and internal consistency qualitatively.
Include a counterexample where good play avoids a threatened crisis or
achieves a meaningful success; do not force it into a particular run.
Player enjoyment and AAA quality remain unqualified until independent play
and author UAT. Do not equate replay validation, record counts or a polished
briefing with compelling gameplay.

### Responsibility boundary

- Lore: authoritative knowledge, provenance, chronology, native rules.
- State: externally persisted identities, facts, relationships, dispositions,
  actor knowledge, obligations, history and resolved outcomes.
- LLM GM: interpretation, plausibility, human dynamics, routine fiat,
  strategic dramatic direction, staff presentation and creative proposals.
- Tools: selective accounting, actual consent/authority, materially contested
  native resolution, validation, scoped retrieval and deterministic replay.
- Player: meaningful choices and consent to material commitments; never
  force a preferred trajectory, predetermined crisis or artificial branch.

Keep GM proposals, assumptions, claims and actual committed facts distinct.
Use the lowest sufficient granularity. A newly established family relationship
does not need a family subsystem or a numerical effect; an actual material
commitment still requires supported authority and an appropriate record.
A creative description cannot manufacture resources, consent, hidden
knowledge or rewrite a resolved outcome. If a consequential effect is not
supported, record the limitation and seek a grounded alternative.

Player-facing experience is the GM's interpretation of grounded circumstances,
not a raw dump of engine fields. Introduce strategic Dramatic Direction Review,
human continuity, adaptive diplomacy and forewarning as concise GM practices
first; add tools only for demonstrated failures. Evaluate against vanilla
gameplay for creativity, agency, pacing, consistency and context burden.
Preserve quiet and proactive play as well as crises; no compulsory escalation
or guarantee of victory. The earlier III.S packages below are implementation
history and supporting evidence, not additional automatic work items.

## Earlier Phase III correction — 2026-12-01

Author approves reopening limited strategic implementation after experiential
review: generalize ratcheting stakes and powder-keg conditions as
[causal convergence](../docs/causal-convergence.md), applicable to any generated
scenario or campaign within its supported authority. This supersedes the
earlier feature-closure prohibition only for the named work below. No new
campaign scope, native ruleset, cross-scale integration, or service work.
Earlier mechanical completion and independent acceptance gates remain valid.

**Adaptive strategic referee amendment (author-approved):** The strategic
experiment must test whether contextual GM fiat, persistent ad hoc rulings,
selective reification and independent institutional activity improve gameplay
beyond a fixed matrix. See the [adaptive referee contract](../docs/strategic-adaptive-referee.md).
This is a bounded Phase III hypothesis, not a commitment to comprehensive
dynamic world simulation. Keep the same authoritative engine, native setting
boundaries and private sources. Use the existing request/replay history and
Memory Book projections before adding any record type. The historical queue
below records the preceding work; the hypothesis-first queue above controls the next increment.

| Order | Status | Deliverable |
|---|---|---|
| III.S1 | DONE (CI, #517) | Novel-order prerequisite implication; preserve ownership, affordability, bounds and replay. Tests 46713326702 and bundle 46713326743 passed. |
| III.S2 | DONE (guidance, #517) | Shared campaign-independent causal authoring contract; experiential benefit remains unqualified. |
| III.S3 | DONE (static audit; review pending) | [Authority map and negative controls](../docs/strategic-authority-audit.md): existing records reused; matrix accounting excludes legacy negotiation/projects, dependent-event history gap identified. No runtime changes or execution qualification claimed. |
| III.S4a | Merged (#525); CI not reverified | Compile one bounded causal pattern into existing dated dependent events; test prevention, adverse and beneficial convergence, references, bounds, ordering and unchanged baseline. No general scheduler or runtime DSL. |
| III.S4b | Merged (#526); CI not reverified | Qualify contextual strategic fiat and persistent precedents using existing records first: certain routine outcome, contested or unsupported intent, changed circumstances, scoped recall and explicit supersession. No inferred consent or arbitrary state patches. |
| III.S4c | Native commitment pilot; CI/review pending | Selectively reify one consequential institution or undertaking: stable identity, source, ownership, jurisdiction, objective, actual capacity and ongoing obligation. Reuse existing actors/projects/accounts/agreements as applicable; dynamic actor or account admission only if the pilot demonstrably needs it. |
| III.S4d.1 | Merged (#531); CI not reverified | Qualify independent negotiation and authorized continuing activity in the matrix cycle, including refusal, delayed effect, changed plan and interrupted obligation. Audit existing compatibility restrictions; adapt only material gaps. |
| III.S4d.2 | Merged (#532); CI not reverified | Qualify permission-gated continuing activity and sequential player/model workflow; preserve opening accounting and distinguish active consent from effect. |
| III.S4f.1–4 | Merged (#530); CI not reverified | [Dynamic Strategic Concerns](../docs/strategic-concerns.md): compound crises, human friction, relationship tables, independent disruptions, wildcards, selection and orchestration. [585 initial prompts](../docs/strategic-concerns-corpus.md); no new runtime authority. |
| III.S4f.5 | Merged (#534); CI not reverified | Qualify persistence, disclosure and supported prospective material adjudication during play; identify actual authority gaps before introducing new operations. |
| III.S4f.6 | Merged (#536); CI passed per author; experiential review pending | Qualify compound crises, cross-faction human relationships, exceptional beneficial/adverse wildcards, preparedness and quiet controls. |
| III.S4e | Merged (#538); CI passed per author; experiential review pending | Integrated adaptive-referee test: an unanticipated player initiative changes future affordances, an independent actor responds, an established commitment is recalled after context reset, and a later development uses the recorded result. Compare to fixed-matrix baseline; reject unsafe or unnecessary expansion. |
| III.S5a | Merged (#539); CI not reverified | Stock-only weekly River Basin Relief rehearsal with delayed reports, permission, transfers and prospective concerns. |
| III.S5b | Blocked on source review | Source-reviewed private Corom variant and structurally different synthetic qualification case. Preserve original scenario; no publication of private evidence. |
| III.S5c | Merged (#540); CI not reverified | Generalize scenario configuration and quality review; generate a fresh premise without copying either fixture, then qualify actual native trajectories and gameplay. |
| III.S5d | Merged (#542); CI not reverified | The Disputed Succession: situation-first configuration, mixed resources, continuing commitment, contested consent and contrasting political trajectories. |
| III.S6a | Merged (#543); CI not reverified | Matched opening, scoped model roles, explicit Concern review, before/after evidence and timing; scripted tests only. |
| III.S6b | Merged (#544); CI not reverified | Exact reviewed permission command and explicit actor-local synthetic player approval; atomic combined decisions. |
| III.S6c | Local trial CLI implemented; actual inference blocked on endpoint access | Run actual independent model trials and unseen-premise generation; assess strategic depth, distinctiveness, opportunities, pacing, forewarning, accounting, closure and inference cost. |
| Gate | Pending | Independent model play and explicit author UAT; historical approval separate. Adopt/refine/reject experimental findings for full AGE. |


## Current ordered roadmap — 2026-11-28

**Earlier phased roadmap — reaffirmed 2026-11-30; superseded in active strategic ordering by III.H above.** Follow the seven-phase [master roadmap](../PLAN.md#development-phases-and-immediate-priorities); strategic feature closure remains in force except for the controlling Phase III correction above. Phase I is mechanically qualified for the existing Great War baseline, not author accepted. Phase II uses contrasting existing eight-quarter Great War trajectories and retained Conflagration structural references; no new campaigns or mechanics. Phase III prioritizes actual independent model decisions, faction identity, matrix adjudication, understandable tradeoffs, staff briefing, decision confirmation, fresh-context continuity, replay and author-led acceptance (currently deferred). The blocked pinned Conflagration source-byte handoff and historical approval remain separate content issues, not new generalized engine work. Phases IV–VI are the deferred interactive service vertical slice, visual presentation and product-quality delivery after dual Chat-first approval; retain a strategic-specific map/staff/decision workspace, not narrative UI. Phase VII Grand Tactical is optional, P4 lowest priority, under the master gate and explicit author authorization. The existing ordered closure table below remains operative within these phases; all older checkpoints are historical evidence. Scope additions require demonstrated material defects, named exit requirements or explicit author direction.

**Phase II re-scan (author-approved 2026-11-30):** Existing mechanical full-horizon Great War rehearsals and Conflagration structural references suffice for Phase II strategic preparation. No additional strategic implementation package or campaign was authorized at that review; see the controlling correction above. Continue independently into Phase III actual model play and author-led UAT when resumed; fix only observed material defects or blockers. Historical source approval and the pinned Conflagration byte-transfer blocker remain separate; neither is represented as resolved. All legacy NEXT/WIP headings below the controlling closure table are historical evidence, not active work. No change to dual independent approval gate, strategic matrix identity or Grand Tactical deferral.

**Later-phase safeguards (author-approved 2026-11-30):** Adopt the shared [master contract](../PLAN.md#game-system-integrity-misuse-safeguards-and-ip-author-approved-2026-11-30) at existing Phase III qualification and Phase IV/VI service gates. Preserve reviewed native/derived strategic matrix authority; player custom orders are intents, not rules or privileged commands. Test attempted redirection, prompt override, state/rules substitution and private faction information extraction alongside benign custom orders; rejected requests preserve state. No separate strategic generator or Phase II implementation expansion; retain existing Great War/Conflagration scope.

**Experimental sufficiency clarification (2026-11-28):** The master plan now explicitly limits current narrative experiments to native DXD Fear! and Sarna Len. This does not narrow or expand the strategic track: retain the existing Great War and SH44SER strategic scope and ordered closure gates. Implement only material experimental needs and defect corrections, not comprehensive native-system or campaign coverage. Record actual observations, counterexamples and recommendations for future full AGE in existing checkpoints; no automatic upstream adoption. No new cross-scale integration requirement, production-service architecture or additional campaign qualification is implied.

Author direction: implement an internally consistent management simulation, not the native Great War tabletop engine. Use the native design selectively to establish meaningful positions, constraints, costs, benefits and downstream consequences. Generalize useful structures across campaigns, not scenario-specific quantities or a universal ruleset. Finish the first Great War scenario and stop feature expansion for this cycle.

**Feature closure / UAT handoff:** PR #354 merged; Tests run 46209147673
and Chat runtime bundle run 46209147661 both completed successfully. This
establishes the repaired terminal reporting baseline, not author acceptance.
Feature expansion is suspended except for the controlling Phase III correction above; only demonstrated defects or material UAT blockers warrant other changes. Preserve the existing master scope and gates.

| Priority / status | Deliverable and exit criterion |
|---|---|
| DONE (mechanical, #317 and earlier) | Historical date support, eight-quarter boundary, reserve and stock accounting, aggregated matrix contributions, actor-local decision support, private session routing, checkpoint/resume and terminal outcome. |
| DONE (implementation, #325–#330, #335, #339) | Staff briefing, reviewed compound and novel orders, independent faction packages, exact referee confirmation and conversational turn cycle. Live experiential acceptance remains pending. |
| DONE (implementation, #336) | Bounded actor-local inference context and exact historical recall. Scripted packet-size and replay measurements completed in private qualification; model replacement and fresh-conversation experiential resumption remain unqualified. |
| DONE (private draft delivery, #346) | Minimum Great War opening delivered outside public Git; five actors, two selectable perspectives and eight quarters. Unreviewed historical rehearsal; not canonical compilation. |
| DONE (implementation, #343) | Distributed divine agency and indirect political influence contract; separate regional presence, affiliation, influence and independently authorized policy. Preserve resource ownership and simultaneous opening-snapshot eligibility. |
| DONE (scripted qualification, #347, #351) | Local full-horizon comparison, objective-distance heuristic, saturation diagnostics and checkpoint verification. Private results are mechanical evidence, not independent LLM competence or historical approval. |
| DONE (implementation and CI, #353, #354) | Terminal actor-scoped campaign debrief and ledger parsing repair; no new victory score, causal attribution or gameplay mechanics. |
| P0 UAT | Execute contrasting eight-quarter campaigns with actual independent model decisions through existing Chat-first and loopback/local interfaces. Evaluate personality-driven adaptation, indirect influence versus independent mortal authority, feasible custom orders, costs, opposition, partial results and uncertainty. |
| P0 UAT | Verify opening/turn/terminal reporting, actual confirmation and stopping behavior, scoped recall in a fresh context, and checkpoint recovery. Use the handoff procedure in strategic/docs/strategic-chat-play-qualification.md. |
| P1 conditional | Recalibrate private historical assumptions, friction, objectives and presentation only in response to observed gameplay defects or author direction. Preserve the baseline and distinguish reviewed historical evidence from illustrative changes. |
| GATE — pending author UAT | Obtain explicit experiential acceptance before closing the strategic track. CI and scripted runs do not satisfy this gate. No additional generic framework, launcher or campaign expansion without a demonstrated need. |
| DONE (mechanical) | Conflagration seven drafts / 25 perspectives and separate Production Accord one episode / four perspectives; integrated continuation, decision support and private staging. Preserve compatibility as a second structural reference, not a new campaign development task. |
| BLOCKED (separate) | Actual pinned Conflagration canonical compilation: connector-to-runtime source-byte handoff unavailable. Private review packet, author approval and reviewed distribution remain outstanding; Hexaday catalog-only. |
| DEFERRED | Wider Twilight Wars, variable-duration cross-scenario continuation, detailed native tabletop reproduction, full demographic/economic/combat models, and other new campaigns. No expansion to prove generality alone. |
| Phases IV–VI / P3 DEFERRED | Interactive service and product-quality delivery under unchanged master gate. |
| Phase VII / P4 DEFERRED — lowest | Grand Tactical follows [PLAN_GRAND.md](../PLAN_GRAND.md) and the mandatory dual independent UAT gate in PLAN.md. No cross-scale work in this cycle. AGE Enterprise remains out of scope. |


## Strategic matrix experience contract — author approved 2026-11-28

The strategic engine is a time-skip command and management exercise, not
personal roleplay. Player agency is the faction or office; decisions concern
its objectives, resources, authority, position and independent counterparts.
Consequences follow plausibility and recorded causality, never drama or
player convenience. No character encounters, emotional vectors, scripted
dramatic arcs, scene progression, forced escalation or cross-scale play.
Narrative wording is a reporting aid only. The author-supplied three earlier
ClaudeAI configurations remain experiential references; the subsequently
approved [Northern Line comparison](#northern-line--comparative-experience-experiment-author-approved)
adds a short external control, not a production target. Apply the controlling
[mechanical opacity principle](#mechanical-opacity--author-approved) to AGE
player-facing briefings, not to frozen external controls.

### Turn presentation and stopping rule

Opening: dated strategic situation, position, immediate pressures and scoped
intelligence, then options and state summary. Subsequent turns present:

1. Player results — what executed, succeeded, partly succeeded or failed,
   actual costs and consequences, and counterpart perceptions only as known.
2. Opponent and third-party activity — independent developments filtered
   through actor-local intelligence, never reveal hidden orders or motives.
3. Assessment — result (relative gains/losses), why, cost and main danger.
4. Options — five numbered strategic domains, two genuinely distinct A/B
   suggestions per domain where supported, optional sixth communication,
   and explicit invitation to submit custom orders instead of or alongside
   suggestions. If no two credible alternatives exist, disclose the constraint
   rather than fabricate a choice. Do not force an order in every domain.

Then give a compact actor-visible state summary (turn/date, escalation if
modeled, posture, capabilities/assets, opponent picture, third-party stance,
resources, open threads). End nonterminal briefings with “Your orders.” and
stop. Never choose for the player, skip a turn or advance without confirmed
orders or deliberate waiting. Clarify material ambiguity before commitment.
Use concise professional staff register, approximately 400–800 words as a
presentation target rather than a mandatory padding quota. Terminal briefings
give verdict and debrief instead of inviting further orders.

Domains are setting-configurable labels: warfare/security; intelligence/
reconnaissance; diplomacy/alliances; political/institutional influence;
economy/logistics/long-term undertakings. Communication is optional and
requires explicit audience and authority. These labels are not five new
mechanics or a mandatory number of tracked properties. Great War retains
eight quarterly intervals, independent of Critical Decision pacing targets.
The reporting sequence does not imply that opponents see the player's
unrevealed current orders or that sequential debit priority changes.

### Judgment and authority

Catalog actions are reliable affordances, not the limit of strategic
imagination. Accept custom intentions and reasons; distinguish supported
operations, conditional prerequisites, unresolved proposals and bounded
referee judgments. A novel intention is not permission for arbitrary state
mutation. Any material ruling needs explicit actor authority, feasible
costs, constraints, timing, opposition, bounded effects and recorded
rationale; validate through existing owning mechanisms and bind to the
current session revision. No fabricated probability, invented consent,
hidden-state disclosure, or unreviewed automatic mutation. Judgment may be
qualitative and need not use dice. Persist the accepted ruling and actual
outcome so replay does not call the LLM again. Distinguish partial
execution, successful contribution with opposed net outcome, and actual
failure. Do not enforce friction or failure simply for entertainment.

Difficulty, realism, fog of war and campaign length are separate authoring/
configuration concerns. Do not introduce a new settings framework unless
a concrete gameplay gap requires it. Difficulty changes credible opposing
policy, not accounting truth; realism constrains plausibility; fog controls
observable information, not referee truth; length governs pacing/horizon
as configured. Preserve existing independent Critical Decision targets.

### Acceptance checklist

- Player receives scoped, dated staff reports, materially distinct options,
  communication and genuine custom-order agency; no unsupported promise.
- A novel order is assessed on merits with visible rationale and validated
  effects or an explicit unresolved limitation; no automatic execution.
- Opposition acts independently, responds to legitimately observed patterns,
  and can pursue interests contrary to the player's without artificial drama.
- Collection can change information quality; uncertainty and hidden state
  remain protected across reporting, exchanges and saved sessions.
- At least one credible partial outcome and one consequential cost/tradeoff
  are demonstrated; quiet intervals and restraint remain legitimate.
- Escalation and consultation matter only when supported by actual conditions
  and recorded faction decisions; no forced historical ending.
- The full private checkpoint (not the player-visible summary) is the
  authoritative resume artifact; replay reproduces accepted rulings and
  outcomes without re-inference.
- Final debrief explains actual achievements, setbacks, costs and unresolved
  consequences against actor objectives. Compare at least two distinct
  strategies from the same opening. CI is necessary, not author UAT.

## Low-friction strategic UX and persistent context — author approved 2026-11-28

WarGameLLM is a usability comparison reference: select a scenario, configure
a perspective, deploy, play, resume. Its prompt-maintained state and periodic
meta are not AGE implementation targets. AGE should match the ease of entry
without making a generated STATE block, conversational compaction or provider
memory the authority for campaign continuity. Do not claim comparative token
or adjudication performance without measurements.

### Player-facing interaction

- Present compact scenario title, dated setting, eligible perspectives,
  immediate position and persistent key dynamics. Distinguish approved playable
  configurations from drafts. Key dynamics are authoring guidance; track them
  numerically only when they change consequential decisions.
- Offer a scenario-appropriate default configuration. Difficulty changes
  credible faction policy, realism changes plausibility judgment within canon,
  and fog changes information access; none changes accounting truth by fiat.
  Keep consequential decision pacing separate from simulation intervals.
  Preserve Great War's eight quarterly intervals.
- Default to combined staff recommendations and free-form orders. Accept
  explicit player commitments without redundant confirmations when their exact
  meaning is already established; clarify material ambiguity, changes to intent,
  or new referee rulings before commitment. Never advance without authorized
  orders or deliberate waiting. Keep internal review and revision checks.
- Resume using an authorized verified checkpoint and a concise actor-local
  briefing, not a pasted reconstruction of prior conversation. Expose meaningful
  error/recovery guidance; keep private checkpoint data out of player reports.
- Prefer one conversational cycle and existing CLI/Chat adapters. Defer a
  browser interface until the actual game loop is qualified.

### Strategic information and context

Apply the shared persistence contract in PLAN.md. Separate the authoritative
current position from the historical order/ruling ledger and from ephemeral
inference inputs. Preserve material intent, adjudication rationale, actual
outcomes and provenance in existing records where needed; do not store a
second simulation state. Keep faction identity, doctrine, durable objectives,
authority and obligations distinct from adaptable plans and dated intelligence.
Recall earlier decisions or precedents only within authorized actor scope;
the referee may use broader authorized information for validation without
leaking it into independent faction deliberation or the player brief.

Audit current referee/faction exchanges and observation projections for
unbounded historical arrays before adding retrieval infrastructure. Use
bounded routine recent history plus active commitments and targeted older
recall. Preserve the full authoritative ledger; increase context for a
necessary exceptional ruling rather than silently omit required evidence.
No mandatory numerical token cap or complete transcript retention. Report
packet size in bytes/characters and actual model tokens where available,
alongside checkpoint/replay timings and the scenario/engine/model identifiers.
Compare opening, intermediate and terminal measurements. A short campaign
does not prove asymptotic scaling; longer campaigns remain an architectural
objective, not a release blocker. Optimize only demonstrated bottlenecks.

Acceptance supplements the staff-exercise checklist: complete a normal
conversation without requiring the player to manipulate JSON; resume in a
fresh context from the same verified state; retrieve an older consequential
fact absent from the routine packet; retain goal/commitment continuity while
allowing reasoned adaptation; reproduce outcomes without re-inference; and
verify that bounded projections never reveal hidden records. Distinguish
mechanical qualification, live model behavior and author UAT. Keep this
cycle bounded to the first Great War scenario and compatibility regressions.

## Selective worldbuilding and faction construction

Author direction (2026-11-28): generalize the mechanics, specialize the scenario and selectively retrieve the lore. The setting corpus supplies broad geographical, demographic, political, cultural, technological and metaphysical context, not a mandatory simulation inventory. Extract only decision-relevant facts and use source-backed contextual detail as needed. A faction's identity, goals, needs, wants, capabilities, resources, position, relationships, constraints, knowledge and commitments inform its strategy; these are authoring concerns, not required new runtime fields. Reuse existing actor objectives, motivation, priorities, visibility, authored actions and accounts. Track a need or want mechanically only when it changes a meaningful decision or consequence. Do not infer knowledge or authority merely from identity or patronage.

The Great War opening remains the next scenario deliverable. Select a small set of historically supported regions, population centers, corridors and independent actors. Avoid wholesale workbook ingestion, detailed historical reconstruction or geographical tooling as prerequisites. Pinned source references and assumptions are staged privately; unresolved details stay unresolved unless needed for gameplay. Existing Conflagration and synthetic fixtures remain compatibility checks, not new development campaigns.

## Minimal reusable strategic management model

The reusable unit is a faction's position at a decision epoch, not a fixed set of Great War statistics. Each scenario selects the entities, properties, intervals, permitted operations and outcomes that matter to its decisions. Reuse stable IDs, scalar properties, actor visibility, accounts, action catalogs, agreements, events and the existing checkpoint/ledger. The following is a semantic authoring contract, not a new JSON schema or promise that every mechanic already composes.

| Concern | Reusable structure | Great War interpretation | Other campaign interpretation |
|---|---|---|---|
| Participants and authority | Actor identity, goals, priorities, owned accounts, permitted operations, explicit consent | Deity and independent mortal institutions | Administrative offices, reconstruction agencies, governments |
| Position | Relevant entities/regions and scoped properties for presence, access, reach, control, readiness | Regional divine presence and mortal position | Service area, transport network, facility access |
| Properties | Named typed/quantified conditions, unit or scale, bounds where supported, source/assumption, owner and visibility | Domain capability, legitimacy, demographic capacity, security | Infrastructure capacity, public confidence, service coverage |
| Stocks and flows | Explicit account ownership, unit, opening balance, authorized debits/credits, transfer, recovery and interval flows | Divine reserves, mortal support or other distinct units | Funds, supplies, labor capacity where actually allocatable |
| Commitments | Lifecycle, actual authority, resource reservation or due obligation, consent, expiry and fulfillment | Promised assistance, access or sustained divine intervention | Allocation agreement, inspection permission, project support |
| Interventions | Eligible actor, target, prerequisites, costs, authored possible contributions, opposition, resolution and persistent effects | Protect a region, support a polity, secure access | Restore a facility, protect a supply route, negotiate cooperation |
| Triggers and events | Typed conditions, timing, eligibility, authorized effects, idempotence, visibility and recorded cause | Shortage, institutional fracture, contested access | Service outage, delayed delivery, institutional withdrawal |
| Time and intelligence | Explicit interval, deadlines, report delays, source and current/stale/unknown status | Quarterly opening; later campaigns may use different intervals | Days or weeks of reconstruction |
| Outcome | Goal evaluation, observed changes, realized costs and causal records | Achievements, losses and continuing obligations | Recovery objectives and institutional viability |

Property categories are illustrative, not mandatory fields. A value is either an allocatable resource, a capacity/limit, a condition, a relationship, a permission or a derived view as appropriate; avoid treating every rating as currency. Keep units explicit and comparable only where conversion is justified. Unknown is not zero. Derive summaries from authoritative state; do not store a second balance or parallel relationship record merely for presentation. A positional rating is not automatically legal authority, physical access or ownership.

For each new scenario, start with two or more consequential dilemmas and work backward to the minimal required state. For each material effect identify the existing owning mechanism, who may authorize it, prerequisites, cost, timing, benefit, opposition, bounds and actual consequences. Where a mechanism is missing, document a concrete failing use case before introducing the smallest extension. Do not create a generic ontology, universal effect language, mandatory property catalog, scheduler rewrite, or generalized simulator. Compatibility with existing Conflagration and synthetic matrix fixtures is the first reuse check; no new campaign is required.

## Great War experience refinement

Choices Matter arises from scarcity, competing objectives, uncertain intelligence,
independent opposition and actual strategic consequences. See [Great War
experience design](docs/great-war-experience.md). The actor-local brief derives
opening affordability, isolated contributions, prerequisites and observed
consequences, not predicted opponent behavior. The staff-exercise contract
above supersedes earlier dramatic phase guidance; no scripted escalation or
narrative pacing. Demonstrate actual strategic agency through the private
opening, then repair concrete gaps rather than expanding the engine in isolation.

## Closure and stabilization gate

Finish the Great War eight-quarter scenario, qualify its runtime and delivery, then stop strategic feature development for this cycle. Earlier historical-date and narrative regressions were cleared: both Tests and Chat runtime bundle passed on main revision 17828c7040091b3e8693ca43ea2148a2eea566ea. This establishes mechanical baseline only; historical configuration and experiential qualification remain open; the matrix session adapter is mechanically verified. Both Tests and Chat runtime bundle passed on main revision 33f4043a59bc712803359a4d3ddaec69b3dcb2c8, including the merged conditional development work. Recheck affected workflows after implementation. Do not claim historical gameplay approval from CI.

## Repository ownership correction

Author directive: all AGE development, including historical scenario configurations, must remain within AGE. Great War, Sarna Len and SH44SER vaults are strictly read-only dependencies; no AGE changes or PRs in those repositories. The mistakenly staged dependency-repository draft is superseded and must not be merged. Historical drafts and snapshots belong in AGE's ignored private workspace or external AGE-owned private storage. The public synthetic quarterly fixture exercises the same mechanics without canonical identities. See [quarterly rehearsal workflow](../docs/quarterly-matrix-rehearsal.md). Signed historical-model dates are merged (#303); remaining elapsed-date call sites corrected in stabilization PR; private compilation and calibration remain open. Runtime accepts explicit private scenario files directly; historical compilation, local staging and gameplay qualification remain pending. Signed dates preserve year zero; abstract quarter labels must come from the historical boundary, not elapsed Gregorian days.

## Approved campaign and Turn architecture

- Campaign: Twilight Wars, c.1555–1199 BCE; first playable scenario Great War, 1524–1523 BCE. Eight quarterly simulation Turns, not eight mandatory Critical Decisions. Preserve shared 6/12/24 decision targets independently.
- Each Turn: dated world situation and scoped intelligence; resource assessment; independent Deity intentions and allocations; interaction/negotiation and mortal opposition; matrix adjudication; validated effects and resource accounting; advance the quarter and resolve due commitments/flows. Simultaneous intentions do not imply simultaneous unrestricted spending: resolve competing claims against shared state using explicit ordering/conflict policy.
- Players represent historically appropriate Deities, not Nations. Mortal rulers, institutions and populations have autonomous interests. Do not infer authority from local Prominence.
- Use existing strategic engine, not a new general tabletop engine. Native continuous Event/Time! rules remain relevant to the experimental fixture and selected semantic constraints, not the approved quarterly matrix cadence.
- Resource presentation: concise actor-local balances, commitments, bottlenecks, access, uncertainty and actionable tradeoffs. Population, geography, knowledge and legitimacy are not automatically spendable currencies. LLM proposes effects; engine validates and records authorized changes with sources/sinks where applicable. Avoid exhaustive economic simulation.
- Source policy: read-only pinned vaults; runner owns scenario configuration, not canon. Historical records distinguish FIXED, WORKING and OPEN; current map is 286 CE. Keep restricted source content out of public Git and CI. Reuse authorized acquisition path; if blocked, label missing evidence and do not invent source-derived values.
- Preserve prior rehearsal and Conflagration compatibility, deterministic replay, portable JSON, contextual recall, information scope, Chat-first gate and independent narrative roadmap.

Relevant source entry points: [Great War history](https://github.com/robert-kurcina/vault-great-war/blob/main/history/README.md), [historical dynamics](https://github.com/robert-kurcina/vault-great-war/blob/main/history/HISTORICAL_DYNAMICS.md), [event index](https://github.com/robert-kurcina/vault-great-war/blob/main/history/events/EVENT_INDEX.md), [scenario configuration](https://github.com/robert-kurcina/vault-great-war/blob/main/scenarios/README.md), [PR architecture](https://github.com/robert-kurcina/vault-great-war/blob/main/deities/PROMINENCE_LIMIT_RECOVERY.md). Pin exact revisions for implementation; these links are navigation, not a compiled source inventory.

## Geographic and demographic source extension — 2026-11-28

Author direction: use Sarna Len workbooks and structured geography as
read-only inputs for the historical Great War opening. Inventory confirmed
at pinned Sarna Len revision `fe2d4bcf16f1c127efd92ace8642f1cdd9c739e6`.
Great War historical workbook and balance workbook are at the previously
pinned Great War revision; their exact contents and applicability must be
checked before use. These are navigation references, not a claim of newly
verified cell values.

| Source path (relative to owning vault) | Candidate use and qualification |
|---|---|
| Sarna Len: `_toponym-renaming/Naming.SarnaLen.xlsx` | Active authoritative naming workbook, per source ownership README. Verify date/name status; do not reuse proposed or later names as early canon. |
| Sarna Len: `_source-material/calculations-and-tables.xlsx` | Candidate quantitative reference; inspect sheets selectively before attributing any formula or historical value. |
| Sarna Len: `_source-material/Lineages.SarnaLen.xlsx` | Candidate lineage reference; confirm contents and relevant dates before assigning identities. |
| Sarna Len: `_toponym-renaming/02_geography/sondgara-{land-water-topology,hydrology-topology,relief-features,biome-features}-v1.json` | Stable physical-feature IDs, land/water, rivers, passes and biomes. README inspected; detailed joins pending. Derived physical context only; historical continuity requires review. |
| Sarna Len: `_generated_map/data/canonical/grid/sondgara-dayhex-grid-v1.json` | Candidate spatial reference, not a mandate for hex-level gameplay. |
| Sarna Len: `_generated_map/data/canonical/settlements/sondgara-major-settlement-spatial-registry-v2.json`, `_generated_map/data/canonical/population/sondgara-settlement-network-v2.json` | Later settlement identity and spatial references; historical existence, names and occupancy require dated evidence. |
| Sarna Len: `_generated_map/data/canonical/transport/sondgara-road-classification-v2.json` | Inspected road categories and infrastructure semantics; current network and engineering do not establish ancient roads. |
| Sarna Len: `_generated_map/data/derived/navigation/seasonal/` | Candidate seasonal route models; verify applicable vessels, route availability and climate assumptions. |
| Sarna Len: `_generated_map/data/canonical/population/sondgara-population-reconciliation-v4.json`, `_generated_map/data/canonical/sondgara-canonical-map-summary-v3.json` | Inspected; explicitly epoch 286 CE. Use as later reference and accounting example, never as historical opening totals. |
| Great War: `history/Sondgaran_Historical_Model.xlsx` | Primary candidate for dated historical quantitative state; prior selected-cell audit retained below. |
| Great War: `testing/Great_War_Balance_Model.xlsx` | Candidate native game-design cost/benefit and balance reference; workbook located, not yet inspected here. P0 copy has identical blob SHA at inventoried head; use one source, not both. |

Opening extraction order: (1) identify dated actors and candidate locations
from Great War history; (2) match physical IDs using Sarna Len topology and
naming evidence; (3) establish only supported historical regional links,
access and productive capacity; (4) map these to existing bounded matrix
properties, prerequisites and accounts; (5) record unresolved joins and
reviewable numerical assumptions privately. No comprehensive map import,
workbook engine, new map database, automatic backward projection or duplicate
canonical ownership. Use native design only for meaningful strategic
relationships. Historical source-byte handoff and cell-level inspection
remain separate from verified source inventory.

## Historical source acquisition checkpoint

Read-only source inventory pinned to Great War revision `da7e1140e92d5450fd82393acc2a15a3ff36a037` and Sarna Len revision `fe2d4bcf16f1c127efd92ace8642f1cdd9c739e6`. The public runner must not reproduce restricted historical evidence, including hidden identities, relationships, source-derived starting rosters or private author commentary. The following is a navigation and readiness ledger only.

| Evidence group | Status | Next step |
|---|---|---|
| Great War historical index and conventions | Read at pinned file blobs; exact repository revision located | reconcile source index with manuscript dates |
| Great War deity records | Selected chronology records read at pinned revision | finish era eligibility, distinguish independent entities from persistent combinations and avoid duplicate actor identities |
| Sarna Len master GM chapter | Read at pinned revision, blob `fd363f5ab6b18cc6169443ad7d669b22e907ed10` | resolve period-specific actors and institutions with dated records |
| Sarna Len chronological and polity guidance | Selected indexes read at pinned revision | reconcile era-specific relationships and distinguish political autonomy from patronage |
| Historical workbook | Decoded XLSX XML and shared strings from pinned blob `66eeb3f6c8cc57a7100f08ccd7ee7c91e3785b10`; 24 worksheets identified, selected rows across 11 sheets inspected | reconcile remaining relevant rows and explicitly separate comparison baseline from opening estimates |
| Complete manuscript | Exact blob identified; selected master chapter read, not entire manuscript | consult relevant sections, not assume complete coverage |
| Historical geography | Modern map cannot establish opening political state | acquire dated geographic evidence and mark uncertain borders explicitly |

The reviewed material narrows possible participants but does not establish complete dated Domain ratings, opening resource balances, or a fully authorized roster. Do not replace unknowns with the present-day identity sheets. Later historical events must not be enforced as inevitable simulation outcomes. Continue private source reconciliation before promoting the scenario. No new generic engine mechanics in this increment.

## Private quarterly opening delivery checkpoint

A private, self-contained historical rehearsal draft has been prepared outside
the public repository. It contains two perspective-specific scenario specs with
identical opening conditions and different player/model routing, five independent
actors, 29 accounted interventions, eight 90-day model quarters, distinct
regional presence, affiliation, institutional pressure and independently enacted
civic patronage. The private inventory and assumptions ledger accompany the
downloadable archive; they are not committed to public Git. The source vaults
remain read-only.

The archive was checked for JSON structure, actor routing, accounted intervention
coverage, visible effect/requirement keys and ZIP integrity. The runtime was not
available in the artifact creation environment; no actual loader execution,
replay, live inference or historical approval is claimed. Dated regional
geography, native capability calibration and the exact historical opening
remain unresolved. No canonical source compilation is implied.

Next: execute both private opening configurations using the existing rehearsal
loader; qualify opposing strategies, scoped observations, indirect pressure
versus independent policy, and replay across eight quarters. Check whether
unopposed positive contributions saturate too quickly before adding friction.
Do not add generic mechanics or publish the private draft.

## Historical workbook reconciliation checkpoint

The pinned workbook can now be read directly through encoded source retrieval and ZIP/XML decoding within the authorized connector context, without committing source bytes to the public runner. Selected worksheet cells and cached values were inspected; formulas were not recalculated. This is source review, not a new import pipeline.

- Parameters and Events agree with the approved scenario boundary; the earlier comparison baseline is not the opening year.
- The historical comparison worksheet supplies working settlement populations and forms, with differentiated confidence. Preserve the source epoch and confidence, and do not infer continuous settlement identity, intervening growth, or exact 1524 BCE population without evidence.
- Deity Summary contains current profiles and unresolved historical entries. Its numeric values are not default Great War Domain ratings or PR capacity. Reconcile each eligible actor against dated chronology; do not double-count persistent combinations.
- Map Snapshots prohibits back-projection of contemporary density, settlements and divine distributions. Deity Presence includes undated transitions; Maritime Networks and Settlement Regimes also contain incomplete chronological bounds. Geography, routes and political access need individually dated support.
- Institutional Conflict and Patronage Dynamics support independent mortal incentives. Do not equate religious patronage with political control, population with a currency balance, or later restrictions with operative law at the scenario opening.
- Open Items explicitly retains unresolved era properties and chronology. No synthetic numerical assumptions are promoted to canonical status.

**Next deliverable:** a private, minimal opening configuration with a dated evidence ledger, separate actor eligibility and actual participation, explicit uncertainty for resource calibration, and a narrow set of competing objectives. Public engine receives only approved distribution-safe configuration or synthetic tests. No further accounting or generic adjudication additions unless the configuration exposes a concrete blocker. The complete source-derived opening roster and historical map remain unverified.

## Great War historical boundary — implementation checkpoint

The initial mechanical boundary is `strategic/scenarios/great-war-quarterly-boundary.json`, validated by `age_runtime/core/historical_boundary.py`. It deliberately **does not** create a playable scenario. This validates exactly eight Q1–Q4 quarters across signed historical-model years -1524 and -1523. The calendar is the author-approved Chat-first strategic **matrix** rehearsal, not a revision of `vault-great-war`'s native continuous Event/Time! rule system. No automatic quarterly PR recovery or annual Nation phases are inferred.

The pinned **source blob SHA** ledger covers `history/README.md`, `history/events/EVENT_INDEX.md`, `history/MODEL_CONVENTIONS.md`, `history/HISTORICAL_DYNAMICS.md`, `scenarios/README.md` and `deities/PROMINENCE_LIMIT_RECOVERY.md`. Exact *repository commit* pin for the complete manuscript/workbook/map snapshot remains unverified; blob pins establish the read files only. The event index calls 1524–1523 BCE a **WORKING-DESIGN** scenario span; c.1555 BCE is a distinct broader Twilight opening; the map is a **286 CE** reference, not a historical Great War placement. Deity Prominence and national territory must both be reconstructed by date.

Native resources remain separate: mapped PL is not PR, and national RP is not inherently transferable divine capacity. Quantitative PR maximum, Time! recovery and icon costs are WIP in the source, and the matrix rehearsal has **no** authorized substitute values. Source-backed opening actors, dated Domains/Prominence, independent mortal polities, geography, initial resource balances and distinct objectives are explicitly unresolved. This gate prevents these unknowns from being disguised as playable canon.

**Remaining source work:** read the historical workbook, full dated deity records, map authority and Sarna Len manuscript at pinned revisions; separate dated historical facts from modern interpretation; author or label any scenario-specific synthetic assumptions. Then wire the validated boundary into the existing strategic scenario loader and runner with a genuinely atomic shared-state allocation policy, rather than adding a parallel ledger. The historical boundary alone does not qualify gameplay. Tests for the boundary execute in ordinary unittest discovery; overall CI outcome remains to be verified.

## Accounted strategic matrix checkpoint

Opt-in matrix properties have authored integer bounds and are disjoint from protected reserve/stock keys and external event writers. Only successfully fulfilled resource orders contribute authored changes. Independent actors may reinforce or oppose a property; contributions aggregate before bounds are applied, avoiding order-dependent saturation. Requests record their contribution, not a guarantee of net success. Actor-local briefs disclose only own options and observed properties. No LLM-supplied deltas, universal influence rating, or canonical resource conversion.

Six synthetic integration tests cover a Deity intervention and independent model-controlled mortal council response, unaffordable orders, opposing effects, bounds, scoped information, replay and divergent eight-turn outcomes. This is a mechanical fixture, not a historical Great War scenario or experiential qualification. The additive net-effect convention is provisional; conditional consent, asymmetric non-additive outcomes, negotiation and genuine historical opening state remain outstanding. No further generic mechanics should be added without a concrete scenario need; prioritize historical sources and a minimal playable configuration.

## Mortal stock implementation checkpoint

Opt-in stock accounts use distinct owned integer state keys, explicit units and authored expenditure/transfer actions. Same-unit transfers conserve inventory; gross debits use opening balances, not incoming transfers or new production. Dated production and bounded losses use existing ledger entries, with explicit authored basis. At the boundary, orders resolve first, losses second and production last. This order is a provisional matrix convention, not historical calibration. Stock and reserve accounts can coexist with disjoint keys and a partitioned action catalog. Existing legacy fulfillment mechanisms remain isolated.

Seven synthetic integration tests cover conservation, conflicts, production/loss, ownership, visibility, model parity and reserve coexistence. No canonical RP numbers, resource conversions, or historical roster are inferred. Next prioritize dated source acquisition and a minimal integrated scenario with autonomous mortal institutions and actual resource-dependent consequences. Resource spending currently records expenditure only; no automatic project effects. Negotiated access and transfer consent, capacity limits for physical stock, and historical continuation remain outstanding.

## Bounded reserve implementation checkpoint

The opt-in `reserve_accounts` / `reserve_actions` scenario fields now use the existing strategic `values`, request history, ledger and deterministic replay. Each fixed-capacity account has an owner, available and depleted keys, and explicit commitment slots. The sum of those quantities equals capacity; reserve, release, consume and spend are separate operations. Recovery is explicitly authored per full interval and applies only to opening depletion, not new expenditure. No native PR calibration, PL conversion, mortal RP or dynamic capacity is implied.

The initial simultaneous policy rejects all eligible gross debits for an oversubscribed account and all competing operations on the same commitment. Releases and recovery cannot finance the same batch. This conservative rehearsal policy is an implementation choice, not canonical adjudication; revisit when a concrete scenario demands ranked or negotiated allocations. Requests use the same actor authorization and model-choice path; account summaries and pending-allocation warnings are owner-local. Other fulfillment writers are deliberately excluded from this opt-in slice until their interaction contracts are established. Existing scenarios are unaffected by design, subject to CI.

Nine synthetic regression tests exercise lifecycle, conservation, conflicts, authorization, recovery, replay, scoped brief and model-choice parity. Historical roster/workbook/manuscript reconstruction remains open; the historical search for 1524 returned no indexed results and does not establish absence of source records. Do not publish a playable historical scenario yet.

## Resource accounting audit — initial code inspection

#273 failures share one malformed test fixture: seeded selection now yields an Experiment, and changing only event/tap retains duration on a Quiet Event. Replace the entire fixture card with the exact Quiet schema, preserving region/time. Do not weaken validation. Both prior runs reported one error in 419 tests; Python 3.10 was cancelled. New CI must pass.

Inspected current runner, actions, economy, events, continuity and decision_support paths (not a comprehensive writer or runtime audit).

| Capability | Existing implementation to reuse | Gap / adaptation for Great War |
|---|---|---|
| Stock ownership | actions.stock_owners, validate_transfers | Inferred from project sponsors and funding reserves; explicit independent resource accounts needed if scenario demands them. Visibility alone is not ownership. |
| Expenditure and transfer | economy.fulfill_capacity_action, actions.fulfill_transfer, settle_terms | Positive costs, insufficient-stock rejection, conserved transfers and aggregate gross-debit checks; no general units, cap or reservation contract. |
| Commitments | actions.resolve_agreements, negotiation permissions | Consent and due-date settlement exist, explicitly no balance reservation or forced debt. Distinguish consent from encumbrance and release from recovery. |
| Production/recovery/loss | runner.advance, events.resolve_dependent_events | Dated and conditional deltas exist; protected economic stocks exclude external writers. Need deliberate interval flow policy for PR/RP, not arbitrary event writes or automatic conversions. |
| Project capacity | economy.bottleneck, resolve_projects, permission_status | Reuse milestone and permission gates; 0–5 SH44SER axes and rating improvements are not automatically Sarna Len mechanics. |
| Conflict/order | actions.resolve_reviews, settle_terms | FIFO reviewed requests and authored settlement ordering; simultaneous intentions need explicit common-state conflict policy, not implicit first-mover privilege. |
| Player briefing | decision_support.decision_brief | Actor-local observed balances and shared-budget warnings exist; advisory only, not reservations. |
| Continuity | continuity.transfer_values | Verified completed source and approved mappings; assess full accounting group continuity and unit compatibility before historical carry. |
| Replay | runner.verify_checkpoint, ledger | Existing authoritative state and delta records; use same replay mechanism, not parallel resource database. |

Next inspect all writers/guards (including negotiation, observation, constraints, private continuity and event generator), then derive minimal resource contract from the dated historical scenario. Candidate invariant for bounded PR only: available + reserved + depleted = capacity, each nonnegative, reservation keyed to an actual commitment; release returns reserved capacity, spending creates depletion, recovery cannot restore reserved capacity. This is an accounting proposal, not native numerical calibration. Mortal stocks need source/sink and unit semantics instead of imposing PR identity on every resource. No new mechanics in this repair PR. Source reconstruction can proceed independently.

## Historical development record (superseded ordering)

## Current checkpoint — transition preparation

Implemented `private transition-preview INVENTORY SESSION TARGET [--selectors JSON]` for completed unreviewed single-perspective sessions. Reuses historical carry validation for explicitly selected actor-visible records, checks identical catalog revision, chronological gap, stable eligible actor and target spec; preview creates no session or registration. Tests use Mainlander Ingress to Early Reconstruction, with private record isolation and rejection of backward/incomplete transitions. CI pending. Next expose actual campaign progression and explicit reviewed continuation choices; no automatic carry or UAT gate.

## Current checkpoint — executable draft continuation

PR #244 merged and Tests 46084656813 / bundle 46084656928 passed. Add explicit digest-confirmed `continue-rehearsal` command using the existing historical memory derivation against a fresh target opening. Preserve qualification, target accounting, source session, actor-local records and inherited Opportunity Latitude. No reviewed promotion or inventory changes. Tests cover deterministic repeat, hidden memory, stale confirmation and subsequent turn. CI pending. Immediate-source records only; multi-hop historical retention and model-faction continuity are not yet implemented. Next: campaign progression options and selective multi-hop memory if warranted. UAT deferred.



## Shared consequential information — strategic adoption (P1)

Follow the [master shared contracts](../PLAN.md#shared-consequential-information-and-world-establishment). Initial regional drafts now cover seven postwar groups; prioritize emergent interaction over redundant regional fixtures. This sequence supersedes older strategic NEXT ordering where conflicting, while roster reconciliation, source compilation and reviewed registration continue independently.

| Order | Status | Vertical slice and exit evidence |
|---|---|---|
| S1 | DONE (mechanical; PR #154) | Material faction communications: inspect narrative v44–v46 claim/receipt pilots; preserve stable claim IDs, actual sender, authorized recipients, time, provenance, corrections and actor-local views. Demonstrate a report and contradictory follow-up without changing objective state. |
| S2 | DONE (mechanical; PR #167) | Proposition links, receipt and explicitly revised faction assessments; derive history from existing checkpoint records, distinguish objective facts, estimates, sincere errors and deceptive claims. Demonstrate different faction assessments without knowledge leakage or inferred player belief. |
| S3 | DONE (mechanical; PR #172) | Qualitative intentions and diplomatic relationship history derived from consequential communications and actual conduct, without universal trust ratings. |
| S4 | DONE (mechanical; PR #174) | Scoped Strategic Establishment adapted from narrative v47–v49: stable descriptive entity/fact IDs and guarded updates; no fabricated resources, evidence, authority or canon changes. |
| S5 | DONE (mechanical; PR #177) | Joint commitment/permission lifecycle: reuse existing bilateral negotiation, institutional consent and independent funding; competing terms, explicit authorized consent, fulfillment, expiry and refusal where supported. Distinguish claims of success from actual success. |
| S6 | DONE (mechanical; PR #179) | Information-driven eligible developments: review preserved Event Generator branch and existing conditional events against narrative clock/trigger contracts before integration; no blind merge or unrestricted effects. |
| S7 | DONE (mechanical; PR #181) | Scoped entity properties and cross-phase information/commitment continuity only where concrete episodes warrant it; explicit identity, dates, source and carry approval. |
| S8 | DONE (mechanical; PR #183, Tests 46051003666, bundle 46051003661) | Qualify emergent strategic choices through a grant/inspection negotiation slice: request, disputed report, verification, competing terms, authorized commitment and actual outcome. Test divergent outcomes, rejection atomicity, hidden information, replay and meaningful independent choices; author-led play remains deferred at request. |

Strategic owns faction authority, report latency, economic accounting, independent choices and diplomatic adjudication. Adopt narrative-tested common helpers only where compatible; do not import DXD character mechanics, scene-local presence assumptions, or character relationship scores. Track second-adopter status in PRs. Shared contracts are design direction, not implemented strategic epistemic features. Preserve existing CI and source compilation gates, portable JSON, private data ownership and read-only SH44SER.

## Institutional memory and contextual decision support (P1)

Follow [shared contextual recall](../PLAN.md#contextual-recall-and-decision-support). Treat player as a faction with institutional records and staff functions, not an individual required to memorize prior exchanges. Before consequential decisions surface relevant previous communications, dated reports, assessments, actual commitments, deadlines, decisions and explicitly stated intent, unresolved questions, dependencies and currently supported options. Distinguish an announced condition from an enforceable obligation; label stale evidence and unknowns. Warn of apparent reversals or opportunity costs without vetoing player agency or fabricating consequences. Staff voices are presentation facets, not new simulated agents.

First increment WIP: actor-scoped read-only memory query, counterpart filter and reminder index derived from existing observations. Include current reports, propositions, communications, proposals, agreements, deadlines, own decisions/requests and project results. Reference recent claims/decisions and unresolved assessments without claiming the index is exhaustive. LLM must retrieve older relevant records, not rely on recency. Current recorded decision intent is not necessarily a full rationale. No new state, time, RNG, pacing or database. Exact counterpart filtering covers communications and bilateral proposals; full recall retains other records. CI pending. NEXT: qualify private session recall/resumption and decision presentation; extend retrieval to future S3–S7 records as they become authoritative. Communication delivery latency remains pending; do not block this independent slice. Author-led experiential qualification remains deferred at request.

## Strategic design

The unit of play is the faction, not the individual person. Leaders, figureheads, constituent institutions and internal friction are qualitative context unless independently consequential; do not generate character sheets or simulate their members. The LLM represents faction interests and proposes decisions; the engine validates supported effects, authority, resources, timing and information boundaries. No unrecorded model state changes.

Use existing SH44SER simple native properties and descriptions, without requiring expansion of its corpus. The National Database is the 2044 baseline, not a 2003 snapshot. Use dated local history for earlier scenarios. Preserve units, ranges and unknowns; distinguish canonical facts, native derivations, reviewed scenario assumptions and runtime changes. Do not invent canonical values or convert GDP into available treasury funds.

Use native Economy Design where applicable: select only one to three relevant capacity axes per project Turn (0–5), compare Project Need (1–5), select the largest Shortfall, and resolve the supported consequence or applicable native Test. Track the bottleneck and meaningful progress, not every shipment or axis. Do not invent universal faction ratings, duplicate native logistics rules, or port character mechanics into faction play.

Source reference (pinned audit revision `2700b3939d13df4811f8b8565e753c6f8143a5e6`):
- [National Database](https://github.com/robert-kurcina/vault-sh44ser/blob/2700b3939d13df4811f8b8565e753c6f8143a5e6/04_Global_Order/02_Blocs_Regions/02_National_Database.md)
- [Economy Design Core](https://github.com/robert-kurcina/vault-sh44ser/blob/2700b3939d13df4811f8b8565e753c6f8143a5e6/12_Game_System/08_Advanced_Design/20_Economy_Design/02_Design_Core.md)
- [Logistics and Shipping](https://github.com/robert-kurcina/vault-sh44ser/blob/2700b3939d13df4811f8b8565e753c6f8143a5e6/12_Game_System/08_Advanced_Design/20_Economy_Design/12_Logistics_Shipping.md)

External standards are optional semantic references, not required schemas: W3C ORG/PROV, BPMN/DMN, stock-and-flow accounting, NIMS/SCOR, GeoJSON and SISO scenario guidance. Reuse useful conventions only; no compliance or new standards subsystem.

## Content dependency and ownership

Author-approved: `robert-kurcina/vault-sh44ser` is a versioned, read-only content dependency of `age-simwar-runner` for SH44SER scenarios. The engine consumes exact canonical revision/path references through its existing compiler. SH44SER has no reverse dependency on SimWar; scenario configuration, qualification and packaging are SimWar concerns. Follow the [master scenario configuration ownership](../PLAN.md#scenario-configuration-ownership--2026-11-27): runner owns minimal publication-approved configurations, tests and packaging across multiple systems; restricted inputs remain outside public Git history. No separate content repository, submodule, mandatory local clone, new service or canon restructuring.

## Dated technology and capability direction

Author-approved: historical technology fidelity is not a current Conflagration engine blocker. Use the [master historical constraint](../PLAN.md#historical-technology-and-capability-fidelity), dated national histories and [Timeline Integration Ledger](https://github.com/robert-kurcina/vault-sh44ser/blob/dda318e8d8f281c629a54bbd7513cb1362cd1578/11_Timelines/05_Timeline_Integration_Ledger.md). Existing capacity axes and scoped resources suffice for the early scenarios. Consider communications availability, accessible rather than nominal financial balances, salvage, operational infrastructure and dated institutional authority where consequential. No backward projection of 2044 assets or technology.

Later Reconstruction and post-Reconstruction scenarios increasingly require the native [GTL/JTL framework](https://github.com/robert-kurcina/vault-sh44ser/blob/dda318e8d8f281c629a54bbd7513cb1362cd1578/03_Technology/02_Core_Technology/01_Technology_Generations_Maturity/02_Technology_Jump_Tech.md): Native GTL describes ordinary domestic provision and reproduction; JTL is a signed domain offset, not an absolute rating or imported equipment; maturity, access, dependencies and CTL remain distinct. Use relevant domains only; no summed offsets, universal modifiers, invented national ratings or mandatory technology tree. Future technology-dependent decisions may use existing project, permission, information, commitment and event mechanisms. Dedicated mechanics DEFERRED until demonstrated need. Preserve current S1–S8 ordering and native source authority.

## Critical Decisions and simulation time

Author-approved target lengths: 6 (Short), 12 (Standard) or 24 (Extended) Critical Decisions per game (the strategic counterpart of narrative Spot-lights). The 20-decision target is REJECTED. Select the target at scenario setup. A Critical Decision is a consequential player commitment arising from dramatic strategic tension, whose resolution can materially alter the developing situation, faction interests, relationships, obligations, capabilities or future opportunities. Deliberate inaction may qualify. Routine resource expenditure is not inherently dramatic. A simulation Turn is an interval for adjudication, not inherently a Critical Decision. Reading briefings, inspecting maps, discussing alternatives, clarifying intent, executing already committed orders, mechanical resolution and autonomous faction decisions do not independently consume the player's budget.

DONE (mechanical, PR #102): implemented optional game length and replayable Critical Decision records within the existing request ledger. Private start supports --game-length; commit-decision binds to the current session revision and records a confirmed order or deliberate abstention. Counts are derived and actor-local; ordinary requests and model decisions do not increment them. Focused tests and CI passed (45881735000, 45881734972); experiential pacing qualification remains WIP. Use stable identity and explicit significance classification; avoid duplicate counts for follow-through. Keep the fictional clock, scenario deadlines and autonomous faction decisions independent. Do not invent pressure, force a decision, or terminate the game solely because the target is reached. Validate pacing in actual play before imposing further rules. Preserve existing fixed-interval mechanical fixtures; the Fiji 12-week test is not automatically a qualified 12-Critical-Decision game.

## NEXT — Conflagration faction configuration (P1; current strategic priority)

2026-11-27: S1–S8 mechanical qualification complete; independent LLM gameplay remains unqualified. Next integrate minimal scenario configurations using the master ownership policy. Existing draft archive development (v5–v7) must be inspected and publication scope checked before migration; preserve all unreviewed labels. Complete Mainlander Ingress and subsequent phase content before expanding generic mechanics. Exact pinned-source compilation and reviewed registration remain separate exit gates.

Author direction (2026-11-26): establish relevant national and institutional factions for each campaign phase, with dated phase-specific configurations. Prioritize content over generic engine expansion. This section supersedes earlier NEXT entries where they conflict; retain earlier checkpoints as development history.

### Verified campaign inventory

Source: [vault-sh44ser PR #979](https://github.com/robert-kurcina/vault-sh44ser/pull/979), current read-only inventory at `tools/simwar/private-campaigns/conflagration-inventory.json`. Eight groups, six registered illustrative scenarios in four groups. Presentation order is not chronological prerequisite order: periods overlap. The private Fallout coalition draft is not registered. Candidate national assignments below are proposals, not an approved roster; recover prior author-approved assignments and check dated national histories before finalizing.

| Group | Period | Registered scenarios | Candidate configuration focus (not approved roster) |
|---|---|---:|---|
| Hexaday | 2003 | 0 | Historical national/institutional context and civilian continuity; catalog-only, no operational strike simulation |
| Disaster Response | 2003 onward | 3 | Fiji and other surviving administrations; emergency services and relief |
| Fallout | 2003–2006 | 0 | Shanter, Fiji, Vanuatu; regional cooperation and survival |
| Mainlander Ingress / Invasion | 2003–2006 | 0 | Island administrations and refugee representative institutions; reception, relief and lawful claims |
| Early Reconstruction — RWF | Late 2003–2009 | 1 | RWF and surviving partner administrations; funding and reconstruction |
| Purge | Late 2008–2009 | 0 | Dated surviving administrations, Adherents and civilian institutions; protection, reconciliation and legal recovery |
| Agreement | 2009–2010 | 1 | Religious and national delegations and surviving administrations; diplomacy and consent |
| Reconstruction | 2010–2013+ | 1 | Dated successor nations and institutions; economic and service recovery |

### Configuration contract

- Stable faction identity where historically warranted; distinct successor entities when continuity is not established. Use dated names, governance, geography, leadership and relevant native properties from pinned SH44SER evidence. Do not back-project 2044 national metrics, institutional membership, technologies or borders. Unknown is not zero; do not fill gaps as canon.
- A phase/scenario configuration binds that identity to an effective date, known context, authority, motivation, asymmetric objectives, available resources, relevant project axes, legal actions, and visibility/report delays. Use qualitative context except for properties needed for adjudication. Reuse existing organization profiles, actor strategy, objectives, compiler and state. No universal national rating table, duplicated mutable stocks, or new mandatory schema.
- Keep three variation dimensions separate: historical phase (dated facts/conditions), player perspective (same scenario, eligible human faction; other factions independently modeled), hypothetical scenario variants (reviewed assumptions, e.g. resources or reporting latency, never overrides of canonical facts). Freeze compiled configuration and selected perspective before start. Do not duplicate an entire scenario per player perspective unless a real rule difference requires it.
- Outcome criteria are faction-specific and may overlap; avoid forced historical outcomes, universal alignment scores or mandatory zero-sum victory. Divergent exercise outcomes do not edit canon.
- Continuity within matching projects is mechanically qualified by PR #131 (Tests 45902970747, bundle 45902970730). Cross-phase transitions require explicit review of persistent identities, compatible units and causal relevance; do not blindly copy all stocks, projects, commitments or ratings into a new historical baseline.
- Place minimal publication-approved scenario configurations in the runner, with provenance and draft status preserved. Restricted source bytes and unapproved derived content stay in authorized staging. SH44SER remains read-only; do not migrate/delete vault files prematurely. The separate content repository approach is superseded.

### Ordered work and exit criteria

| Order | Priority/status | Deliverable | Exit evidence |
|---|---|---|---|
| 1 | P1 WIP (partial historical audit) | Recover prior approved nation/faction roster and reconcile all eight groups against pinned histories; mark candidate, approved, excluded and unknown separately. | Dated roster with exact source references and unresolved identity questions. |
| 2 | P1 WIP (private draft profiles authored) | Build minimal phase-specific faction configurations, starting with the existing Fallout coalition and then supported civilian/institutional episodes. | Compiled organization context, asymmetric objectives and only necessary native properties; facts distinguished from assumptions. |
| 3 | P1 DONE (mechanical, PR #136) | Enable eligible human perspective selection and independent model factions from one scenario definition. | Same opening conditions across perspectives; exactly one human for private economy play; no actor impersonation or hidden data leakage. Existing fixed-human adapter limitation must be addressed only as needed. |
| 4 | P1 WIP (private differentiated drafts; scripted raw mechanics verified) | Define reviewed phase/scenario variants, objective conditions and outcome dimensions. | Frozen configuration, no canonical overrides, materially different legal choices and replay-verified outcomes. |
| 5 | P1 PENDING | Compile authorized private packages and qualify representative episodes mechanically; register only reviewed executable scenarios. | Pinned source bytes verified; valid opening/terminal states, divergent routes and actor-local observations. Catalog-only groups remain catalog-only until supported. |
| 6 | P2 PENDING | Explicit cross-phase continuity where useful, distinct from same-project continuation. | Verified source/target identity, dates, units, provenance and approved carry rules; no accidental inheritance. |
| 7 | P1 DEFERRED | Actual author-led gameplay acceptance, at author's request. | Actual feedback on consequential decisions, pacing, independent behavior and completion; not replaced by CI. |

Event Generator remains WIP on its preserved isolated branch (source review only, 2 commits ahead / 109 behind at latest comparison). Do not rebase, merge or extend it before qualification. Further generic mechanics are deferred unless a concrete faction/scenario requirement justifies them. Narrative work remains independent.

## Earlier foundation — lean implementation sequence

| Step | Deliverable | Exit test |
|---|---|---|
| 1 | DONE (PR #82, CI passed): optional dated organization context bound to existing actors using the participant compiler; no duplicate mutable stocks. Fiji pilot needs only its existing relief objective, aid resources and dated history. | Faction context and authority are consistent; no invented canon or individual-agent model. |
| 2 | DONE (PR #83, both CI workflows passed): native Shortfall bands and bounded weekly project progression using existing state and ledger; deterministic delay policy, no character tests. | A project can progress, stall or change scope; resource guards and replay hold. |
| 3 | DONE (PRs #85–86, CI passed): funded capacity decisions and actor-local model choice/abstention. Private adapter now wired; live model qualification pending. | Unsupported effects are rejected; independent decisions and ignored events remain consistent. |
| 4 | DONE (mechanical): preserve Fiji recovery as a regression fixture. Vault #993 and #995 (runs 45873529443, 45882376581) verified contrasting outcomes, portable source equivalence, exact replay, actor visibility and independent partner abstention. WIP (P1): qualify compelling strategic gameplay separately. | Author-led play with consequential alternatives, evolving circumstances and justified pacing; no forced decision quota. |
| 5 | DONE (mechanical, PR #131) for same-project private continuity; PENDING (P2) for explicit cross-phase continuity and reviewed scenario generation/delivery. | Meaningful campaign continuity, frozen configuration, correct visibility and verified execution. |

Keep existing civic fixtures for regression. Do not build another generic campaign before the SH44SER vertical slice unless a concrete test requires it. Conflagration inventory remains partial; qualify supported civilian/institutional content only. Add bounded Sarna Len content later using native DXD. Great War and Solo City are supporting sources, not additional engines to port.

## Current implementation increment — strategic turn support

- DONE (PR #97; tests 45878260145 and bundle 45878260151 passed): actor-local derived project assessments, conditional single-investment costs and capacity effects, report-cutoff deltas, pending orders and latest project results. No new scenario properties or adjudication rules. Focused regression checks passed.
- DONE (mechanical, PR #97): revision-bound one-turn resolution with exact pending faction response map; existing packet validation and checkpoint replay reused. Chat facilitator procedure documented. Model behavior and actual player-led gameplay not yet qualified.
- DONE (mechanical): connector-backed pinned source resolver for JSON, Markdown and PNG; exact blob bytes checked; same compilation/provenance contract. PR #99 merged; connector equivalence/tamper tests passed, but shared scenario-profile regression failed both workflows (45880014941, 45880014822). Shared duration regression corrected; #102 CI and vault #995 private qualification passed. No local checkout requirement for transferred sources.
- DONE (mechanical): vault #995 exported a verified portable scenario package (artifact 15147307624, run 45882376581). Public engine and private package are independently versioned.
- NEXT (P1): select a bounded SH44SER consim designed for meaningful faction-level interactions, informed by native properties and actual gameplay needs. Author-led qualification remains pending. Retain Fiji's existing mechanics and clock for regression.
- DEFERRED: milestone-grant experiment on `feat/strategic-milestone-grants`; do not merge or extend solely to increase decision density. Reconsider only when a reviewed scenario requires it.

## COIN-informed faction interaction foundation

Author-approved design direction: factions pursue their own asymmetric goals, with alignment, neutrality or conflict arising between particular goals in context. Draw design lessons from GMT's People Power (XI), A Distant Plain (III) and Fire in the Lake (IV): distinct objectives, coupled consequences, constrained opportunities, independent actors and periodic reassessment. Do not port card decks, eligibility tracks, tactical operations, universal support ratings or non-player flowcharts.

| Priority | Status | Increment |
|---|---|---|
| P1 | DONE (mechanical) | PR #111 actor strategy tests passed; shared CI failed only on narrative forced-sleep regression (45893817282, 45893817233). Full bundle qualification pending shared fix. |
| P1 | DONE (mechanical) | PR #112 transfer test passed; 166/167 regression tests passed, narrative forced sleep remains failing (45894866993, 45894866919). |
| P1 | DONE (mechanical) | PR #113 agreement test passed; 167/168 regression tests passed, narrative forced sleep failed (45895154813, 45895154664). |
| P1 | WIP | Opt-in runtime bilateral negotiation using reviewed transfer IDs, proposal/counter/accept/reject, expiry and atomic settlement. Actor-local projections, revision-bound player command and model choice/replay integrated. Focused tests added; CI pending. |
| P1 | WIP (isolated; qualification pending) | Bounded referee-proposed developments with explicit prerequisites, authorized effect types, provenance, visibility and deterministic replay. No unrestricted model deltas. |
| P1 | PENDING | Dramatic decision presentation and downstream reassessment; qualify divergent outcomes in author-led play. |
| P2 | DEFERRED | Additional mechanics absent a demonstrated scenario requirement. |

The referee interprets goal interactions from actor-visible circumstances. Do not persist a universal alignment matrix or infer private motivations as public fact. Priority order guides qualitative judgment, not a numerical utility function. Existing objectives retain their independent observed success criteria. Factions may achieve overlapping objectives; no required zero-sum winner.

## Existing vertical slice — Fallout Period coalition consim

Selected for design review: the Shanter–Fiji–Vanuatu Coalition (2003–2006), canonically described in [Reconstruction Period Milestones](https://github.com/robert-kurcina/vault-sh44ser/blob/c918766d434453644a137cfadfa901f4a8be96b5/01_Foundations/02_History/05_Reconstruction_Period_Milestones.md), heading "Shanter-Fiji-Vanuatu Coalition". Use a bounded episode rather than simulate the entire period. The existing Fiji recovery fixtures remain regression references.

- WIP: review dated national histories, coalition organization, native economy/logistics rules and geography. Pin exact relevant sources; distinguish established roles from reviewed assumptions. Shanter, Fiji and Vanuatu are candidate player perspectives within one scenario; RWF is a candidate external institution only after its historical establishment. Do not invent pre-2003 institutions or back-project 2044 statistics.
- NEXT: draft a Short (6 Critical Decisions) playable episode with competing national and shared objectives, voluntary coordination, finite civilian resources, port/service constraints, meaningful independent faction choices and observable consequences. Choose fictional duration from the episode, not the pacing target. Prefer existing project, request, consent, event, clock and visibility mechanics; identify only concrete unsupported interactions requiring implementation. Do not add generic ratings or force six decisions.
- PENDING: review assumptions, select the minimal missing adjudication rules if needed, author private scenario configuration, test alternate outcomes and conduct actual author-led Chat play. Do not treat the canonical coalition outcome as a forced player result; mark exercise divergences as hypothetical, not canon edits.

## Gameplay qualification

A strategic turn must present a changed situation, meaningful faction-level alternatives, opportunity costs and observable consequences. Use existing actor views, conditional events and accounting before adding mechanics. At least two plausible strategies must produce materially different intermediate states and outcomes; independent factions or scheduled developments must matter even when ignored. Show commitments, bottlenecks, uncertainties and decision-relevant geography. Do not import narrative character mechanics or require SH44SER corpus expansion. Qualify one authorized recovery slice before broadening content; distinguish actual play evidence from CI.

## Repository ownership correction — 2026-11-26

- DONE: audit of vault-sh44ser SimWar PRs #977–#993 and repository boundaries. Public runner already contains generic private play, source compilation, project economy, faction decisions and regression tests; do not duplicate these.
- DONE: runner #89 migration safeguards and public CI; vault #993 scripted strategic qualification (export failed separately), #994 export correction merged.
- DONE: corrected private export and all regression/strategic/browser verification passed (vault run 45873796338, artifact 15144621110).
- WIP (P1): move generic package/qualification tooling to SimWar and establish durable authorized private versioned scenario access; preserve SH44SER as the read-only dependency. The earlier local-only migration procedure is superseded in that respect: a Mac-local copy is optional, not an architectural dependency. Decide private companion repository versus private runner before migration; neither is authorized by this plan alone.
- BLOCKED: vault cleanup until complete, byte-verified private retention and replacement execution are confirmed. Never copy private content into public commits or bundles.
- REJECTED: mandatory local-only private scenario storage for Chat-first gameplay.


## 2026-11-26 checkpoint — event-generator isolation and playable qualification

- DONE (review only): preserved `feat/strategic-event-generator` as an independent unfinished branch. Its two commits (`f72c3b7`, `62320e0`) add `age_runtime/core/event_generator.py` and integrate template validation, scheduling, resolution and checkpoint replay into `runner.py`. Git comparison at review found 2 commits ahead and 48 behind main; **do not rebase, merge, delete or extend it** until qualification.
- WIP (P1, isolated): event-generator code review and qualification, **not accepted gameplay**. Observed implementation restricts effects to scenario-declared integer deltas, checks threshold prerequisites/nonnegative balances at resolution, and journals referee event selection for replay. Missing qualification includes: focused tests for schema rejection, duplicate selection, stale revision, expiry/horizon timing, unmet prerequisites, overspending, deterministic ordering, replay tampering, visibility and delayed reports; main-line compatibility with 48 newer commits; and exercising a full turn with a legal proposal. The branch defines a `view` of completed developments but the observed `observations.py` on main does not call it: verify actor-facing presentation rather than assuming events are visible. Event templates protect named project/capacity fields but should be checked against other governed stocks/consent pathways before any acceptance. Safety-verification rejection of a later repository operation is **inconclusive**; do not assign its cause to code, content, tools, permissions or runtime without evidence. PR #117 merged and both CI workflows passed remains the last user-confirmed verified baseline.
- DONE (documentation implementation): [strategic Chat qualification run card](docs/strategic-chat-play-qualification.md) provides a concrete script for observing the player faction, choosing legal alternatives, recording other factions, advancing state, keeping private information sealed and comparing replayable divergent play. This is readiness guidance, not evidence of an actual Chat playthrough.
- NEXT (P1, gameplay ahead of framework): run one authorized bounded SH44SER Fallout coalition episode through the existing main-branch engine, if a reviewed runnable package is available. Capture two plausible divergent strategies, an intermediate state difference, and actual player feedback. If unavailable, explicitly record the source/package blocker; use public civic play only as a labeled mechanics rehearsal, never as substitute SH44SER qualification.
- PENDING (P1): fix only the adjudication or presentation gap *demonstrated* by that play. Event-generator qualification stays isolated until its reviewed mechanics are needed by the selected scenario. Do not introduce automatic referee events or new state schema merely to increase the count of Critical Decisions.


## 2026-11-26 — three-faction gameplay rehearsal

- WIP (mechanical, P1): public synthetic `scenarios/regional-cooperation-rehearsal.json` exercises three independent civilian councils, four weekly Turns, limited relief credits, voluntary transfers, local capacity investments, distinct goal priorities and actor-local reports. Short pacing is advisory. The scenario is intentionally independent of SH44SER; all labels and values are invented test data, not canonical assertions. Run it directly with `runner.py` or the existing Python API, not the campaign catalog.
- WIP: focused regression `tests/test_regional_cooperation_rehearsal.py` compares early cooperation against local investment, checking intermediate divergence, regional recovery, retained reserves, independent model-choice records, pacing, hidden stocks and replay. Test execution and CI remain pending. Fixed policy responses in this test are not live model choices or experiential acceptance.
- DONE (source check only): retrieved the pinned coalition history in the existing plan via the authorized connector. The previously qualified private strategic package (vault run 45882376581, artifact 15147307624) remains listed as unexpired through 2026-12-26; it is not evidence of a reviewed executable coalition episode.
- BLOCKED (coalition play only): reviewed executable coalition configuration and durable authorized private storage remain unverified. Keep canonical sources read-only and do not publish private content. NEXT: review the private scenario assumptions and qualify player-led play; synthetic rehearsal is not a substitute.
- Event Generator branch remains isolated and untouched.


## 2026-11-26 — negotiated cooperation rehearsal

- DONE (implementation, PR #124 reported merged by author): standalone three-faction rehearsal and direct-transfer regression. CI status not independently verified in this checkpoint.
- WIP (mechanical): extend the same scenario test with accepted, rejected, unanswered and countered bilateral offers, using revision-bound player commands and actor-local model packets. Test that resources remain unchanged until settlement, a third faction cannot be bound or see bilateral proposals, delayed agreement changes recovery timing, negotiation records replay exactly, and routine negotiation does not inflate the Critical Decision count. No new engine rules or scenario fields.
- Expected outcomes under fixed test inputs (not live LLM play): immediate agreement yields three eastern recovery stages; delayed counteroffer yields two; refusal or expiry yields zero. Local and western projects complete in each route. CI and experiential acceptance remain pending.
- NEXT (P1): actual player-led qualification with authorized scenario content; do not extend synthetic tests indefinitely. Private coalition configuration and durable private distribution remain unresolved. Event Generator branch and narrative track remain untouched.


## 2026-11-26 — coalition draft and consequential diplomacy

- DONE (mechanical): PR #124 Tests 45901527492 and Chat runtime bundle 45901527412 passed; PR #126 Tests 45901869881 and Chat runtime bundle 45901869842 passed. The synthetic rehearsal and negotiation regression are mechanically qualified, not actual player-led qualification.
- WIP (P1): a demonstrated pacing gap from the negotiation rehearsal: consequential diplomatic commitments previously could not be recorded atomically as Critical Decisions. Extend the existing decision record to contain a single validated negotiation command instead of an action/abstention; retain backward replay compatibility, revision checks, one record per decision, and ordinary uncounted negotiations. Private CLI accepts mutually exclusive --action/--negotiation. Focused regression and CI pending. This is bookkeeping for existing gameplay, not a new diplomacy mechanic.
- WIP (P1, private): draft private coalition compiler spec and inventory prepared for author review outside the public repository. First trial proposes a fixed human perspective, two independent model factions, four weekly Turns, and hypothetical capacity/resource/goal assumptions derived from the tested mechanics. Pinned evidence must be retrieved by authorized connector and verified by existing compiler; all literal values and exact opening date remain scenario assumptions, not canonical facts. Inventory intentionally remains unreviewed and cannot start in the private adapter. Draft archive delivered privately in development conversation; no durable private repository has been selected. Do not publish it or change SH44SER.
- NEXT: author review of the draft assumptions and private storage, compilation with exact source bytes, alternate-path mechanical verification and actual player-led Chat play. Do not expand synthetic rehearsal or engine scope further absent a concrete gameplay gap.
- Event Generator branch remains unchanged; narrative development remains separate.


## 2026-11-26 — mechanical draft qualification and Chat turn routing

- DONE (mechanical): PR #127 Tests 45902324047 and Chat runtime bundle 45902323989 passed. Downloaded artifact 15155718385; verified inner SHA256SUMS and identified exact PR synthetic merge revision `3cac6e25288f80e74655a5fd1a1fbab3ca865edd`. Executed all four regional cooperation tests locally against that runtime; all passed.
- DONE (draft mechanics only): actual private draft scenario configuration passed runner validation and private adapter supported-mechanics validation. Four scripted routes completed four Turns each, with checkpoint verification at every boundary and divergent intermediate and final project/resource results. Inputs were deterministic test responses based on actor-local observations, not independent live LLM or author play. No scenario or source bytes are committed here. The private inventory remains draft-unreviewed; confirmed the private adapter rejects starting it as catalog-only.
- WIP (P1): correct inconsistent primary Chat facilitator instructions: batch resolve-turn is unsuitable for dynamic negotiation; use sequential fresh faction packets, preserve accepted choices on retry, and use the atomic consequential negotiation decision command where warranted. No engine or narrative changes.
- PENDING (author requested defer actual play): full pinned source compilation (exact base64 retrieved through connector but not yet transferred to local compiler), author assumption approval, durable private storage, and author-led experiential qualification. Mechanical draft validation is not approval. The author downloaded the draft and has elected not to test it yet; continue independent strategic work without requiring play or changing the review gate.
- NEXT: resolve remaining authorized delivery/qualification gaps or scenario-specific demonstrated gameplay limitations. Preserve the isolated Event Generator branch and do not reopen generic framework expansion.


## 2026-11-26 — strategic campaign continuity

- DONE: PR #129 reported merged by author; Chat turn routing corrected. CI for this documentation increment not independently checked here.
- WIP (P2): extend existing private continuity to sequential episodes with identical economy project definitions, capacity bindings, faction identities, and unambiguous resource stock ownership. Require complete same-key accounting (all stocks, capacities, progress, delays and complications), matching pinned source/target specifications, completed verified source, nonoverlapping dates and no overwrite of referenced initial values. Retain existing civilian continuity and derived-session provenance. Reset orders, negotiations, pacing and turn-local ledgers; no implicit new funding, changed project units or partial transfers.
- WIP: focused private-start regression using public synthetic three-faction scenario, checking completed-source transfer, fresh ledgers, unchanged source, tamper rejection and mismatched accounting. CI pending; no claim of player-led qualification.
- Limitation: same-project continuation only, not a general transition between new projects or changing political entities. Retain the original source session for independent provenance verification; embedded digests alone do not authenticate lineage. Author-led play remains deferred; SH44SER and the isolated Event Generator branch remain unchanged.

## 2026-11-26 — selectable strategic factions

- DONE: PR #134 plan update passed Tests 45903823148 and Chat runtime bundle 45903823209.
- WIP (P1): private reviewed economy inventory entries may opt in to `player_factions`, a unique nonempty list of known actor IDs including the original human. Existing scenarios retain their fixed perspective. Selection freezes the single human and remaining model actor ordering before initialization, retains opening accounting and actor-local projections, and records the pre-selection scenario digest. Continued opt-in sessions cannot change the human faction; no mid-session perspective switching is supported.
- Regression coverage extends the existing three-faction continuity fixture to exercise every selectable perspective, model packet routing, observed values, advancement/replay, invalid selections and continuation identity. CI pending.
- NEXT: continue dated Conflagration content authoring. The source audit found coalition participants and institutional timing, but did not establish a complete prior author-approved playable roster. No actual private faction configurations are committed to the public repository. The private draft still requires review and authorized compilation. No changes to SH44SER, narrative development or the preserved Event Generator branch.

## Dated faction profile checkpoint

- DONE (mechanical): PR #136 Tests 45949895728 and Chat runtime bundle 45949895679 passed. Opt-in selectable human factions are available without duplicating the scenario.
- WIP (P1): private author-review archive now contains 13 dated organization profiles across four campaign groups (Disaster Response, Fallout, Mainlander Ingress, Early Reconstruction), including a non-sovereign funding institution where historically appropriate. Uses the existing participant compiler contract, stable identities, qualitative phase-specific opening context, motivations and bounded authority, unresolved numeric resource inventories, and pinned narrative evidence. The earlier illustrative coalition spec now binds its three Fallout profiles and explicitly lists its eligible human perspectives. Other phase maps are profile inputs, not executable episodes. Structural/ZIP checks passed; full source compilation and scenario qualification remain outstanding. Inventory remains draft-unreviewed; no canon or private data committed here.
- Historical caution: early institutional formation, membership and subsequent charter ratification are not uniformly dated across source histories. Keep dated scenario authority conservative and do not assume mature institutional powers. Opening dates outside the existing coalition draft are illustrative selection decisions. Evidence references are grounded in inspected pinned paths/headings, not a completed byte-verified compilation.
- NEXT: finish the faction roster and profile coverage for remaining campaign groups; convert selected profiles to differentiated playable civilian/institutional scenario specs using existing mechanics. Do not multiply generic recolored scenarios. Pin exact source bytes, qualify assumptions and explicit selectable perspectives, and register only reviewed supported content. Preserve original draft separately; author-led play remains deferred. Durable private storage remains unresolved, so private configuration files are delivered as a separate archive rather than public repo commits.

## Conflagration phase coverage and differentiated scenario drafts

- DONE (mechanical): PR #138 Tests 45950184684 and Chat runtime bundle 45950184690 passed. Private v2 profile archive contains 26 dated organization profiles in seven postwar campaign groups. Hexaday remains historical context. Preserve historical Shanter identity before its later renaming; separate provisional institutional arrangements from ratified Charter authority. Full roster approval and source compilation remain outstanding.
- WIP (P1): private v3 archive retains all 26 profiles and original Fallout draft; adds two distinct unreviewed regional scenario specifications (Mainlander Ingress and Reconstruction), with competing local projects, asymmetric objectives, finite voluntary resource transfers, and eligible human faction selection. Numerical ratings, budgets and horizons are hypothetical scenario calibration. Institutional profiles not supported by the current mechanics remain contextual rather than being assigned invented projects or stocks. No private data committed to public runner.
- DONE (raw mechanics only): downloaded runtime artifact 15176343034 for PR #136, verified SHA256SUMS, engine revision `804d28ca6238759baebc9bd49592a2ec5fa63b84`. Both new scenario objects pass runner and private supported-mechanics validation; each of three human role assignments initializes, receives actor-local values, advances and replays. Four scripted routes demonstrate divergent outcomes with checkpoint verification after every Turn. Ingress alternatives complete different competing projects; Reconstruction funding enables the bottlenecked project at the expense of donor reserves. ZIP integrity verified. These are not live LLM decisions, source-compiled sessions or author-led play.
- NEXT: complete pinned source compilation and validate private session setup using actual reviewed profiles; obtain author review before changing draft-unreviewed status. Develop additional episodes only where phase-specific choices can be represented meaningfully. Avoid treating religious consent, legal adjudication, protection or institutional enforcement as generic capacity spending. Purge/Agreement profiles are not yet executable national-faction episodes. Durable private storage and complete national roster remain unresolved; author-led play remains deferred. Narrative, SH44SER and isolated Event Generator branch unchanged.

## Institutional consent increment

- DONE (mechanical, PR #143; Tests 46037740422, Chat runtime bundle 46037740420): extend existing agreements with a separate non-economic form: independently authorized consent by two or more actors, turn-boundary deadline, binary outcome and optional earlier fulfilled agreement prerequisites. Reuse existing review, model choice, objective evaluation, observations and replay. No arbitrary property updates, economic mixing, forced consent, or new legitimacy scale. Consent is irrevocable within the bounded episode; abstention is not an explicit refusal or withdrawal. A prerequisite must be earlier and share all dependent signatories. Only declared consent actions and binary outcome variables are supported.
- Added synthetic institutional-consent-rehearsal scenario and focused tests for complete/incomplete consent, prerequisites, authority, visibility, expired/duplicate actions, tampering and eligible role selection. Private session adapter accepts this bounded non-economic slice. CI and full private adapter round-trip qualification pending.
- PR #140 workflows 45950538553 and 45950538560 each failed the same narrative test (test_earned_warning_routes_and_reconsideration_replay); 205/206 tests passed including strategic regressions. Shared release gate remains subject to current CI; narrative track owns its regression.
- NEXT: author differentiated private Purge and Agreement scenarios using this foundation, without equating ratification with actual civilian protection or legal enforcement. Full pinned-source compilation of prior private drafts remains blocked by source-byte transfer into local runtime. No SH44SER modifications; no private content in public commits.

## Private institutional scenario checkpoint — 2026-11-27

- DONE (mechanical): both PR #143 CI workflows passed. Previous shared narrative regression did not block this run. Verified runtime artifact 15219036019, engine revision `d79a3fc4c2b1b411f0cab0e0c81eced35a9aa1a7` and SHA256SUMS.
- WIP (P1): private v4 archive retains 26 dated profiles and three earlier strategic drafts; adds two differentiated non-economic scenario specifications (Purge and Agreement) with independently authorized institutional commitments, distinct deadlines, scoped signatories, prerequisites and actor-specific objectives. The former concerns regional civilian safeguards, confidential records and lawful claims consultation; the latter concerns regional implementation commitments before Charter ratification. Successful assent records a commitment, not real-world execution or a predetermined historical outcome. No private setting data committed to the public runner.
- DONE (raw mechanical checks only): nine selectable institutional perspectives, three scripted routes each (27 complete sessions), with valid checkpoint replay and actor-specific observation boundaries after every Turn. All-assent and withheld-assent routes yield distinct results. These checks bypass full source compilation and the reviewed private registration gate, use scripted choices rather than independent LLM judgment, and do not establish dramatic decision pacing or meaningful strategic tradeoffs beyond contingent assent. Archive integrity checked. Inventory remains draft-unreviewed.
- NEXT: develop Early Reconstruction with independent institutional funding decisions and a differentiated Disaster Response configuration, using existing mechanics where possible. Review whether institutional episodes need competing terms, substantive reasons to withhold assent, and consequences beyond binary commitments before adding mechanics. Full pinned-source compilation, complete national roster, author review and durable private storage remain outstanding. Author-led gameplay deferred. SH44SER, narrative and isolated Event Generator branch unchanged.

## Independent institutional funding increment

- DONE: PR #145 Tests 46038810144 and Chat runtime bundle 46038810221 passed.
- DONE (mechanical, PR #147; Tests 46039071355 and bundle 46039071421): optional funding_reserves maps an independent literal stock to its single actor owner without requiring a fictitious project. Reuse validated transfers, bilateral negotiation and actor-local reports. Reserve keys must be nonnegative, visible without delay to their owner, distinct from project stocks/counters/axes, and protected against scheduled or dependent events. Only declared donor actions authorize transfers. Existing projects and recipients retain authority over investment decisions. Same-project continuity now checks the full capacity-action and transfer definitions and reserve bindings in addition to project accounting and owners; this deliberately narrows compatibility.
- Added public synthetic independent-funding-rehearsal with four factions, competing grant recipients and reserve objective. Tests cover two grant routes, authority, balance accounting, replay, reserve validation, negotiation option discovery and continuity compatibility. No claim of test execution until CI reports.
- NEXT: use this mechanism for the private Early Reconstruction RWF configuration and differentiated Disaster Response episode. Full source compilation and private registration remain outstanding. No private source data or SH44SER/narrative changes in this increment.

## Initial postwar scenario coverage

- DONE (mechanical): PR #147 Tests 46039071355 and Chat runtime bundle 46039071421 passed. Downloaded artifact 15219107834, verified runner-source.zip SHA256SUMS, revision `c5dfc3e7bd2ac2e3cc0bfd0ed2e6a5c9af69a3d2`.
- WIP (P1): private v5 archive preserves earlier five strategic drafts and 26 dated faction profiles; adds Early Reconstruction with an independent funding institution and competing grant recipients, and Disaster Response with a short service-restoration horizon and competing urgent projects. All seven postwar groups now have one regional strategic draft. Hexaday remains historical context. No claim of comprehensive national coverage. Numeric stocks, project parameters and opening dates are illustrative; emergency project progress is not a count of people rescued.
- DONE (raw mechanics only): 21 scripted sessions across seven selectable perspectives, three routes per perspective, with checkpoint replay and actor-local value visibility after every Turn. Matching routes produced equal terminal values across tested role assignments. RWF grants support alternative recipient projects or exhaust reserves to support both; emergency assistance enables both competing local projects at the donor's reserve expense. ZIP integrity passed. No full source compilation, reviewed private registration or independent LLM qualification; inventory remains draft-unreviewed.
- NEXT: reconcile complete national roster and qualify the private source compilation/registration route; deepen institutional alternatives and concrete consequences only where needed. Avoid more mechanically redundant regional drafts. Event Generator remains isolated; cross-phase continuity, durable private storage, author review and author-led gameplay outstanding. No SH44SER or narrative changes; no private scenario data in public commits.

## S1 material communications implementation

Inspected narrative `age_runtime/mythos/epistemic.py` directly. Strategic second adopter follows bounded text, immutable claim history, explicit participants and scoped projection concepts; retains its own faction routing and existing request ledger. Optional material_communications flag enables revision-bound referee CLI communicate operation, stable IDs, recipients, time/turn, corrections limited to original speaker and recipients, briefing and faction packet projections, and exact replay. Speech does not alter world values, consume a decision or satisfy a model turn choice. Referee must obtain actual authorized player speech and independently generated faction speech; API actor routing alone does not prove authorization. Immediate receipt only; no proposition truth, belief, deception metadata, source evidence links beyond correction history, delayed communications or semantic verification yet. Common helper extraction deferred until compatible contracts are demonstrated; narrative files unchanged. Focused regression added, CI pending. NEXT S2: stable proposition references and explicit faction assessments, including contradictory reports and evidence provenance. Private scenario activation and full private session qualification remain pending.

## S2 proposition and assessment increment

- DONE (mechanical): PR #154 Tests 46040429507 and Chat runtime bundle 46040429535 passed.
- WIP: optional authored communication_propositions registry defines stable statements and initial actor access, not objective truth. Linked assertions carry polarity and prior-claim corrections; receipt permits actor access but not automatic belief. Explicit private assessment records cite accessible authored access or received claim IDs and preserve previous stances. Reuse request history, revision guards, faction observation and briefing projection; no new mutable truth store, time advance, decision count or mechanical effect. Referee must obtain actual actor assessment, not infer player belief. Scope is authored propositions only; runtime proposition creation, objective evidence bindings, deception metadata and delayed delivery remain pending. Narrative implementation unchanged; concept reuse, not common API qualification.
- Focused tests added for contradictory assertions, unauthorized access, independent stance, basis validation and replay. CI pending. Next S2 completion: objective report evidence links and dynamic proposition establishment only as needed; then S3 intentions and relationship continuity.

## S2 authoritative report evidence and private speaker intent

- DONE (mechanical): PR #158 Tests 46041902008 and Chat runtime bundle 46041902012 passed.
- WIP (CI pending): authored propositions optionally bind a comparison and threshold to an existing authoritative integer property. Reuse one actor-visible delayed-report projection for ordinary observations and proposition evidence. Require existing proposition access as well as key visibility; report arrival is not automatic discovery of hidden propositions. Assessments may cite the currently accessible report snapshot, retain its value and as-of time, and regenerate derived evidence during replay. No current-world truth inference from stale reports, no automatic belief revision, no duplicate truth store. Optional explicit private speaker intent uses the narrative vocabulary (unstated, sincere, deceive, fabricate); recipients do not receive that annotation. Referee must obtain actual authorized intent, not infer it from contradictory evidence. No disclosure of private motivation through recipient projections. Existing non-report-bound claim IDs remain compatible.
- Focused regression covers delayed evidence, private intent, unavailable evidence and tamper rejection. CI pending. Dynamic proposition establishment, delivery latency and independent LLM qualification remain outstanding; do not mark S2 complete. NEXT: bounded runtime proposition establishment with explicit origin and scope; then S3 qualitative intentions and relationship history. No narrative or SH44SER changes.

- DONE (mechanical): PR #161 Tests 46045070857 and Chat runtime bundle 46045070856 passed; runtime proposition introduction qualified. S2 delivery latency remains pending.

## S2 runtime proposition establishment

- DONE (mechanical): PR #159 Tests 46042135093 and Chat runtime bundle 46042134889 passed.
- WIP (CI pending): optional runtime_propositions allows an authorized material communication to introduce a new stable inc: proposition with explicit assertion polarity. Derive the registry and origin provenance from the existing immutable communication history; no second store or separate mutation. Originator and explicit recipients have access; other actors require subsequent authorized communication. Assessments remain explicit and private; corrections and retransmission use existing checks. Reject duplicate identity/text, missing origin, unsupported fields and unauthorized references. No new objective fact, authoritative report binding, capability or permission is established. Semantic consistency and actual actor authorization remain referee responsibilities. Existing authored propositions and old checkpoints retain their semantics.
- Added focused regression for origin, scoped relay, assessments, duplicate/unauthorized introduction and replay tampering. CI pending. NEXT: bounded communication delivery latency with actual receipt at eligible time boundaries; then S3 qualitative intentions and relationship history. No narrative or SH44SER changes.

## S2 directional communication delivery

- DONE (mechanical): PR #163 merged at 5fbf0ca0a363e1b297b04e1d027bd591db99619a; Tests 46047505625 and Chat runtime bundle 46047505641 passed. Institutional memory presentation quality remains to be qualified.
- WIP (CI pending): optional scenario communication_delay_minutes maps sender to recipient to nonnegative integer delay. Unspecified routes retain immediate delivery. Derive scheduled arrival from send time and the existing fictional clock; sender retains dispatch and schedule, recipient obtains claim/proposition access only when arrival is reached at an observable Turn boundary. No delivery acknowledgement, separate event queue, state mutation or auto-belief. Multi-recipient dispatch may arrive asymmetrically; unavailable claims cannot be assessed, relayed, or recalled. Existing checkpoints without configuration retain exact behavior. Delays beyond the horizon remain undelivered. No outages, dynamic routing, interception or loss model; future scenario-specific extensions only if consequential. Current LLM must distinguish send time from scheduled/received time and never infer receipt from sender schedule.
- Added tests for asymmetric arrival between Turn boundaries, hidden pending information, packet stability, assessment/relay guards, institutional recall and replay, and malformed routes. CI pending. NEXT S3: persistent qualitative faction intentions and diplomatic relationships, integrated with institutional recall; author-led qualification deferred. No narrative or SH44SER changes.

## S3 diplomatic continuity — first increment

- DONE (mechanical): PR #167 merged at 0944fc30523c58392303483f60d71d6064ea2393; Tests 46047777171 and Chat runtime bundle 46047777053 passed. S2 mechanical scope complete; independent LLM qualification deferred.
- WIP: optional diplomatic_history enables explicit own private intentions attached to actual outgoing material communications, indexed by counterpart and topic. Revisions reference latest own claim and can explicitly withdraw; no implied consent, public announcement of private goals or inferred player intention. Recipient sees only delivered claim, never private annotation. Derive relationship history from scoped correspondence references, bilateral proposal status and authored agreement participation/consent/outcome. Agreement signatory identities available to signatories only. No trust scores, inferred motives, new mechanics or second state store. Faction packets, briefings and institutional memory expose relevant own intentions and actor-local history; active-intention references support reminders. Existing non-enabled scenarios retain behavior.
- Tests added for private revision, withdrawal, delayed visibility, recall and replay. CI pending. Limitation: intention changes currently tied to outgoing speech, not independent internal deliberation; proposal/commitment statuses are current snapshots, not full dated conduct transitions. NEXT: independent explicit intention revisions, qualitative actor-local relationship assessments grounded in accessible actual conduct, then S4. Do not fabricate promises or outcomes; retain referee semantic/authorization checks. No narrative or SH44SER changes.

## S3 independent private deliberation increment

- WIP (CI pending): explicit private intentions and relationship assessments can be recorded independently of speech via the existing request ledger and revision-bound referee command. Intention revision chains span speech-linked and private records; assessments reference actor-visible incoming communication, bilateral proposal or authorized agreement snapshots. Preserve dated evidence and explicit revisions; no automatic truth, trust score, consent, resource effect, time advance or decision consumption. Narrative epistemic relational projection inspected as first adopter; strategic adopts explicit actor-local provenance without importing character mechanics. Common API extraction deferred.
- Focused regression covers private creation, speech-linked revision, silent withdrawal, delayed evidence, actor scope, duplicate assessment, unchanged mechanical values and replay tampering. CI pending. Referee must verify actual actor authorization and semantic relevance. Proposal/agreement snapshots do not reconstruct every dated conduct transition; extend only where concrete play requires it. NEXT: qualify this increment, then S4 scoped descriptive establishment. No narrative or SH44SER changes.

## S4 scoped strategic establishment — first increment

- DONE (mechanical): PR #172 Tests 46049336662 and Chat runtime bundle 46049336702 passed. S3 qualified within its bounded snapshot and explicit-deliberation scope; independent LLM qualification remains outstanding.
- WIP (CI pending): strategic second adopter of narrative establishment.py stable incidental IDs, bounded descriptive batches, prior-value guards and derived projections. Opt-in strategic_establishment records referee-created setting, facility or administrative details in the existing request ledger; explicit immutable actor audience, dated provenance, and description revision history. No new canonical facts, action options, objective properties, resources, access, evidence, permissions, hidden truth discovery or actor consent. Referee rationale and other audiences remain private. No time advance or Critical Decision use. Actor observations, full institutional recall and private briefing include the derived context. Common helper extraction deferred; no narrative changes.
- Limitations: descriptive text is not semantically validated by the engine; referee must reject consequential claims and use appropriate existing mechanics. Scope is fixed for this slice; no automatic propagation or disclosure by updating a description. No general entity-property registry or cross-phase carry. Focused regression covers atomic rejection, visibility, private packet stability, unchanged mechanical state, replay and prior-value guards. NEXT: qualify S4; S5 joint commitment/permission lifecycle. No SH44SER changes.

## S5 scoped institutional permissions — first increment

- DONE (mechanical): PR #174 Tests 46049624444 and Chat runtime bundle 46049624606 passed. S4 qualified in its bounded descriptive scope.
- WIP (CI pending): extend existing bilateral negotiation, not a second agreement store. Scenario-reviewed permission_terms bind issuer, grantee, descriptive scope and maximum expiry. Either party may propose/request or counter; activation requires the actual other party's explicit acceptance. Rejection, proposer withdrawal, issuer revocation, grantee release and expiry retain dated status. Open duplicate terms rejected; distinct terms independent. Permissions carry no transfers, resources, evidence or inspection results; active_permission checks exact term and participants for future supported adjudication. Actor-local proposals, diplomatic history and recall retain scope and lifecycle. Existing economic settlement and authored institutional commitment rules preserved. Permission-only negotiation available with institutional agreements.
- Narrative agreements.py inspected as first adopter; strategic second adoption reuses explicit authority, separate permission/commitment status and actual consent, not character-scale dialogue validation. Referee must confirm actual actor decisions and scenario authority. No new binding effects or generic entitlement model; separate inspection performance and evidence remain pending. Tests cover competing scopes, wrong actor, activation, expiry, release/revocation, replay and unchanged resource/commitment state; CI pending. NEXT: qualify S5, then review S6 isolated Event Generator before integration. No narrative or SH44SER modifications.

## S6 eligible developments — bounded adoption

- DONE (mechanical): PR #177 Tests 46049948191 and Chat runtime bundle 46049948227 passed. S5 qualified within reviewed permission scope.
- WIP (CI pending): reviewed isolated feat/strategic-event-generator (2 ahead / 429 behind at inspection) and narrative timed_details.py. Adapted template selection on fresh main-based branch; original branch untouched. Reuse request replay, native Turn resolution, actor projections and institutional recall. First concrete slice supports one-shot reviewed civilian inspection developments: explicit current participant thresholds and/or exact active permission instance, rechecked at due boundary after reviews and negotiation resolution. Selection is not fulfillment. Only dedicated initially-zero outcome flags may change; no generated economic deltas, stock changes, project ratings, consent outcomes or unreviewed effects. No arbitrary event text or fabricated findings. Outcome visibility matches actor report audience and latency; pending/failed events and referee rationale remain referee-only. No automatic scheduling, retries or RNG.
- Tests cover eligible resolution, revocation, expiry guard, duplicate/stale selection, protected properties, delayed reports, hidden packets, replay and no resource effects. CI pending. General event framework deferred. Existing actor-led qualification remains deferred. NEXT: qualify S6, then S7 scoped cross-phase continuity. No narrative or SH44SER changes.

## S7 historical institutional continuity — first increment

- DONE (mechanical): PR #179 Tests 46050376066 and Chat runtime bundle 46050376059 passed. S6 qualified within its bounded event scope.
- WIP (CI pending): private catalog remember_from approves a distinct historical-memory transition (not same-project accounting). Completed replay-verified source, pinned source/target spec digests, same campaign revision, nonoverlapping dates, matching actor ID and label, explicit actor-local record selectors. Source projections enforce knowledge and report latency; selected communications, propositions, descriptive entities, developments, proposals, agreements and counterpart diplomatic histories remain dated historical snapshots. Target authored baseline and fresh commitments unchanged. No resource inheritance, authority renewal, cross-actor transfer or new world facts. Existing model packets, private briefing and full recall carry immutable scoped memory; no new store. Local verification checks linked digests; retain original source and catalog for full provenance. No automatic carry across further phases or successor identity assumptions. Same-project accounting unchanged; modes mutually exclusive for this slice. CI pending. NEXT S8 integrated grant/inspection qualification; author-led play deferred. No narrative or SH44SER changes.

## S8 integrated grant/inspection qualification

- DONE (mechanical): PR #183 merged; Tests 46051003666 and Chat runtime bundle 46051003661 passed. The earlier WIP note below is historical.

- DONE (mechanical): PR #181 Tests 46050657252 and Chat runtime bundle 46050657273 passed. S7 qualified in its historical-memory scope.
- WIP (CI pending): public synthetic grant-inspection-rehearsal extends the existing independent funding fixture with two reviewed inspection scopes, explicit inspection outcome/report binding, delayed council reporting, material communication, private diplomacy and descriptive establishment. Four turns; same frozen opening branches into cooperation, revocation with redirected funding, and refusal with retained funds. Scripted independent faction exchanges exercise disputed claim/correction, evidence-based assessment, private intent, counterproposal, actual consent, scheduled outcome, delayed observation, independent grant settlement, subsequent capacity investment, rejection atomicity, replay and hidden information. No new generic mechanics. Inspection completion is not a finding or automatic grant authorization; alternative grant decisions are deliberate script choices, not hard-coded rules.
- Qualification is mechanical only; no independent LLM competence or author-led gameplay claimed. S7 historical memory has separate qualification; no cross-phase extension required for this episode. CI pending. After qualification, consolidate plan status and prioritize author-approved content, private delivery/compilation and actual player-led rehearsal when authorized. Full-stack remains deferred. No narrative or SH44SER changes.


## ST-A — Conflagration draft migration (2026-11-27)

- WIP (CI pending): all seven v7 scenario specifications now reside under `scenarios/sh44ser/conflagration/`; each imported Git blob matches the original archive exactly. 25 bound dated faction profiles plus one unbound WPC candidate retained. Inventory indexes eight campaign groups with Hexaday catalog-only; all seven playable-episode drafts remain draft-unreviewed and selection remains blocked. No new schema or loader. See the campaign README for exact baseline identities.
- Connector preflight verified eight pinned source file Git blob hashes against retrieved bytes and 15 unique Markdown evidence headings, without copying source prose into public Git. Actual Python compilation of the pinned inputs remains pending; no claim of compiled or reviewed registration.
- Raw regression coverage added for all 25 selectable perspectives, draft gate, terminal replay and the archived Fallout/RWF divergent routes. CI pending. Next ST-B: reconcile remaining dated roster questions, source-backed compilation and review scenario-specific objectives; ST-C interaction refinement; ST-D collective mechanical and independent LLM qualification; ST-E portable delivery. Author-led strategic play remains deferred; full-stack remains deferred. Do not block independent implementation on those gates.


## ST-B — dated faction grounding (2026-11-27)

- DONE (mechanical): ST-A PR #197 Tests 46056192319 and Chat runtime bundle 46056192199 passed. All seven raw scenario configurations and 25 selectable perspectives covered. Pinned-source compilation remains separate.
- WIP: clarify dated opening conditions and delegated authority across all seven specifications. Distinguish pre-Charter RWF from later authority, local Adherents from later institutional roles, religious delegations from sovereign governments, claims administration from adjudication, and planned from operational technology. Preserve native mechanics and opening resource values. The Arabian religious delegation priority ordering is an illustrative design choice, not a canonical historical claim.
- No new roster membership or scenario registration approved. Prior author-approved global roster recovery and reconciliation remain pending; WPC candidate stays unbound. CI and actual pinned-source compilation pending. Next complete source-backed verification and review differentiated objectives before ST-C.


## ST-B — collective draft source compilation

- DONE (mechanical): PR #199 Tests 46056582958 and Chat runtime bundle 46056582918 passed; dated context and authority refinements qualified. Mechanical state and faction identities preserved.
- WIP (CI pending): add one reusable draft-catalog compilation entry point over existing compiler, inventory and perspective checks. Validate every draft before creating a new private output directory, write snapshots and digest report, reject reviewed entries, traversal, identity mismatch, missing/tampered source and existing output. No source bytes in outputs or public CI. Synthetic evidence tests replace both source identity and bytes and exercise all seven real draft shapes and 25 opening perspectives. This does not establish actual canon compilation or bypass reviewed selection. No new schema or engine mechanics.
- Prior roster recovery did not establish a complete author-approved global phase roster. Retain illustrative regional actors; do not silently activate WPC or assume wider membership. Continue ST-C with distinct regional interaction choices independent of unresolved global roster. Actual canonical compilation remains pending because local network access is unavailable and connector source bytes have not been transferred into the Python runtime. No requirement for a separate repository or user-side execution; keep this as an explicit unresolved delivery dependency rather than claim completion.


## ST-C — regional interaction slices

- DONE (mechanical): PR #200 Tests 46057775523 and Chat runtime bundle 46057775397 passed. Actual canonical compilation remains pending; synthetic compilation is not canon verification.
- WIP (CI pending): extend five remaining regional drafts with scoped communications, report-bound propositions, private diplomatic history and bounded descriptive establishment. Add explicit consent for aggregate procedural review in Mainlander Ingress, voluntary consultation permissions in Purge and Agreement, and exercise-specific reporting latency. Review completion is not adjudication, disclosure of personal records, funding entitlement or ratification. Existing Fallout and RWF slices retain their earlier mechanics. Added scoped communication and accepted/revoked/refused review regressions. All scenarios remain unreviewed; no new engine code or vault edits. Next qualify CI and broaden contrasting decision routes before ST-D.


## ST-D — contrasting campaign outcomes

- WIP (CI pending): add scripted full-horizon divergent routes for Disaster Response, Mainlander Ingress, Reconstruction, Purge and Agreement, complementing existing Fallout and RWF routes. Exercise resource opportunity costs, multi-axis bottlenecks, independent consent, withheld assent and prerequisite failure; verify deterministic replay. No new mechanics or scenario changes. Mechanical tests do not qualify independent LLM judgment, pacing or author acceptance. Actual pinned-source compilation and reviewed registration remain separate pending gates.


## ST-D — contextual decision presentation

- DONE (mechanical): PR #204 Tests 46058180782 and Chat runtime bundle 46058180841 passed. Contrasting scripted outcomes cover all seven episodes.
- WIP (CI pending): derive a read-only decision brief from the existing actor-local observation and institutional recall. Include ordered own goals, current/stale reports, changes, deadlines, pending orders, project bottlenecks, recent claims and decisions, unsettled propositions, negotiation, and supported options. Shared-budget warnings distinguish individually feasible orders from collectively unaffordable alternatives; no reservation or forecast. Expose `decision-brief SESSION` through existing private play CLI. Full briefing and memory remain authoritative projections; no new state, pacing effect, consent, or model policy. Actual literary presentation and independent faction decisions remain unqualified; canonical compilation and reviewed registration outstanding.


## ST-D — contextual moderation integration

- PR #206 Tests 46058428321 passed; bundle 46058428290 was pending at inspection.
- WIP (CI pending): expose referee-only `faction-brief` using the original faction packet and derived decision support. Integrate player contextual briefing and independent faction deliberation into Chat facilitator instructions for batch and sequential exchanges. Preserve response and checkpoint compatibility; regression covers scope, delayed communication and accepted original packet response. No new decision policy or claim of independent LLM competence. Next portable delivery and actual source-backed qualification; broader roster remains unresolved.


## ST-E — offline private opening delivery

- WIP (CI pending): export reviewed private openings for selected scenarios and eligible perspectives via the existing private start/verify gates, without source bytes. Companion ZIP pins engine revision, catalog digest and verified session digests; restore fresh standard single-perspective sessions offline using the existing runtime and private-play commands. Reject drafts, external image assets, mismatched revisions, unexpected archive members and overwrite. Trusted operator controls authorization; hashes are integrity checks, not authentication. Synthetic reviewed fixture covers export and offline restore. Real Conflagration remains draft-unreviewed; actual canonical compilation and author acceptance pending. No public workflow publishes private packages. Existing public runtime artifact format unchanged.


## ST-E — source-free strategic session lifecycle

- DONE (mechanical): PR #209 Tests 46058764015 and Chat runtime bundle 46058763993 passed.
- WIP (CI pending): export all seven episodes and 25 perspectives using a temporary explicitly synthetic reviewed catalog; remove source catalog and owners before restoring. Exercise confirmed deliberate inaction, independent packet routing, turn advancement, save/reload, contextual briefs, terminal replay and pacing for every opening. This qualifies transport and session lifecycle, not LLM behavior. Tighten offline manifest validation. Actual canonical compilation, actual reviewed registration, real private campaign export and experiential acceptance remain outstanding. Do not expand generic mechanics merely to defer those gates.


## ST-F — runner-owned resource acquisition and actual delivery (P0)

- DONE (mechanical): PR #211 Tests 46058970581 and Chat runtime bundle 46058970628 passed; synthetic offline lifecycle across 25 perspectives qualified.
- WIP: runner-only selective acquisition manifest enumerates exact pinned files and use sites across catalog specs, faction property references/evidence and reviewed image maps. Verify acquired bytes through the existing source reader. No vault-side workflow, whole-corpus import, new compiler, or public private artifacts. Actual transfer remains a separate blocker; manifest generation does not resolve it by itself.
- NEXT: obtain exact required bytes through an authorized provider in the runner execution environment, compile all seven actual drafts, reconcile review/roster gates, export authorized private campaign, execute independent LLM qualification and author acceptance as directed. Use additional canon during simulation only as context with pinned provenance; material state changes require existing adjudication. Full-stack deferred. No new generic gameplay mechanics unless demonstrated need.


## ST-F — optional authenticated GitHub acquisition

- DONE (mechanical): PR #213 Tests 46059578612 and Chat runtime bundle 46059578654 passed.
- WIP (CI pending): optional network-enabled GitHub contents API provider in runner, explicit repository allowlist, pinned file request, bounded response, no redirects, existing blob verification and private exclusive owners export. Synthetic transport test checks authorization, mismatches and identical compilation. No vault workflows or new compiler. No live credential or network available in current Chat runtime; actual canonical compile remains blocked here. Existing connector and local Git providers remain valid. Do not treat synthetic transport as live qualification.


## ST-F correction — separate provenance from mechanical rehearsal

- Author direction: canonical verification is preparation/review, not an inherent runtime requirement for self-contained configurations. Do not block gameplay qualification on connector transport. Existing reviewed selection and distribution gates remain unchanged.
- WIP (CI pending): explicit `rehearse` command for draft-unreviewed self-contained specs; reuse existing session initialization, literal profile validation and adjudication. No source reads, invented numeric values or evidence digests. Mark session and player briefings unreviewed-rehearsal; reject external assets, reviewed context, presets and continuity. All 25 actual draft perspectives covered by regression. Actual source verification remains pending for reviewed registration, not rehearsal. NEXT: independent LLM play using actual draft configurations; review and distribute separately. No vault changes.


## ST-G — rehearsal-driven strategic presentation refinement

- DONE (mechanical): PR #216 Tests 46060375760 and Chat runtime bundle 46060375996 passed. Actual runtime artifact 15228203177 acquired, verified and used for the four-turn Mainlander Ingress rehearsal; reported terminal outcome Fiji reception 3/3, claims 2/3, credits 0. Single facilitator role separation is not independent model isolation or author UAT. Author explicitly defers UAT until later.
- WIP (CI pending): derive hard project horizon bounds and conditional unchanged-capacity progress, distinguish investment effect from feasibility, surface authored diplomatic alternatives and explicitly distinguish ordinary waiting from consequential inaction. No adjudication, state or pacing changes. Add actor-local regression tests; next exercise revised brief in contrasting actual rehearsals, review remaining roster and scenario assumptions, then prepare reviewed registration and distribution. Canonical verification is parallel preparation, not a gameplay gate. Full-stack deferred until author acceptance. Avoid generic engine expansion without demonstrated need.

## ST-H — Opportunity Latitude (WIP)

PR #218 Tests 46061366226 and Chat runtime bundle 46061366194 passed. Implement shared policy and strategic session initialization/override, preserve legacy balanced default, expose actor-local modeled project closures and facilitator guidance in player briefing and decision brief. No changes to mechanics, probabilities, faction choices or terminal conditions. Novel mechanical effects still require existing validated mechanisms or separate reviewed implementation. Test setting integrity and mechanical neutrality; CI pending. Next exercise contrasting recovery routes and classify objective/terminal failure only where supported. Author UAT deferred.

## ST-I — Bounded recovery assessment (WIP)

Expose actor-local modeled alternatives, conditional diplomatic options, scope of project closure, and novel proposal policy through the existing decision brief. Keep mechanical effects subject to existing adjudication; all latitude levels retain identical options. A closed project route may permit mitigation; no known route is not proof of terminal failure. Ended sessions expose no recovery actions. Tests exercise actual Mainlander Ingress missed window, neutrality and read-only state. CI pending. Next qualify contrasting recovery choices; broader objective/terminal proof and genuinely novel mechanical proposals remain outstanding. Author UAT deferred.

## ST-J — Objective outcome qualification (WIP)

PR #224 merged; Tests 46063996183 and Chat runtime bundle 46063996270 passed. Classify actor-local objective outcomes using current reports and proven monotone project progress bounds, independently of Opportunity Latitude. At configured scenario end, classify current reported objectives as achieved or failed; stale and unknown reports remain unconfirmed. No early termination, no inference of global failure from unmet objectives, no changes to adjudication. Regression tests cover actual missed project windows, partial objectives, upper/lower thresholds and stale terminal reports. CI pending. Next: one-shot institutional deadline proofs and contrasting recovery rehearsals; novel proposals remain subject to existing adjudication. Author UAT deferred.

## ST-K — Institutional deadline outcomes (WIP)

PR #226 merged; its CI failed on the narrative compact GM context missing opportunity_policy, not on the strategic objective tests. Narrative thread owns that regression. Extend objective assessment to validated one-shot institutional agreements, including transitive failed prerequisites, using only current reports of agreements to which the actor is a signatory. Preserve independent objectives, consent and configured termination. Regression tests cover actual Purge missed safeguards and dependent claims, unrelated local relief, and stale prerequisite evidence. CI pending. Next qualify contrasting recovery choices and avoid speculative early terminal failure. Author UAT deferred.

## ST-L — Advisory strategic proposal planning (WIP)

PR #227 merged; Tests 46070113525 reported only the existing narrative compact GM context error. Add revision-bound planning exchange for actor-visible combinations of modeled actions, diplomatic options and unresolved novel ideas, with no effects or automatic sequencing. Preserve legacy single-action interpretation and confirmation. All latitude settings permit identical supported actions; initiative differs. Reassess and confirm each step through existing commands. Tests cover neutrality, stale exchanges and invalid steps; CI pending. Next qualify actual creative recovery through existing mechanisms and determine whether any specific new mechanic is warranted. No generic effect writer. Author UAT deferred.

## ST-M — Contrasting creative recovery qualification (WIP)

PR #229 merged; Tests 46070510150 and Chat runtime bundle 46070510156 passed. Qualify the actual Mainlander Ingress draft through the advisory planning interface, early assistance negotiation, fresh confirmation of the funded investment, and full terminal replay, contrasted with independent refusal. Exercise identical confirmed decisions under all three Opportunity Latitude levels. These are scripted regression routes, not independently deliberating LLMs or author UAT. CI pending. If these pass, prioritize actual facilitator rehearsals and scenario preparation/content delivery over further generic recovery abstractions. Novel effects outside existing mechanics still require a specific demonstrated need and reviewed adjudication.

## ST-N — Scenario preparation diagnostics (WIP)

PR #230 passed Tests 46070851549 and Chat runtime bundle 46070851585. Consolidate resource discovery, roster inspection, source-independent opening rehearsal, optional compilation and reviewed opening checks into a read-only preparation report. No automatic review or new validation framework. Tests cover seven drafts and 25 perspectives, missing sources and broken specifications. CI pending. Next use the report to prepare actual reviewed content and simplify campaign delivery; independent LLM rehearsal and author UAT remain distinct.

## ST-O — Faction roster review (WIP)

PR #232 merged; CI not yet confirmed. Extend preparation diagnostics with selectable perspectives, default roles, objective IDs, strategy presence, profile compilation status, unresolved and hypothetical properties, source-dependent properties and unbound profiles. Reuse compile_profile; no automatic admission of candidate organizations or authority. Tests cover actual drafts and WPC as an unbound candidate. Next: guided scenario authoring using existing schema examples and actual content review, not new mechanics. CI pending.

## ST-P — Guided scenario authoring (WIP)

PR #234 merged; CI was pending at inspection. Add explicit LLM authoring instructions, existing economic/institutional schema examples, and isolated candidate review via scenario_preparation. Candidate must include explicit assumptions and eligible perspectives; no catalog writes or promotion. Tests cover existing economic/institutional examples and unsupported or incomplete candidates. CI pending. Next use this workflow for actual campaign content review and delivery rather than add more authoring infrastructure. Independent LLM rehearsals and author UAT remain separate.

## ST-Q — Conflagration content review and chronological presentation (WIP)

PR #236 merged; CI pending at inspection. Inspect all seven actual configurations, record their episode-specific decision tensions, partial success and calibration assumptions in the campaign content-review document, and order the inventory chronologically. Keep Hexaday context-only and WPC unbound. Do not alter balances, objective thresholds or faction participation without an evidenced need. Review is configuration-grounded, not renewed canonical source verification or author approval. Next: practical campaign discovery and standalone draft distribution, then reviewed registration after source and author approval. CI pending.

## ST-R — Campaign discovery (WIP)

PR #238 merged; CI pending at inspection. Add `private discover` to expose fresh standard verified openings, eligible perspectives, dates, turn counts, and explicit rehearsal/reviewed modes. Keep context-only groups and blocked entries visible, omit referee data, and preserve source gates. Tests cover actual seven episodes, 25 perspectives and missing sources/specifications. CI pending. Next package the self-contained draft campaign for offline play without relaxing reviewed distribution gates.

## ST-S — Offline Conflagration draft delivery (WIP)

PR #239 merged; CI pending at inspection. Add a campaign-specific launch artifact to the existing pinned runtime workflow. Reuse the exact tracked source ZIP and checksum; supply a dedicated offline launch guide and exercise all seven episodes and 25 perspectives through terminal abstention and verified checkpoints in an extracted runtime without owner mappings. No private vault bytes, no automatic reviewed status and no new archive format. This is a full runtime with a Conflagration-specific entry point, not a physically minimal campaign-only binary. CI pending. Next obtain the actual successful artifact and perform facilitator qualification; reviewed distribution and author UAT remain separate.

## Multi-phase institutional memory checkpoint

PR #246 merged; Tests 46084860762 and bundle 46084860783 passed. Explicit prior-origin selectors retain original dated historical records over multiple unreviewed episodes. Referee-only independent model-faction selectors use each actor's own observation; player preview excludes them. Version 2 lineage records multiple origins while preserving version 1 verification and reviewed carry restrictions. Tests exercise three actual episodes, private information isolation and target baseline. CI pending. Next campaign progression presentation; no automatic retention, no UAT gate.

## Campaign progression presentation checkpoint

PR #247 merged; its CI was pending at inspection. Add read-only `private progression INVENTORY SESSION` using verified actor observation, campaign discovery and transition preview. Filter to later available draft episodes after source completion, expose fresh perspective choices and historical selection eligibility, observed objective outcomes and retained origin references without model-faction data. No automatic transition or scoring. Tests use actual Mainlander Ingress completion. CI pending. Next review provenance delivery and campaign-wide mechanical qualification; UAT deferred.

## Reviewed delivery preparation checkpoint

PR #247 passed Tests 46085131305 and bundle 46085131340; #248 Tests 46085256924 passed, bundle 46085256894 pending at inspection. Add digest-bound author review packets and selective private staging using the existing draft compiler and reviewed opening validator. No actual approval assumed, no public inventory edits, no raw source bytes in packet or package; reject unreviewed sessions in reviewed archive reader. Synthetic evidence regression verifies approval binding, isolation and export. Actual canonical bytes and author sign-off remain separate outstanding tasks; UAT deferred. Next resolve available pinned sources and consolidate remaining implementation priorities, including bounded additional system coverage. CI pending.

## 2044 industrial readiness checkpoint

PR #250 passed Tests 46085497192 and bundle 46085497252. Inspect later SH44SER manufacturing sources and Great War/Solo City README: Great War has deity/Event/Time! semantics incompatible with direct faction-turn reuse; Solo City is primarily narrative. Select a separate Melanesian Production Accord draft, four national perspectives, six 30-day turns, constrained readiness investments and voluntary transfers. Source roles pinned to SH44SER dda318e8; all mechanical values hypothetical. No new mechanics, no native game port, no actual manufacturing or technology-diffusion claim. Regression exercises four terminal routes and Fiji investment versus reserve. CI pending. Next examine specific industrial interdependence gap only if demonstrated; UAT deferred.

## Industrial interdependence checkpoint

PR #252 passed Tests 46089515277 and bundle 46089515267. Add optional cross-faction project milestone prerequisites using existing monotone project progress; reject cycles, invalid thresholds, hidden or delayed milestone reports. Resolve against pre-project interval values, preserve local Shortfall, expose separate dependency status in actor-local decision support. Fiji chassis readiness now depends on Inguria certification and Caledonia refining milestones. Tests cover blocked funding-only route, prerequisite clearance, ordering and validation. No physical supply-chain simulation or automatic consent. CI pending. UAT deferred.

## Technology access and dependency integration checkpoint

PR #253 merged but Tests 46091184045 and bundle 46091184030 failed: runner scenario allowlist omitted project_dependencies (391 tests, one failure/two errors). Correct allowlist and include dependency/permission terms in same-project continuity signature. Add optional project_permissions linking exact existing bilateral terms to sponsor projects, evaluated at resolution after expiry; show actor-local permission status separately from capacity and milestones. 2044 Fiji requires a temporary non-sensitive chassis licence. Regression tests exercise unanswered/rejected/accepted/revoked/expired terms, invalid sponsor and duplicate references. No automatic access or new technology subsystem. CI pending; author UAT deferred.

## Integrated industrial qualification checkpoint

PR #255 merged; CI pending at inspection. Correct expiry boundary so completed work is credited when a licence covers the entire preceding interval, without granting access after expiry. Exercise the actual six-turn 2044 draft with five scripted routes (cooperation, refusal, no refining funding, revocation, earlier expiry), full verified checkpoints, independent faction commands and terminal objective assessment. Expected Fiji milestones respectively 4, 0, 0, 1, 3; not observed results until CI passes. No additional mechanics. Next consolidate the active roadmap and stop generic development where no concrete gameplay need exists; actual canonical compilation, author approval and UAT remain separate.

## Canonical batch preparation checkpoint

PR #257 Tests 46091990119 and bundle 46091990128 passed; #258 Tests 46092150169 and bundle 46092150146 passed. Actual pinned-source connector preflight at runner main b059ba2ac5bdcaf4e7143968e5648c18726ce0d1 retrieved all nine referenced files and found all sixteen distinct referenced headings across both inventories. This is not Python compilation: local environment cannot resolve GitHub and connector bytes have no direct runtime handoff. Add private batch command reusing authorized acquisition, verification, draft compiler and review packet, with deduplicated retrieval and failure cleanup; tests synthetic. Actual compiled canonical snapshots remain outstanding pending authorized runtime transport. No approval, vault modification or publication. No generic expansion recommended. CI pending.

## Great War initial native rehearsal

Source revision da7e1140e92d5450fd82393acc2a15a3ff36a037. Bounded illustrative two-Deity regional Event pool with seeded hands, complete Event then optional Tap then Time!, native mapped PL bands, hidden tableau, revelation/removal, public recharge and depletion, actor-local view, revision-bound commit and deterministic replay. No fixed faction turns or annual RP. Placeholder map, cards, identities and one symbol per year are not canonical. No PR, combat, nation simulation or scoring. CLI pilot and tests added; CI pending. Next provide legal choice enumeration and independent model exchange; integrate discovery and packaging only after native pilot verification. Author UAT deferred.

## Great War Deity decision exchange

#262 Tests 46093279364 passed; bundle 46093279381 pending at inspection. Add legal Event/Tap enumeration against the actual resolver (including just-created hidden Fount), scoped decision packets and exact indexed responses, stale rejection and recent public Plays. Eight seeded scripted full-horizon routes test legal actions, private scope, replay and rejected choices. No arbitrary fallback for unplayable required cards. Next integrate general discovery and offline delivery. No new numerical rules. CI pending.

## Great War discovery and delivery checkpoint

#263 Tests 46093407351 passed; bundle 46093407340 pending at inspection. Integrate native Great War discovery into existing bundled strategic catalog (three campaigns, nine episodes, 31 perspectives; SH44SER alone remains eight/29). Native descriptive profile exposes Event-driven Time! and state-summary conclusion, not fixed Turns or scored victory. Select opening actor explicitly; keep actual active Deity unchanged. Extracted offline bundle smoke test starts, obtains an active packet, commits a legal choice and describes profile. Update launch guidance; no new mechanics or canonical registration. Next add authored Deity motivations and contextual choice consequences, then assess native persistent commitments. CI pending.

## Great War contextual decision support

#265 Tests 46093638618 passed; bundle 46093638613 pending at inspection. Add hypothetical private Deity motivations and exact immediate consequence assessments using the existing resolver. Verify own PL scope, public Fount changes, timing and unchanged legal choices under altered motivations; no behavioral mandate or predictive scoring. Next assess persistent divine commitments against native source rules. CI pending.

## Great War persistent Event checkpoint

#267 both CI workflows passed. Native Event grammar supports face-up commitments, regional Prominence requirements, Time! triggers and voluntary/hostile termination, but exact card effects and PR calibration remain WIP. Implement illustrative regional Experiment lifecycle (two Time! advances or own conclusion Event), public tableau/history, immediate choice assessments and deterministic replay. No canonical numerical effects, PR, VP or Embodiment mechanics invented. Rehearsal-specific duration and card pool are hypothetical. CI pending. Next assess meaningful native neutral-world Event mechanics rather than invent unratified divine costs.

## Resource writer audit checkpoint

#286 Tests 46097890297 passed; bundle 46097890241 pending at inspection. Inspected runner advance, negotiation settlement, event generator protection, actor-local observation and private continuity. Existing economy stocks already reject scheduled/conditional/generated external writers; settlement checks gross debits before applying net changes. Found civic conditional Event bypass: governed aid/credit, consent and outcome fields could be modified without their fulfillment rules. Reject those writes at scenario validation; defensive nonpositive stock checks; regression tests for all seven fields. Keep ordinary scheduled legacy outcome additions unchanged. Existing private economic continuity requires identical accounting signature and complete literal mapping, not general historical flows. Accepted negotiations do not reserve balances; FIFO and sorted proposal resolution remain explicit legacy policies, not simultaneous Great War allocation. Next source-grounded Great War opening and minimal resource contract; no PR calibration or new resource database yet. CI pending.

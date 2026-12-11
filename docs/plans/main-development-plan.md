# Development plan: main — bounded CO integration

> Phase 4 artifact for a separate, user-reviewed execution session. Requirements ledger: `/Users/kitrok/projects/age-simwar-runner/docs/plans/main-plan.md`. Compile against current main `dcfbcca0dc1d961bc210af017403a525c24f449b`; the original `d9067762b63636edba496b1b97c825e9f5631d1b` snapshot is historical. This artifact authorizes no implementation during planning.

## Overview

Add a thin, opt-in AGE-owned boundary for fresh Pivoton and GM packets, closed responses, and recoverable transport using the existing native Prime and Narrative authority. Prefer installed direct `codex exec` as a candidate, with scoped manual input/output transfer when effective confinement cannot be tested while preserving native hooks. Deliver only bounded offline implementation, synthetic tests and usage documentation in a later execution session. Separate role invocation/input evidence, actual process-access evidence, live model behavior and experiential acceptance. No scheduler, persistent orchestration database, new compiler, generic framework, creative subsystem, external edits or new dependencies.

## Assumptions

1. All planning phases and the current lead model were approved; four independent slices were completed, spot-checked, APPROVED, merged and seeded into the ledger. No new spec or repeat planning gate is needed. (user confirmed)
2. Execution requires separate user review of this plan before kickoff. Live inference, gameplay, HA.3/current-engine qualification and experiential review are outside execution authorization. (user confirmed)
3. The baseline is current AGE main `dcfbcca0dc1d961bc210af017403a525c24f449b`, with an empty merge-base diff and no adapter implemented. Initial snapshots are evidence, not current implementation. (user confirmed)
4. Installed help supports stdin `-`, `--output-schema`, `--ephemeral`, `--sandbox read-only` and `--output-last-message`; reviewer observed CLI `0.171.0-alpha.13.2`. Effective framing, hook behavior, environment/tool exposure, provider/model/schema runtime behavior and access denial are not established by help. (unverified)
5. A usable no-inference enforcement interface may be unavailable or insufficient. Manual transfer with explicitly cooperative separation is an accepted branch; no new architecture decision is required to select it. (user confirmed)
6. Actual economical hosted model/effort availability, provider, current usable allowances and independent model contexts require a later approved live gate. Recovery records one writer-pane UI observation of weekly allowance at 2%; five-hour allowance is unknown, and this is no live-budget approval. Development policy identifiers do not establish gameplay availability. (unverified)
7. Existing admitted native checkpoint/Prime sidecar/library must be pinned together. Generic profiles/shared supplement and source reconciliation already exist; this increment does not grant admission, new source retrieval or another sidecar. (user confirmed)

## Success criteria

- [ ] Five scoped tasks complete in dependency order with passing offline verification and independent QA after each phase; every ledger row remains traceable, including explicit live deferrals.
- [ ] Pivoton receives verified public facts, its own Properties, valid choices/freeform intent and revision-bound facilitator-accepted prose. GM receives actual intent, its private projection and only the existing selected imperative Prime packet.
- [ ] Closed responses are bound to run/exchange/role/native revision/exact packet digest/unique attempt and rejected before authority use on invalidity, replay or mismatch. Trusted facilitator review remains required for consent, actual words, Safety/source grounding, native feasibility and final prose.
- [ ] Private request/attempt/raw response/reviewed accepted proposal survive before settle and native progression. Offline recovery inspects actual receipts and revision without automatic resend, redraw, duplicate mutation or synthetic advance.
- [ ] Independent invocation/input checks and enforced-access checks have distinct results. Each canary surface is denied, accessible or not-tested; any unproved secret-bearing boundary selects scoped manual transfer or stops automation.
- [ ] Current generic profiles/reconciliation and frozen Second Whistle/Seal controls regress cleanly, originals remain byte-identical, and synthetic paired closings/backups replay. No live or experiential qualification is claimed.

## Boundaries

- **Always:** Read `PLAN.md`, `PLAN_NARRATIVE.md`, `00_Meta/CONTENT_HANDLING.md` and relevant current native contracts; preserve source pins, scoped facts, freeform intent, actual player decisions and provider requirements. Reconcile files, receipts and job state after interruption. Preserve existing native hooks and workspace `no_hooks=true`, which skips package hook injection only.
- **Ask first:** The lead obtains user review before separate kickoff and routes genuinely missing decisions with the full question, numbered suggested choices and reason. External changes, new sources/admission, paid calls, model substitutions, changed cost or any live gate require separate authorization. Completed planning approvals are not asked again.
- **Never:** Implement during this planning session; infer/play a game under this plan; dispatch a live role-call task; push, open a PR, deploy, edit external trees, grant vault/MR access, clone, delete branches, modify global/hook configuration, use native spawning or nested CLI workers, add a production dependency, or silently retry paid work. No native NPC agents, extra GM perspective, Strategic, service/UI or Grand Tactical work.
- **Writes:** Later execution edits only AGE in the kickoff-created isolated worktree, never the primary checkout, and retains local conventional commits for package acceptance. Do not rewrite history without explicit authorization. Synthetic runtime files use disposable temporary directories; any future private runtime records stay outside Git/public CI in separately authorized private storage. No commit is made by this planning task.
- **User only (external):** Any provider/allowance observation, future private source access or later publication belongs to the user/authorized operator. There are no external-system mutation tasks or external repository grants here.

## Repos in scope

| Repo | Path | Base ref | Access | Role |
|------|------|----------|--------|------|
| AGE | `/Users/kitrok/projects/age-simwar-runner` | `dcfbcca0dc1d961bc210af017403a525c24f449b` | edit | primary |

`/Users/kitrok/codex-team-orchestration` is an installed read-only non-Git tool tree, not an edit or handoff repository. Its relevant hashes are below. The routing snapshot is read-only run metadata. No vault or Meta-Researcher checkout is in scope.

## Execution contract

### Canonical identifiers

| Name | Value | Source |
|------|-------|--------|
| Current AGE baseline | `dcfbcca0dc1d961bc210af017403a525c24f449b` | `docs/plans/_context/co-integration/current/main-meta.txt:5-6` |
| Sole Narrative queue | `PLAN_NARRATIVE.md` | `PLAN_NARRATIVE.md:7` |
| Prime policy | `imperative` | `docs/narrative-v70-codex-orchestrator.md:28-36`; approved brief |
| Pivoton native actor | `pc` | `age_runtime/mythos/prime_exchange.py:46-47` |
| Package root | `/Users/kitrok/codex-team-orchestration` | supplied brief |
| Requirements ledger | `/Users/kitrok/projects/age-simwar-runner/docs/plans/main-plan.md` | supplied brief |
| Routing policy | `/Users/kitrok/.agents/codex-team/plans/plan-cvqgdhwz/model-routing.json` | supplied brief |
| Routing policy SHA256 | `8157d306aa87eaec84a7e41d1dfea3b3b7c5d94abd44a8638a36649280a4e99b` | supplied snapshot, hash checked during compilation |
| Workspace package-hook setting | `no_hooks=true` | `docs/plans/_context/co-integration/recovery.md:15-17`; approved brief |

Run/exchange/attempt identifiers and the admitted checkpoint/sidecar/library pin are real runtime inputs checked at entry, never fabricated constants. Keep the existing native `prompt_digest` distinct from the transport digest of exact delivered payload bytes. Define the digest preimage explicitly without a self-referential digest field; the response envelope echoes its digest and the other binding fields.

### Conventions

- Reuse Python stdlib, subprocess argument lists without a shell, JSON and current unittest patterns. New Python/test names use snake_case, documentation uses kebab-case `.md`, and the two closed schemas use `.schema.json`. No naming exceptions or extra dependencies are needed.
- New files named in task scopes are proposed deliverables, not claims that an adapter already exists. Existing native files are reference dependencies unless explicitly in an edit scope.
- Comments explain what or why in one line; longer rationale belongs in usage documentation. No ticket, plan, task or ledger identifiers in implementation code, comments, filenames, tests or fixtures.
- Synthetic tests use temporary checkpoint/sidecar/library copies and harmless canaries. Private source bytes, hidden decks, raw prompts/responses, terminal contents and credentials never enter Git or public CI. Reports record surface results and source pins, not actual environment/config values.
- Commands below run from the AGE execution worktree. `PYTHONDONTWRITEBYTECODE=1` prevents incidental bytecode. New test modules are created by their named tasks before those commands run. Existing focused modules require no inference or optional Codex installation.

## Requirements trace

| Ledger id | Outcome |
|-----------|---------|
| R-1 | B1, B2 — thin AGE boundary only |
| R-2 | A1, C2 — read-only installed tree; no external edits/grants |
| R-3 | B2, C2 — bounded transport; excluded architecture remains excluded |
| R-4 | A1 — current installed evidence and safe no-inference drift check |
| R-5 | A1, B2 — direct exec candidate, schema/ephemeral limits, manual branch |
| R-6 | B2, C1 — fresh sequential invocation/input contract; actual independent model qualification Deferred below |
| R-7 | A1, C2 — record known/unknown settings; live model/provider/allowance gate Deferred below |
| R-8 | B1 — public packet plus PC-owned Properties and accepted prose |
| R-9 | B1, B2 — intent, private projection, selected-only imperative packet |
| R-10 | B2, C2 — facilitator review, native results, closing pair and recorded prose edits |
| R-11 | B1, B2, C1 — exact identity/digest binding and rejection |
| R-12 | B2, C1 — native prepare/settle/synchronize; pending preservation |
| R-13 | B2, C1 — durable accepted proposal, real receipts and paired replay |
| R-14 | B1, B2, C1 — explicit optional decisions; consent/legality separate from schemas |
| R-15 | A1, B2, C1 — selected boundary and per-surface synthetic access results |
| R-16 | A1, B2, C1, C2 — scoped manual transfer or stop when confinement is unproved |
| R-17 | B1, B2, C2 — private records outside Git; pinned scoped provenance |
| R-18 | B2, C2 — development lifecycle never a gameplay transaction |
| R-19 | C1 — two synthetic role packets/fake responses; evidence limits |
| R-20 | C1 — interruptions, originals, duplicate prevention and paired replay |
| R-21 | Deferred — preserve exact historical controls; current-engine HA.3 qualification separately owned |
| R-22 | Deferred — actual source/profile Safety ruling before any future live commitment |
| R-23 | Deferred — bounded live trial, exact starting pair and all budget/stop constraints retained |
| R-24 | Deferred — actual play, independent experiential assessment and author UAT |
| R-25 | C2 — sole queue and opt-in scope preserved |
| R-26 | A1, B1, B2, C1, C2 — evidence labels, provider requirements and interruption reconciliation |
| R-27 | C2 — preserve completed independent planning/validated findings; validate handoff, no repeat slice review |
| R-28 | A1, C2 — supplied routes, tmux/lifecycle and serial execution |
| R-29 | C2 — full visible questions and separate user review; no inferred approval |
| R-30 | A1, C2 — planning-only artifact now; later isolated execution, no publication/config edits |
| R-31 | C2 — already-completed planning authorization evidence; keep lead model, no new planning gate |
| R-32 | B2, C1, C2 — current host/generic profiles/shared supplement/reconciliation and guidance |
| R-33 | A1, B2, C1, C2 — preserve native hooks and package no_hooks setting |
| R-34 | C1, C2 — context/input and access evidence separate; actual model qualification Deferred below |
| R-35 | B2 — existing libraries/admission/authority; no database/compiler/subsystem |
| R-36 | B2, C2 — allowance/error stop and exact outstanding-artifact recovery |
| R-37 | A1, B2, C1 — workspace-write dispatch cannot qualify scoped gameplay transport |
| R-38 | A1, B2, C1 — effective inherited environment/tool access must be tested |
| R-39 | B2, C1 — pin admitted pair; exclude alternate sidecar/provisioning |
| R-40 | B2, C1 — persist attempt/response/accepted proposal before settle/progression |
| R-41 | B1 — narrowly extract PC-owned Properties without referee leakage |
| R-42 | B1 — explicit revision-bound accepted prose in digest |
| R-43 | B1, B2 — closed role contracts and facilitator-owned native ingress |
| R-44 | C1 — dedicated bounded binding/recovery/access fixture matrix |
| R-45 | A1, C2 — only real Git worktrees in repository table; lead verifies exact no-inference kickoff preview |

## Done so far (from merge-base evidence)

- Current and initial merge-base comparisons are empty. No CO adapter is present in that diff. Intervening main changes are captured in `_context/co-integration/intervening-main.patch`; current host, generic profiles/shared supplement, admission and reconciliation are existing baseline capabilities.
- Four independent reviewers completed under the supplied mechanical route. Lead APPROVED all slices, validated/merged findings and seeded R-37–R-44: five High and three Medium. Per-slice findings were removed by the supplied cleanup helper. Their historical filenames in merged evidence are not outstanding files to recreate.
- Planning evidence for R-27/R-28/R-31 is complete through review/triage and this separate compilation. Preserve `CO-CLI-lifecycle.md`, `CO-Native-lifecycle.md`, `CO-Packets-lifecycle.md` and `CO-Fixtures-lifecycle.md` under `_context/co-integration/`. Those immutable reviewer reports retain pre-triage PENDING language; the merged APPROVE blocks and Phase 3 checkpoint are the later disposition. Planning roles have no execution task IDs or accept-task receipts.
- Slice 1 observed CLI `0.171.0-alpha.13.2`, exec help and an installed launcher dry-run emitting workspace-write. Static source shows parent environment inheritance. These establish neither denial nor provider/schema behavior.
- Slice 4 ran `PYTHONDONTWRITEBYTECODE=1 python -m unittest -v tests.test_prime_exchange tests.test_prime_host tests.test_prime_seal_host tests.test_creative_exchange tests.test_explicit_resource_fidelity tests.test_prime_profiles`: 24 passed. No new transport matrix, actual role model, OS containment, native HA.3/current-engine replay or live gameplay qualification was performed. Broader unittest discovery, root smoke commands and `tools/run_e2.py` were not run.
- During compilation, the lead appended one terminal UI observation to recovery: owned writer pane displayed `weekly limit: only 2% left`, recorded at approximately 21:20 PST on 2026-12-07. This supersedes recovery's earlier absence-of-observation statement; it is not a five-hour reading, billing guarantee or gameplay authorization. No exhaustion/error was recorded at that checkpoint. Preserve exact outstanding work and stop if exhausted.
- The lead added R-45 during compilation and recorded `docs/plans/_context/co-writer-correction.md`: installed `scripts/team.py:241-257` resolves every non-handoff repository row through Git, including read-only rows. The one-row AGE repository table is intentional; the non-Git package stays a tool dependency. The ledger now has 45 requirements. Lead final verification: both explicit-ledger validators printed OK and the exact no-inference kickoff preview exited 0; evidence is `docs/plans/_context/co-integration/kickoff-dry-run.txt`. The preview created no worktree, run manifest or model process, and its required --reviewed parser flag is not user approval for actual execution.

## Architecture / approach decisions

1. **Reuse native authority.** Facilitator holds the one admitted checkpoint/sidecar/library and one active native writer. Use `prime_exchange.prepare`/`settle`, `prime_host.synchronize`, existing reviewed reconciliation, backup/fork, native request validators and replay. Exclude exchange-time provision, reset/backfill and alternate sidecars. Do not add a registry to solve global uniqueness. Explicit quiescent mid-session opt-in remains separate from adapter execution.
2. **Two scoped packets and two closed responses.** Extract PC-owned attributes, skills, traits and pinned character profile narrowly from verified state. Do not pass the referee projection to Pivoton or refactor public projections broadly. Accepted public prose is explicit facilitator-approved continuity bound to the closing revision and included in packet digest; checkpoint replay does not regenerate it. GM gets actual intent and existing selected-only imperative output, not deck/library metadata, hidden future draws or raw receipts. Preserve source pins and actor-known facts.
3. **Separate structure from authority.** Pivoton schema permits intent and explicit optional resource decisions; GM schema permits creative material and a finite allowlist of native-operation proposals. Reject extra keys and arbitrary shell/command proposals. A small stdlib validator for these fixed contracts suffices; no generic schema framework. Trusted facilitator reviews actual words, semantic consent, source/Safety grounding, feasible operations and material-first final prose; additional decisions return to the player. No model owns a native writer. Record facilitator creative edits privately.
4. **Small optional transport.** Use argv/stdin/subprocess patterns for a fresh one-shot role invocation per exchange, sequential Pivoton then GM, one active paid call at most. Candidate flags come from current help; this plan never invokes a paid call. Do not use persistent/resume sessions. A JSON message list or role labels delivered on stdin are data and do not establish restored multi-message privilege hierarchy. Record exact framing/tool/environment availability and limitations before considering automation.
5. **Confinement is a conditional gate.** Preserve native hooks/config and existing CODEX_HOME semantics; never copy credential configuration, create another CODEX_HOME as a privacy shortcut, suppress native config/hooks or edit global settings. Evaluate exact allowlisted child environment and tools without dumping real values. Test available installed no-inference sandbox/process interfaces with synthetic canaries. A test of shell sandbox denial is limited to that surface; effective model/MCP surfaces may remain not-tested. If any necessary surface is accessible or untested, retain manual scoped transfer with cooperative separation or stop secret-bearing automation. No external change is required to force success.
6. **Durable evidence before progression.** Before send, durably record private request bytes, binding and attempt identity. On return record raw response/error, then validated/reviewed accepted proposal before settle or any native progression. Use thin private files outside Git, not another authority/database. Invoke explicit prepare/settle rather than relying on the convenience dispatch's post-settle return. Keep native receipt/digest separate from transport digest. Persist actual native results and accepted prose, synchronize/close using existing authority and derive the next packet from the verified pair.
7. **Recover by evidence.** Crash windows include send/remote completion, persistence, settle, native commit and synchronization. Inspect exact pending exchange, durable files, real native revision and receipts. Stop on ambiguous remote completion for actual operator disposition; no automatic resend, redraw, reconstructed response or synthetic revision. A missing post-commit transport file does not authorize repeating a committed operation. Do not claim exactly-once paid inference.

Installed source hashes from the approved Slice 1 record (read-only tool tree, no Git snapshot):

| Path under installed package | SHA256 |
|-----------------------------|--------|
| `scripts/pane_runner.py` | `ddb9f589160e0ab847cbcde2d2a400822a73db8a9f3d4a52954b7ff43059c628` |
| `scripts/tmux_workspace.py` | `f2e7c9d866ef84a6b7041112e4d25538cc7adc1bd08bd3dd67f26c0ed705963b` |
| `scripts/probe_runtime.py` | `dfbd4496230ab33cdba31cf8429076bfb90003b421c4348e32f63813ed7d4397` |
| `scripts/team.py` | `03b352ac89a5b283c2c11b5c03654726caad9a179e6a3dd9e5dc890366b01a40` |
| `bin/codex-plan` | `1fdc9399a4d7a04bcfa677380222d65ba7c88b3dce4fa965e132be01b4987650` |
| `bin/codex-kickoff` | `1b08aa4c21959f87e4e5e04b83552b84afdfe8f0c405b3985fda6d40c68c566f` |
| `bin/codex-team` | `ddaefd43b79cb8792d3b13304938af9684a90eaa7ecb62e3ecceb1a52d317386` |
| `docs/TMUX_USAGE.md` | `646df2ee85c34e4a262cf4cb84f58db39991d5b94086551e6281a28133dfcdd7` |

## Task list

All tasks share one AGE execution worktree and run sequentially; `Parallel group: none`. Each phase is a QA unit: lead verifies tests and scoped committed changes, obtains independent bug review and audit, and prepares a local review description. No push/PR/deployment. Fix a checkpoint defect in its originating scope and repeat affected verification before advancing; do not expand into generic infrastructure. Review/audit assignments are checkpoint jobs using supported package definitions, not additional implementation tasks.

### Phase A: Bounded capability preflight

#### Task A1: Record current no-inference capability and fallback boundary

- **Executor:** teammate
- **Repo:** AGE
- **Mode:** edit
- **Teammate:** CO Preflight
- **Definition:** team_mechanical_worker
- **Model profile:** mechanical
- **Model:** inherit
- **Effort:** inherit
- **Skills:** none
- **Tools:** read-only file/search/shell, no-inference help/hash commands; patch scoped documentation only
- **References:** `docs/plans/main-findings-merged.md:16-73`; `docs/plans/_context/co-integration/CO-CLI-lifecycle.md:1-27`; `docs/narrative-v70-codex-orchestrator.md:9-36`; `/Users/kitrok/codex-team-orchestration/docs/TMUX_USAGE.md:17-83`
- **Files in scope:** `docs/co-integration.md`
- **Constraints:** No inference, gameplay, child agent, private content/config/environment dump, external edit or hook change. Preserve no_hooks=true and native hooks. Only help/hash/drift checks; do not rerun completed slice reviews or the paid/local probe runner.
- **Parallel group:** none
- **Depends on:** None
- **Blocked by (external):** None for offline work; missing installed interfaces select the documented manual branch, never installation or extra grants.
- **Source:** R-2, R-4, R-5, R-7, R-15, R-16, R-26, R-28, R-30, R-33, R-37, R-38, R-45
- **Description:** Create a short usage/capability record based on approved installed evidence and current drift checks. Record exact CLI/help, candidate stdin/argv framing and safe no-inference sandbox interface if available, native-hook preservation, tool/environment unknowns, and manual-transfer fallback. This is a bounded preflight record, not another specification.
- **Acceptance criteria:**
  - [ ] Actual version/help and source hashes are compared with reviewed evidence; current baseline/worktree provenance is recorded. Confirm only real Git worktrees enter the repository table and preserve the lead's exact successful no-inference kickoff preview. Any drift affecting transport invalidates assumptions and pauses affected automation without inventing capability.
  - [ ] Direct exec is the smallest optional candidate. Schema flags, ephemeral/read-only/cwd and stdin role labels are explicitly unqualified for provider behavior, privilege hierarchy or confidentiality. Preserve the single weekly-2% UI observation with provenance; actual provider/model/effort and usable five-hour/weekly allowances require future approved observation.
  - [ ] Document an executable no-inference access-check route only if installed help supports it; otherwise record not-tested. Manual transfer remains the default for unproved secret-bearing confinement; no external/config change is needed to finish offline work.
- **Verification:**
  - [ ] `command git rev-parse HEAD` and `command git status --short` establish the execution worktree state; compare the recorded start base before accepting drift.
  - [ ] `command codex --version`, `command codex exec --help`, `command codex sandbox --help` record current support without starting a model. If Codex/interface is absent, document unavailable and use fallback rather than installing.
  - [ ] `command shasum -a 256 /Users/kitrok/codex-team-orchestration/scripts/pane_runner.py /Users/kitrok/codex-team-orchestration/scripts/tmux_workspace.py /Users/kitrok/codex-team-orchestration/scripts/probe_runtime.py /Users/kitrok/codex-team-orchestration/scripts/team.py /Users/kitrok/codex-team-orchestration/bin/codex-plan /Users/kitrok/codex-team-orchestration/bin/codex-kickoff /Users/kitrok/codex-team-orchestration/bin/codex-team /Users/kitrok/codex-team-orchestration/docs/TMUX_USAGE.md` matches recorded evidence or documents material drift.
  - [ ] Review the lead's pre-kickoff preview command/result from Execution handoff. Recheck with that same `--dry-run` command only on material plan/tool drift; it must resolve the single AGE repository without model inference or worktree mutation.
- **Estimated scope:** S

### Checkpoint: after Phase A

- [ ] Lead inspects capability evidence and runs `command git diff --check`. No unsupported assumption is treated as resolved; manual mode is an accepted result.
- [ ] Independent `team_bug_reviewer`/review (Sol/high) checks the proposed boundary and scope; independent `team_auditor`/audit (Sol/xhigh) checks evidence, hooks, grants and deferrals. Record exact reviewed base/head and QA receipts.
- [ ] Prepare local review text for AGE; preserve local commits. No publication or live test. Accept the preflight task through development lifecycle only after scope/hygiene checks.

### Phase B: Thin role boundary using native authority

#### Task B1: Build scoped packets and closed response contracts

- **Executor:** teammate
- **Repo:** AGE
- **Mode:** edit
- **Teammate:** CO Packets
- **Definition:** team_worker
- **Model profile:** implementation
- **Model:** inherit
- **Effort:** inherit
- **Skills:** none
- **Tools:** file/search, scoped patch and offline Python unittest
- **References:** `age_runtime/mythos/projections.py:133-295,307-405`; `age_runtime/mythos/mythos.py:1546-1639,2046-2082,2385-2403`; `age_runtime/mythos/prime_exchange.py:28-116`; `docs/plans/main-findings-merged.md:119-164`; `00_Meta/CHAT_GAMEPLAY.md:20-60`
- **Files in scope:** `age_runtime/mythos/co_packets.py`, `age_runtime/mythos/co_pivoton_response.schema.json`, `age_runtime/mythos/co_gm_response.schema.json`, `tests/test_co_packets.py`
- **Constraints:** Adapter-layer extraction only; no broad projection/referee/native-state edits, new capability inference, source compiler or generic schema engine/dependency. Private raw content never becomes a committed fixture. No model-owned native mutation or generic command field.
- **Parallel group:** none
- **Depends on:** A1
- **Blocked by (external):** None; use synthetic verified native fixtures and existing pinned sources only.
- **Source:** R-1, R-8, R-9, R-11, R-14, R-17, R-26, R-41, R-42, R-43
- **Description:** Assemble role packets from existing verified public/GM projections with narrow PC-owned Property extraction, explicit accepted-prose input and scoped provenance. Add two closed response schemas and a bounded stdlib validation function for their exact supported fields and operation allowlist. Define deterministic payload serialization and identity/digest checks without changing native authority.
- **Acceptance criteria:**
  - [ ] Pivoton packet has only player-known data, actual own attributes/skills/traits/profile, valid choices and freeform intent affordance. Accepted public prose is facilitator-marked, revision-bound and hashed; stale/unknown provenance is rejected. GM packet uses actual intent and only existing selected imperative contributions; unused secrets/receipts/library metadata stay host-only.
  - [ ] Both schemas reject extra/nested unknown keys and wrong types; Pivoton only proposes intent/explicit optional decisions, GM only creative/allowlisted native proposals. All six binding elements are required and checked against the expected request. Digest covers exact canonical delivered payload bytes; distinguish native Prime digest from transport digest and avoid circular hashing.
  - [ ] Tests demonstrate property fidelity, accepted-prose continuity and stale-revision rejection, scoped facts/pins, unchanged native input, role/schema mismatch rejection and no implied consent/native feasibility. A valid structure alone never authorizes a resource spend, effect or prose publication.
- **Verification:**
  - [ ] `PYTHONDONTWRITEBYTECODE=1 python -m unittest -v tests.test_co_packets tests.test_explicit_resource_fidelity` passes.
  - [ ] `python -m json.tool age_runtime/mythos/co_pivoton_response.schema.json` and `python -m json.tool age_runtime/mythos/co_gm_response.schema.json` parse successfully; fixture assertions establish closed fields and binding, not provider compliance.
  - [ ] `command git diff --check` passes and source inspection confirms no referee data enters the Pivoton packet.
- **Estimated scope:** M

#### Task B2: Add optional one-shot transport with durable native recovery

- **Executor:** teammate
- **Repo:** AGE
- **Mode:** edit
- **Teammate:** CO Transport
- **Definition:** team_worker
- **Model profile:** implementation
- **Model:** inherit
- **Effort:** inherit
- **Skills:** none
- **Tools:** scoped file/search/patch, stdlib/subprocess with fake executable, offline unittest; no paid execution
- **References:** `age_runtime/mythos/prime_exchange.py:36-149`; `age_runtime/mythos/prime_host.py:55-245`; `age_runtime/mythos/creative_exchange.py:90-121`; `age_runtime/mythos/game.py:127-130,242-243`; `docs/human-gm-generic-prime-provisioning.md:3-17`; `docs/plans/main-findings-merged.md:32-73,74-118`; `docs/co-integration.md`
- **Files in scope:** `age_runtime/mythos/co_host.py`, `age_runtime/interfaces/codex_exec.py`, `tests/test_co_transport.py`
- **Constraints:** Only the trusted facilitator can progress native state. No external edits, mandatory install, scheduler, database, alternate writer, fresh sidecar/admission, automatic retry, native config/hook suppression, credential copying or new CODEX_HOME. Candidate real exec remains locked behind future authorization; exercise with fake transport/manual import only in this plan. Do not reuse development dispatch/accept-task as gameplay.
- **Parallel group:** none
- **Depends on:** B1
- **Blocked by (external):** None for offline/manual path; actual provider availability/confinement must not be assumed and cannot authorize a paid call here.
- **Source:** R-1, R-3, R-5, R-6, R-9, R-10, R-11, R-12, R-13, R-14, R-15, R-16, R-17, R-18, R-26, R-32, R-33, R-35, R-36, R-37, R-38, R-39, R-40, R-43
- **Description:** Add a small trusted host wrapper and optional argv/stdin transport boundary consuming B1 contracts. Pin the already admitted pair/library and use explicit native prepare/settle. Persist private attempt/request/raw response/reviewed accepted proposal before settle/progression, and expose evidence-based recovery and manual import/export. Reuse native operations and validators after explicit facilitator approval rather than forwarding model JSON wholesale.
- **Acceptance criteria:**
  - [ ] Two fresh role invocations are sequential with distinct inputs and binding, no persistent/resume session, one active paid call/native writer contract, and explicit launch/model settings. No shell-command proposals or generic process manager. Candidate argv uses current supported schema/ephemeral/read-only/stdin/output-last-message options only; exact framing/environment/tool limits remain documented. Unproved automation uses manual scoped transfer.
  - [ ] Entry verifies pinned checkpoint identity/sidecar/library/revision; another sidecar path or missing binding fails closed without provision/reset/backfill. Use selected-only prepare, verify current actual participants, retain exact pending packet, and require existing reviewed reconciliation for actual source changes. Optional player decisions and final prose remain facilitator-owned; creative edits and accepted prose bind to actual closing results.
  - [ ] Durable private request/attempt precedes send; raw response/error and reviewed accepted proposal precede settle/native progression. Recover before/after each boundary by real native receipts/revision and pending identity, preserving ambiguous remote completion for operator disposition. Never automatic resend/redraw/native advance; never exactly-once inference claims. Native commit results, paired closing and synchronization use existing host authority; transport evidence cannot replace native state.
- **Verification:**
  - [ ] `PYTHONDONTWRITEBYTECODE=1 python -m unittest -v tests.test_co_packets tests.test_co_transport tests.test_prime_exchange tests.test_prime_host tests.test_prime_seal_host tests.test_creative_exchange tests.test_prime_profiles` passes with fake subprocess/manual responses and temporary files only.
  - [ ] Tests prove private evidence exists at fake send/settle/native-operation boundaries and rejected binding/consent/sidecar swaps cause no mutation/draw. Fakes verify argv/stdin, no shell and explicit environment mapping; they do not qualify actual model independence or access denial.
  - [ ] `command git diff --check` passes; scope review confirms existing native files, hooks and external package are unchanged.
- **Estimated scope:** M

### Checkpoint: after Phase B

- [ ] Lead reruns B1/B2 offline commands and scope/hygiene checks on exact task commits. Demonstrate reviewed intent/proposal to actual synthetic native result/closing, with facilitator edits separate from raw response. No private historical sessions are opened.
- [ ] Independent `team_bug_reviewer`/review (Sol/high) reproduces medium/high boundary/recovery defects locally before reporting; independent `team_auditor`/audit (Sol/xhigh) traces packet authority, consent, source/pair pinning, persistence ordering, hook preservation and every affected requirement.
- [ ] Record QA base/head and package QA receipts; prepare local AGE review text, preserve commits and accept scoped task work. Do not treat package acceptance as native/gameplay acceptance. Unresolved defects stop Phase C; unproved confinement selects manual mode.

### Phase C: Bounded offline qualification and usage closure

#### Task C1: Exercise transport failure matrix and actual available access boundary

- **Executor:** teammate
- **Repo:** AGE
- **Mode:** edit
- **Teammate:** CO Fixtures
- **Definition:** team_worker
- **Model profile:** implementation
- **Model:** inherit
- **Effort:** inherit
- **Skills:** none
- **Tools:** scoped patch/search, offline unittest/fake executable, harmless no-inference installed sandbox/process check if supported; no model call
- **References:** `tests/test_prime_exchange.py:10-114`; `tests/test_prime_host.py:29-63`; `tests/test_prime_profiles.py:29-126`; `tests/test_prime_seal_host.py`; `docs/plans/main-findings-merged.md:165-199`; `docs/co-integration.md`; `00_Meta/CONTENT_HANDLING.md:20-26`
- **Files in scope:** `tests/test_co_transport.py`, `tests/test_co_recovery.py`, `tests/test_co_boundary.py`, `docs/co-integration.md`
- **Constraints:** Bounded synthetic matrix, no real secrets, private archive replay, inference, nested agent, tool/config mutation or external writes. OS/process checks use actual available no-inference interface from A1 and temporary canaries only. Fake process, separate panes, cwd/read-only/ephemeral and help never stand in for actual enforcement/model evidence.
- **Parallel group:** none
- **Depends on:** B2
- **Blocked by (external):** None for fixture/manual completion. Unsupported enforcement surfaces are recorded not-tested and force manual/stop for secret-bearing use, not an installation/escalation task.
- **Source:** R-6, R-11, R-12, R-13, R-14, R-15, R-16, R-19, R-20, R-26, R-32, R-33, R-34, R-37, R-38, R-39, R-40, R-44
- **Description:** Extend the small two-role fixture through rejection, duplicates and crash windows, then separately test any actually supported no-inference sandbox/process boundary. Document evidence by category and surface, retaining current generic/reconciliation and frozen legacy regressions without expanding into a model/gameplay evaluation program.
- **Acceptance criteria:**
  - [ ] Two distinct synthetic role packets/fake responses cover valid flow; malformed/stale/cross-role/run/exchange/digest/attempt mismatch, duplicate and late output; optional-decision refusal and unsupported operation rejection. Failure/interrupt points include before send, ambiguous remote completion, before/after raw and accepted persistence, before/after settle, native commit and synchronize/closing. Recovery inspects real receipts/current revision and exact pending identity, with no auto-resend/redraw/duplicate mutation or fabricated advance.
  - [ ] Original checkpoint bytes stay unchanged while disposable forks carry committed tests; no duplicate Prime draw/mutation. Assert paired backup/fork integrity, actual closing revision, source pin/reconciliation behavior and deterministic native replay. Reuse current generic profile/shared supplement and frozen Second Whistle/Seal regressions; adapter never automatically admits a second sidecar or changes sources.
  - [ ] Record separate invocation/input results and actual access results for sibling files, reports/terminal paths, environment and each available MCP/tool route. Use synthetic unique canaries under disposable fixture paths and actual selected no-inference enforcement interfaces where supported; mark denied/accessible/not-tested and residuals per surface. Standard offline tests remain portable; absence of Codex/interface is explicit not-tested. No actual independent model qualification or hook/model/MCP denial claim beyond exercised surfaces; accessible/not-tested necessary surfaces mandate scoped manual transfer or stop secret-bearing automation.
- **Verification:**
  - [ ] `PYTHONDONTWRITEBYTECODE=1 python -m unittest -v tests.test_co_packets tests.test_co_transport tests.test_co_recovery tests.test_co_boundary` passes; actual-boundary checks report explicit skipped/not-tested when unavailable, never a false denial success.
  - [ ] `PYTHONDONTWRITEBYTECODE=1 python -m unittest -v tests.test_prime_exchange tests.test_prime_host tests.test_prime_seal_host tests.test_creative_exchange tests.test_explicit_resource_fidelity tests.test_prime_profiles tests.test_prime_reconciliation` passes. Capture actual counts rather than extrapolating the prior 24-test observation.
  - [ ] Capability report gives exact no-inference command/interface, tested configuration and per-surface outcomes. If no enforceable tested boundary exists while preserving hooks, report manual cooperative separation and disable automated secret-bearing use. `command git diff --check` passes.
- **Estimated scope:** M

#### Task C2: Document offline usage and preserve explicit deferred gates

- **Executor:** teammate
- **Repo:** AGE
- **Mode:** edit
- **Teammate:** CO Usage
- **Definition:** team_mechanical_worker
- **Model profile:** mechanical
- **Model:** inherit
- **Effort:** inherit
- **Skills:** none
- **Tools:** scoped documentation patch, read-only file/search/shell and supplied validators
- **References:** `docs/narrative-v70-codex-orchestrator.md:16-38,40-79`; `PLAN_NARRATIVE.md:7-22,54,82-88`; `00_Meta/CHAT_GAMEPLAY.md:20-60`; `docs/plans/main-plan.md:3-77`; `docs/plans/_context/co-integration/recovery.md:1-48`; all four `docs/plans/_context/co-integration/CO-*-lifecycle.md` reports
- **Files in scope:** `docs/co-integration.md`, `docs/narrative-v70-codex-orchestrator.md`, `PLAN_NARRATIVE.md`
- **Constraints:** Update the sole queue/current brief in place with actual offline evidence only. Do not write another spec, repeat completed planning reviews, expand work queues, expose private attempts or claim implementation/live evidence from planning. No publication or change to author gates/hooks/global settings.
- **Parallel group:** none
- **Depends on:** C1
- **Blocked by (external):** None for offline documentation; user/authorized operator owns separate review and future live/provider/allowance/compatibility/Safety/UAT gates.
- **Source:** R-2, R-3, R-7, R-10, R-16, R-17, R-18, R-25, R-26, R-27, R-28, R-29, R-30, R-31, R-32, R-33, R-34, R-36, R-45
- **Description:** Finish concise opt-in usage for actual offline packet/manual flows, private persistence/recovery and exact tested capability branch. Update the existing CO entry and brief with bounded results and outstanding gates, retaining completed planning provenance and accurate interruption/allowance recovery status.
- **Acceptance criteria:**
  - [ ] Usage commands reference delivered interfaces and existing native prepare/settle/synchronize/reconcile/backup/fork; no mandatory install, live call command dispatched, alternate canon or gameplay use of development acceptance. Preserve accepted-prose continuity, consent and actual closing-pair requirements. Explain selected-only/scoped manual transfer and cooperative separation residuals.
  - [ ] Record actual fixture commands/counts and exact true unknowns. Preserve deferred HA.3/source Safety/provider/allowance/model-independence/live/experiential/UAT gates, including R-23/R-24 constraints below. Planning R-27/R-28/R-31 is complete evidence, not an execution prerequisite to redo; keep recorded lead/delegated routes and hooks. Retain the read-only non-Git package outside the repository table and the exact verified kickoff/preview flags.
  - [ ] Interruption/allowance instructions list exact completed artifacts, last verified receipts/revision and outstanding jobs/validations; stop paid work on exhaustion/error, with no silent retries/substitution. User questions show full wording/numbered choices/reason via lead. Recommend only separate authorized review of deferred gates after offline closure.
- **Verification:**
  - [ ] `command git diff --check` passes; lead checks changed documentation paths/commands against actual delivered interfaces and C1 results.
  - [ ] `python3 /Users/kitrok/codex-team-orchestration/codex/skills/plan-branch/scripts/validate_dev_plan.py /Users/kitrok/projects/age-simwar-runner/docs/plans/main-development-plan.md --ledger /Users/kitrok/projects/age-simwar-runner/docs/plans/main-plan.md` prints OK for this frozen planning artifact; use frozen run snapshots for execution bookkeeping rather than silently changing scope.
  - [ ] `/Users/kitrok/codex-team-orchestration/bin/codex-team validate /Users/kitrok/projects/age-simwar-runner/docs/plans/main-development-plan.md --ledger /Users/kitrok/projects/age-simwar-runner/docs/plans/main-plan.md --policy /Users/kitrok/.agents/codex-team/plans/plan-cvqgdhwz/model-routing.json` prints OK. Routing/structure validity is distinct from product or live acceptance.
- **Estimated scope:** S

### Checkpoint: after Phase C

- [ ] Lead runs the C1 matrix and focused native regressions, inspects actual boundary outcomes/manual branch, checks no private data or original mutation, and verifies all 45 trace rows plus deferrals against delivered evidence.
- [ ] Independent `team_bug_reviewer`/review (Sol/high) proves reportable medium/high bugs locally; final independent `team_auditor`/audit (Sol/xhigh) reconciles all task acceptance, sources, private boundaries, native authority, hook preservation, remaining limitations and R-23/R-24. Model independence and live experience remain unqualified.
- [ ] Record exact base/head, tests and QA receipts; prepare local AGE review description with real validation/limitations and preserve commits. No push/PR/deploy. Close offline scope only; future live gates remain deferred for user review.

## Risks and mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Workspace-write development dispatch, inherited environment or MCP/tools exposes unrelated context | high | Never reuse development launch for gameplay; actual per-surface canaries and manual/stop branch; preserve hooks |
| Convenience dispatch settles before response can be persisted | high | Explicit prepare/settle and durable private request/attempt/raw/accepted evidence before progression |
| Remote completion or native commit occurs before its report persists | high | Inspect real pending exchange/receipts/revision; operator disposition; no auto-resend or exactly-once inference claim |
| A second valid sidecar represents another consumable history | high | Pin the existing admitted pair/library, reject path swaps and no exchange-time provision; no uniqueness database |
| PC Properties/prose lost, private projection leaked or schema mistaken for consent | high | Narrow extraction, revision-bound accepted prose and closed contracts; trusted semantic/native review |
| Synthetic passing tests are overstated as model isolation or AAA acceptance | high | Separate evidence categories, per-surface outcomes and explicit live/experiential deferrals |
| Installed package/base changes or allowance exhaustion interrupts work | med | Reconcile hashes/HEAD/jobs, preserve exact completed/outstanding artifacts, stop instead of substitution/retry |

## Open questions

- [x] All slices are APPROVED and no reviewer requested a missing user decision; planning phases/current lead model were already authorized. No new specification or slice-map gate is needed. (non-blocking)
- [x] Unavailable no-inference enforcement selects scoped manual transfer/cooperative separation or stops secret-bearing automation. Provider/model/schema and actual independent-model qualification are future gates, not guessed resolved claims. (non-blocking)
- [x] Separate user review before kickoff remains required; this compilation does not begin execution. Any genuine new blocking question goes to the lead with complete wording, numbered suggested choices and reason; no worker asks the user directly. (non-blocking)

## Deferred / out of scope

| Ledger id | Item | Reason | Owner |
|-----------|------|--------|-------|
| R-6 | Actual independent model context qualification; persistent/resume same-role sessions | Offline fake processes prove separate invocations/inputs and binding only. Actual fresh model qualification needs separately approved inference; persistent sessions also need separate continuity/leakage testing. Fresh sessions remain required for this increment. | User/authorized CO facilitator and independent live reviewer |
| R-7 | Actual available same economical hosted model/effort, provider, schema behavior and five-hour/weekly allowances | No live/provider observation is authorized here. Record actual future settings and unknowns; no inferred availability from development route IDs, guessed budgets, silent substitution or automatic retries. | User/authorized provider-account operator |
| R-21 | HA.3 close12/current-engine compatibility and actual historical private replay | Preserve controls/forks and exact archive/source pins. Archived source-compatible replay does not establish current-main compatibility; private data acquisition and native HA.3 replay are outside this offline increment. | User/authorized native compatibility reviewer |
| R-22 | Concrete Safety/source/profile/native authority ruling before future commitment | Actual source/profile ruling and correction require authorized verified source/trajectory review. Preserve the specific observed issue; do not accept unsupported effects, invent rules, redesign creative behavior or use provider bypass. Offline facilitator guards do not resolve the ruling. | Trusted facilitator/native source reviewer, subject to provider requirements |
| R-23 | Actual bounded live trial from exact verified HA.3 close12/60 XP | No paid inference/gameplay task may dispatch here. Later gate requires source-compatible exact fork: dismissal, tin opened/reclosed still with Frank, unresolved Vale custody and Voss commitments; fixed imperative/selected-only treatment. Maximum three meaningful iterations/six initial calls, necessary additional decision calls only with explicit decision/budget approval, no forced outcome or closure. Check actual five-hour and weekly allowances between exchanges; stop for terminal outcome, budget/allowance gate, Safety/authority conflict, transport failure or unresolved state. Preserve session/provider/model/effort/tool/usage/time/allowance observations, facilitator edits, real receipts and verified portable closure or explicitly incomplete evidence. | User/authorized trusted gameplay facilitator |
| R-24 | Experiential comparison, AAA/causal claims, independent assessment and author UAT | Require separately approved actual play, compare creative proposal/native adjudication edits/delivered prose/continuity/agency/NPC initiative/consequences/XP opportunity/resource cost against preserved evidence. One trajectory/fake responses/CI do not establish causality, superiority or enjoyment. Preserve failure/no-benefit and stopping with simpler experience-first approach. | Author and separately authorized independent experiential reviewer |
| R-34 | Actual independent model qualification beyond input/invocation checks | C1 reports actual available process-access tests separately. Unexercised effective model/MCP surfaces stay unqualified; manual fallback does not establish independent-model isolation. | User/authorized independent live reviewer |

All other exclusions in Boundaries remain excluded: no additional settings, MR model-selection reopening, service/UI, Grand Tactical, generic scheduler/database/compiler/creative subsystem or external changes. No indispensable external change was approved; report one to the lead separately if discovered, without editing that tree.

## External Handoffs

None

## Team orchestration

| Setting | Value |
|---|---|
| Backend | tmux |
| Maximum workers | 4 |

Policy: `/Users/kitrok/.agents/codex-team/plans/plan-cvqgdhwz/model-routing.json`; SHA256 `8157d306aa87eaec84a7e41d1dfea3b3b7c5d94abd44a8638a36649280a4e99b`. `inherit` resolves each TASK role/profile, never the parent's model/effort. All same-repository work, including QA, is sequential. Retained completed panes do not justify concurrent writes.

| Assignment | Definition | Model profile | Intended model | Intended effort | Reason |
|------------|------------|---------------|----------------|-----------------|--------|
| Completed four slice reviewers | team_slice_reviewer | mechanical | gpt-6-luna | high | Bounded independent source review; evidence already retained |
| This separate Plan Writer | team_plan_writer | planning | gpt-6.1-sol | high | Zero-loss compilation and validation only |
| A1, C2 | team_mechanical_worker | mechanical | gpt-6-luna | high | Bounded deterministic preflight/documentation |
| B1, B2, C1 | team_worker | implementation | gpt-6.1-sol | medium | Normal packet/transport/fixture implementation |
| Each phase bug checkpoint | team_bug_reviewer | review | gpt-6.1-sol | high | Independent executed reproduction of material bugs |
| Each phase audit; final Phase C auditor | team_auditor | audit | gpt-6.1-sol | xhigh | Independent authority/requirements/evidence audit |

No Astra assignment or cost escalation is authorized. Any future Astra route requires a documented explicit escalation reason and separate authorization; never silently increase model/effort on failure. Keep the already-approved lead model unchanged.

The executing lead uses `/Users/kitrok/codex-team-orchestration/bin/codex-team` with the new execution run's exact manifest: `dispatch-task TASK --run RUN`, `jobs RUN`, inspect the completed report, verify scope/tests and committed tree, then `accept-task TASK --run RUN --job JOB` and `close-agent JOB`. TASK/RUN/JOB here describe the actual future identifiers, not runnable guessed paths. Dependencies require acceptance receipts. Worker completion means reported work, not QA approval. No native spawning, nested delegation or nested CLI development workers. Planning agents have no execution task IDs; record their approval through validated findings, not fabricated accept-task receipts.

For each phase, the lead dispatches the independent supported review/audit definitions through package `dispatch-role` after task work is accepted and supplies validated `QA HANDOFF v1` with `team-branch mode`, `Trust: team-branch` and exact base/head. Use package `qa-record`/`qa-verify` requirements and scoped local review preparation; preserve commits. Build briefs/scope checks with the absolute package helpers (`prepare-task`, `check_task_scope.py`, `check_brief.py --kind qa`) against frozen execution snapshots. Only the lead dispatches workers. These development gates never send gameplay calls or authorize native actions.

## Recommended next action

After user review and a separate kickoff, start **Task A1** to confirm current capability evidence and retain the manual fallback before implementing the thin AGE boundary.

## Execution handoff

### Initial state

| Item | State | Owner | Last verified |
|------|-------|-------|---------------|
| AGE primary checkout | Branch main; HEAD and origin/main merge-base `dcfbcca0dc1d961bc210af017403a525c24f449b`; source diff empty | Execution lead | 2026-12-07 compilation |
| Initial historical baseline | `d9067762b63636edba496b1b97c825e9f5631d1b`; retained snapshots/intervening patch only | Planning lead | 2026-12-07 supplied evidence |
| Dirty planning artifacts before compilation | Untracked `docs/plans/_context/co-integration/`, `_context/co-slice-1-brief.md`, `_context/co-slice-2-brief.md`, `_context/co-slice-3-brief.md`, `_context/co-slice-4-brief.md`, `_context/co-writer-brief.md`, `docs/plans/main-findings-merged.md`, `docs/plans/main-plan.md`; no tracked source edits | Planning lead; preserve all | 2026-12-07 git status |
| This artifact | `docs/plans/main-development-plan.md` added by this writer; only permitted repository edit, no implementation/commit/publication | Plan Writer / lead | 2026-12-07 compilation |
| Completed planning | All four lifecycle reports retained; merged findings APPROVED; ledger now R-1–R-45 with lead compilation correction; per-slice findings cleaned; this separate compilation requires both validators and lead review | Planning lead | 2026-12-07 Phase 3 checkpoint and compilation correction |
| Concurrent planning additions | Lead added `_context/co-writer-correction.md`, R-45 and the recovery allowance observation while writer compiled; preserve these alongside the initial artifacts | Planning lead | 2026-12-07 compilation state reconciliation |
| Final lead verification (administrative update after writer handoff) | Writer completed and closed; lead spot-check and both validators passed; exact no-inference kickoff preview passed; final source/scope check passed. Only user review before separate execution remains. No repeat reviewers/spec/triage required. | Planning lead; user owns execution approval | 2026-12-07 final verification |
| Existing test evidence | Slice 4 six modules/24 passed; no new transport tests yet | CO-Fixtures lifecycle report | 2026-12-07 reviewed evidence |
| Installed tree and policy | Non-Git read-only tool tree hashes above; policy hash above; CLI help observation `0.171.0-alpha.13.2` | Execution lead to recheck material drift | 2026-12-07 reviewed/hash evidence |
| Hooks | Preserve all existing native hooks/config; workspace no_hooks=true skips only package injection | User / execution lead | 2026-12-07 explicit direction |
| Allowance observation | Recovery records writer-pane UI `weekly limit: only 2% left`, approximately 21:20 PST; one UI observation only, five-hour unknown, no exhaustion/error at that checkpoint or gameplay authorization | Lead observation; user/operator owns future budget | 2026-12-07 recovery update during compilation |
| Runtime unknowns | Actual provider/model/effort/current usable allowances, schema/framing behavior, independent model contexts, effective filesystem/environment/MCP/tool denial; no containment/live qualification yet | Future authorized operator/reviewer | 2026-12-07 explicit limitations |
| HA.3/live state | Historical close12 revision `7aec08b064bca221e4ff844b0b06438bb4aac4349e2a4c4d85c1241c0c1104ec`, 60 XP; archive SHA256 `d0e446017bf8c6f87bb54e792fbd52b1c089479aaa1d6a3fc95f7ccc3546a1a7`; current-engine compatibility and live play deferred | User/authorized facilitator | 2026-12-07 v70 historical evidence; not rerun |

The lead confirms user-owned states with the user at start and reconciles actual branch/files/jobs, without treating this table as current proof. Do not move, delete or silently commit existing dirty artifacts. Kickoff must consume approved frozen plan/ledger/policy snapshots and create the one AGE isolated worktree pinned to the reviewed base; if untracked artifacts are absent there, use the run snapshots rather than recreating planning evidence or editing the primary checkout. No second worktree per repo, no external edit grant.

### External gates

- **Before kickoff:** User reviews this development plan; lead reruns both validators against the explicit absolute ledger and policy and checks the exact no-inference kickoff preview below. No fresh planning approval is required for already-approved phases. Expected date: user-controlled, no deadline inferred.
- **Offline automation branch:** Actual available no-inference enforcement and exact environment/tools/hooks evidence determine the permitted boundary. Missing/accessible/not-tested necessary surfaces select manual scoped transfer/cooperative separation or stop secret-bearing automation. Provider/model/schema behavior remains unverified without live work.
- **Deferred only, never dispatch here:** User/authorized operator separately gates current-engine HA.3 compatibility, concrete source Safety ruling, actual same economical hosted model/effort/provider availability, five-hour/weekly allowances, independent model qualification, R-23 bounded live trial and R-24 experiential/author UAT. No paid inference/gameplay is part of task acceptance. Expected date: unscheduled.

Both required validation commands (planning lead also repeats these before presentation):

```sh
python3 /Users/kitrok/codex-team-orchestration/codex/skills/plan-branch/scripts/validate_dev_plan.py /Users/kitrok/projects/age-simwar-runner/docs/plans/main-development-plan.md --ledger /Users/kitrok/projects/age-simwar-runner/docs/plans/main-plan.md
/Users/kitrok/codex-team-orchestration/bin/codex-team validate /Users/kitrok/projects/age-simwar-runner/docs/plans/main-development-plan.md --ledger /Users/kitrok/projects/age-simwar-runner/docs/plans/main-plan.md --policy /Users/kitrok/.agents/codex-team/plans/plan-cvqgdhwz/model-routing.json
```

The lead first performs this exact no-inference preview after writer completion; it must resolve only AGE and create no execution worktree/model process. `--reviewed` here permits preview validation only and does not establish actual user review:

```sh
/Users/kitrok/codex-team-orchestration/bin/codex-kickoff /Users/kitrok/projects/age-simwar-runner/docs/plans/main-development-plan.md --dry-run --no-hooks --reviewed --ledger /Users/kitrok/projects/age-simwar-runner/docs/plans/main-plan.md --policy /Users/kitrok/.agents/codex-team/plans/plan-cvqgdhwz/model-routing.json
```

Only after separate user review, the lead may start the separate execution session with:

```sh
/Users/kitrok/codex-team-orchestration/bin/codex-kickoff /Users/kitrok/projects/age-simwar-runner/docs/plans/main-development-plan.md --no-hooks --reviewed --ledger /Users/kitrok/projects/age-simwar-runner/docs/plans/main-plan.md --policy /Users/kitrok/.agents/codex-team/plans/plan-cvqgdhwz/model-routing.json
```

The writer runs neither command. `--no-hooks` preserves workspace package-injection suppression without disabling native hooks; `--reviewed` on actual kickoff requires real user review. No `--allow-publish` is authorized.

### Stop conditions

- A blocking question, validator failure, unsupported route, unreviewed source/policy drift, out-of-scope change, failed checkpoint QA or missing native/source/pair evidence remains unresolved. Route real decisions to the lead; never infer approval.
- A private/secret-bearing automation boundary cannot be enforced/tested while preserving hooks: choose the explicit scoped manual branch or stop that automation. Never weaken hooks/config, expose credential contents or make external changes to force success.
- Native revision/receipt/pending packet is uncertain, a duplicate/late response appears, or remote completion is ambiguous: preserve raw attempt/error and inspect actual state. Stop for actual operator disposition before any resend/draw/commit. Never reconstruct paid output or promise exactly-once inference.
- Any provider/allowance/runtime failure or exhaustion occurs: stop paid work, record only observable errors and exact completed files/jobs/last confirmed boundary plus outstanding work. No automatic retry, model/provider substitution or increased cost. On recovery reconcile actual artifacts/receipts/job state before continuing permitted work.
- Work would require real role inference/gameplay, historical private replay, native source ruling, new admission, global/hook/config change, external edit/grant or publication. Preserve evidence and return the separate gate to its owner.

### Publish order

None. This scope grants no push, PR, deployment or external publication. Later execution ends with locally reviewable commits, QA evidence and exact remaining limitations; publication would require separate user direction.

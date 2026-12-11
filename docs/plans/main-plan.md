# Review plan: main — bounded CO integration

## 1. Goal

Plan the bounded CO integration described in `docs/narrative-v70-codex-orchestrator.md`, using existing AGE authority and installed Codex Orchestrator capabilities. Evaluate independent, fresh Pivoton and GM calls through `codex exec`, structured output schemas, scoped packets and tested filesystem/tool restrictions. Qualify with synthetic offline fixtures only. This session writes only `docs/plans/` and stops before implementation. External sources are read-only; no gameplay, new scheduler, additional creative layer or external repository changes.

## 2. Repos in scope

Planning reads source and writes only primary planning artifacts. The installed Orchestrator is a tool tree, not a Git worktree; its snapshot helper reported that limitation. No clone or external modification is authorized. Installed tool dependency: `/Users/kitrok/codex-team-orchestration`, read-only, non-Git; relevant hashes/help are in merged Slice 1. It is deliberately outside the execution repository table because do_kickoff requires every such entry to be Git. No Meta-Researcher/vault checkout is needed.

| Repo | Path | Base ref | Access (for execution) | Role | Snapshot (head, dirty) |
|------|------|----------|------------------------|------|------------------------|
| AGE | `/Users/kitrok/projects/age-simwar-runner` | origin/main | edit | primary | main; current HEAD/base dcfbcca0dc1d961bc210af017403a525c24f449b; only this run planning artifacts untracked; current merge-base diff empty; initial d9067762 preserved |


## 3. Requirements ledger

Every row must map to a development task or an explicit reasoned deferral. Reference requirements for future live work are preserved as deferrals, not authorized execution.

| ID | Source | Requirement | Status |
|----|--------|-------------|--------|
| R-1 | User goal; v70:3–7 | Implement only bounded AGE-owned CO integration; reuse existing AGE/Orchestrator capabilities; no new repository. | planned: B1, B2; unimplemented |
| R-2 | User scope; v70:5–7,32 | External package/vaults/MR remain read-only; propose indispensable external changes separately; no external edits or new grants. | planned: A1, C2; unimplemented |
| R-3 | User scope; v70:7,32 | No scheduler, tmux reimplementation, native NPC agents, extra GM perspective, creative layer, Strategic changes or production dependency. | planned: B2, C2; unimplemented |
| R-4 | v70:11,31,46 | Inspect actual installed CLI/package versions, help and no-inference dry-runs; distinguish archive evidence from current capability. | planned: A1; unimplemented |
| R-5 | User goal; v70:18,48 | Evaluate direct codex exec, structured output schemas and ephemeral sessions before selecting the smallest optional transport. | planned: A1, B2; unimplemented |
| R-6 | v70:18,28 | Independent Pivoton/GM contexts per role/exchange; sequential gameplay calls, one active paid call/native writer; persistence requires a separate continuity/leakage test. | planned: B2, C1; unimplemented |
| R-7 | v70:18,35,63 | Record provider/model/effort/version/unknowns; use same available economical hosted model for both roles; no silent substitution or guessed allowance. Live provider/budget approval stays a separate gate. | planned: A1, C2; unimplemented |
| R-8 | v70:22 | Pivoton receives verified player projection, own Properties, player-known accepted prose/history and valid choices; only proposes intent and explicit resource decisions. | planned: B1; unimplemented |
| R-9 | v70:23; PLAN_NARRATIVE CO | GM receives actual intent, private GM projection and selected-only existing imperative Prime packet; proposes creative material and operations without native adjudication. | planned: B1, B2; unimplemented |
| R-10 | v70:24–26 | Trusted facilitator owns checkpoint/sidecar, feasibility/knowledge review, native operations and accepted material-first realization; record creative edits; next intent uses actual closing pair. | planned: B2, C2; unimplemented |
| R-11 | v70:28 | Bind requests/responses to run, exchange, role, native revision, exact packet digest and unique attempt. Reject stale, duplicate, cross-role and malformed outputs before authority use. | planned: B1, B2, C1; unimplemented |
| R-12 | v70:28 | Reuse Prime prepare/settle/synchronize; errors preserve pending exchange and raw attempt; no automatic resend, redraw or synthetic revision. | planned: B2, C1; unimplemented |
| R-13 | v70:28 | Persist accepted proposal before native execution; preserve real native receipts, paired backups/closings and deterministic replay; transport ledger is not gameplay authority. | planned: B2, C1; unimplemented |
| R-14 | v70:28; PLAN.md shared contracts | Require actual player consent for optional resources/additional decisions; schema validity cannot establish consent, truth or legal native effects. | planned: B1, B2, C1; unimplemented |
| R-15 | v70:11,18,28,48 | Role-scoped staging with allowlisted transport; verify negative access using harmless synthetic canaries in sibling directories, reports/terminals, environment and MCP/tool paths. Read-only/cwd/ephemeral are not confidentiality guarantees. | planned: A1, B2, C1; unimplemented |
| R-16 | v70:18,28 | If confinement cannot be enforced and tested, stop automated secret-bearing use or select scoped manual transfer and label cooperative separation; report residual readable surfaces. | planned: A1, B2, C1, C2; unimplemented |
| R-17 | v70:28; PLAN.md resource ownership | Keep private source bytes, raw prompts/responses, hidden state and credentials outside Git/public CI; retain source pins and scoped provenance without new vault imports. | planned: B1, B2, C2; unimplemented |
| R-18 | v70:28,32 | Development dispatch/complete/accept gates are for development only; do not use committed-tree acceptance as a gameplay transaction. | planned: B2, C2; unimplemented |
| R-19 | User goal; v70:33 | Offline two-role synthetic packets/fake responses qualify binding/rejection and separation; fake-client evidence is not live model qualification. | planned: C1; unimplemented |
| R-20 | v70:33 | Offline failure/interrupt/resume cases prove unchanged original checkpoint bytes, no duplicate Prime draw or mutation, paired integrity and replay. | planned: C1; unimplemented |
| R-21 | v70:12,50 | Preserve historical controls/forks and exact HA.3 close12 provenance; do not infer current-engine compatibility from archived source-compatible replay. | deferred; reason/owner in development plan |
| R-22 | v70:13,36 | Audit Safety/native authority conflicts against verified source/profile before future commitment; record concrete issue/correction; do not invent effects or redesign creative behavior. | deferred; reason/owner in development plan |
| R-23 | v70:34–36; User no gameplay | Future live trial remains deferred: exact verified HA.3 close12/60 XP, at most three meaningful iterations/six initial calls, explicit additional decision/budget approval, stop conditions and portable closure. | deferred; reason/owner in development plan |
| R-24 | v70:36; PLAN_NARRATIVE acceptance | Defer experiential comparison/AAA or causal claims to actual separately approved play and independent review/UAT; retain failure/no-benefit option. | deferred; reason/owner in development plan |
| R-25 | PLAN.md; PLAN_NARRATIVE | Preserve sole Narrative queue and scope; no additional settings, MR model-selection reopening, service/UI or Grand Tactical work; opt-in runtime without mandatory install. | planned: C2; unimplemented |
| R-26 | AGENTS.md; CONTENT_HANDLING | Distinguish source behavior, synthetic fixtures, historical fictional play and unverified hypotheses; reconcile state after interruption; follow provider requirements. | planned: A1, B1, B2, C1, C2; unimplemented |
| R-27 | User planning workflow | One independent reviewer per slice, separate Plan Writer, validated briefs/templates/findings/dev plan and zero-loss ledger; stop before execution and hand off exact codex-kickoff path. | planning evidence complete; execution safeguards C2 |
| R-28 | User routing/workspace | Team backend tmux, maximum four workers; package dispatch/lifecycle only; no nested delegation. Record concrete model/effort/profile and policy hash per assignment. | planning evidence complete; execution safeguards A1, C2 |
| R-29 | User visible gates | Print complete questions/numbered choices/reason before user-input UI; user owns genuine missing decisions and review gates; no inferred approval. | planned: C2; unimplemented |
| R-30 | v70:28; User scope | No push/deploy/global config/unrelated tmux actions; planning edits only docs/plans and product implementation belongs to a later reviewed kickoff. | planned: A1, C2; unimplemented |
| R-31 | User follow-up 2026-12-07 | All four reviewers and separate Plan Writer authorized through all planning phases; keep current lead model and existing concrete delegated routing. | planning evidence complete; execution safeguards C2 |
| R-32 | User follow-up; main PR 802 | Reconcile intervening Prime host, reconciliation, generic profiles, shared supplement and Chat gameplay guidance against current main before finalizing. | planned: B2, C1, C2; unimplemented |
| R-33 | User follow-up | Preserve existing hooks configuration; workspace no_hooks=true suppresses package hook injection only; do not rewrite/disable user hooks. | planned: A1, B2, C1, C2; unimplemented |
| R-34 | User follow-up | Qualify independent role contexts separately from enforced information isolation; distinct evidence and acceptance results. | planned: C1, C2; unimplemented |
| R-35 | User follow-up | No new persistent orchestration database, source compiler or creative subsystem; reuse pinned libraries, roster admission and scoped source authority. | planned: B2; unimplemented |
| R-36 | User follow-up | If allowance is exhausted, preserve completed artifacts, exact outstanding tasks and recovery state without automatic retries or substitutions. | planned: B2, C2; unimplemented |
| R-37 | findings:S1:High:1 | The existing package launch path grants broader filesystem access than the planned secret-bearing transport can assume. | planned: A1, B2, C1; unimplemented |
| R-38 | findings:S1:High:2 | The pane runner and no-inference probe pass through the parent process environment, despite the helper's narrower environment map. | planned: A1, B2, C1; unimplemented |
| R-39 | findings:S2:High:1 | Admission permits parallel composed sidecars for one native checkpoint | planned: B2, C1; unimplemented |
| R-40 | findings:S2:High:2 | Convenience dispatch settles before its caller can durably capture the response or attempt | planned: B2, C1; unimplemented |
| R-41 | findings:S3:High:1 | The player projection does not provide the Pivoton’s own Character Properties | planned: B1; unimplemented |
| R-42 | findings:S3:Medium:1 | Accepted rendered prose is not part of the verified player history projection | planned: B1; unimplemented |
| R-43 | findings:S3:Medium:2 | The native operation seam lacks a role-specific structured response contract | planned: B1, B2; unimplemented |
| R-44 | findings:S4:Medium:1 | Add a dedicated two-role transport fixture matrix; current focused tests stop at native lifecycle and callback behavior. | planned: C1; unimplemented |
| R-45 | Lead compilation check; installed scripts/team.py do_kickoff:241–257 | Executable kickoff repository table contains only real Git worktrees; represent non-Git installed Orchestrator as a read-only tool dependency outside the repository table and recheck actual no-inference kickoff preview. | preview verified; planned drift checks A1, C2 |

## 4. References

| Relative path | Brief summary | Key sections (with line numbers) | Relevance to planning stages |
|---------------|---------------|----------------------------------|------------------------------|
| docs/narrative-v70-codex-orchestrator.md | Scoped CO contract and archived evidence | ownership 3–7; constraints 9–14; minimal contract 16–28; gates 30–38; archive 40–63; handoff 65–79 | All slices and compilation |
| PLAN_NARRATIVE.md | Sole Narrative queue | commitments 13–22; CO row 54; deferred scope 82–88 | Scope and later acceptance |
| PLAN.md | Shared authority/persistence/ownership and delivery gates | persistence 79–98; resource ownership 100–108; shared semantics 116–144; integrity 210–245 | Native reuse and boundaries |
| 00_Meta/CONTENT_HANDLING.md | Evidence, confidentiality and interruption recovery | actual context 5–9; responsible handling 11–18; recovery 20–26 | All stages |
| AGENTS.md | Repository instructions | development 3; gameplay 5 | All stages |
| Installed package docs/TMUX_USAGE.md | Development worker lifecycle | planning 17–34; execution 36–76 | Team orchestration only |
| Run model-routing.json | Supplied economic routing snapshot | profiles and roles | Every planning/execution assignment |

## 5. Slices

Source globs below are exclusive review ownership. Shared controlling docs above are context only. Follow narrow symbol references as needed without expanding review ownership. No worker edits source or runs inference/gameplay.

| # | name | paths/globs | repo | executor | why grouped | risk | review focus | rough diff size |
|---|------|-------------|------|----------|-------------|------|--------------|-----------------|
| 1 | Installed CLI and confinement capability | installed scripts/pane_runner.py, scripts/tmux_workspace.py, scripts/probe_runtime.py, bin/codex-plan, bin/codex-kickoff, bin/codex-team, docs/TMUX_USAGE.md; installed codex version/help | Installed Orchestrator | teammate | one transport/confinement contract | high | exec schema/ephemeral flags, actual sandbox/tool/MCP/env surfaces, no-inference dry-run, capability gaps, reuse vs manual fallback | no branch diff; bounded launch/dispatch/probe symbols ~350 relevant lines plus help |
| 2 | Native Prime lifecycle and authority seam | age_runtime/mythos/prime_exchange.py, prime_host.py, creative_exchange.py, prime_bindings.py, prime_reconciliation.py, prime_profiles.py, prime_shared_supplement.json | AGE | teammate | existing prepare/settle/closing authority | high | imperative packet reuse, failure windows, one writer, receipts, proposal/consent/native separation, smallest adapter seam | no diff; ~400 relevant lines, binding helpers as references |
| 3 | Role packet, provenance and native entry contract | age_runtime/mythos/projections.py, age_runtime/interfaces/narrative.py, age_runtime/mythos/narrative_memory.py; age_runtime/mythos/mythos.py and game.py public/referee/commit/replay symbols only; 00_Meta/CHAT_GAMEPLAY.md | AGE | teammate | actor scope and native operation ingress | high | distinguish public/GM packet, scoped facts/source pins, valid choices, accepted prose, stale binding, optional resources, narrow validated operations | no diff; selected functions ~400 relevant lines; follow symbols only |
| 4 | Offline qualification and recovery evidence | tests/test_prime_exchange.py, test_prime_host.py, test_prime_seal_host.py, test_creative_exchange.py, test_explicit_resource_fidelity.py, test_prime_profiles.py; tools/run_e2.py; .github/workflows; README.md test instructions | AGE | teammate | bounded fixture/verification contract | medium | executable focused checks, failure/duplicate/interrupt matrix, synthetic canaries, unchanged originals, replay/paired verification, gaps vs existing tests | no diff; representative test cases/runner ~350 relevant lines |

## 6. Recommended review order

1. Slice 1 checks whether actual automation can satisfy the boundary; Slice 2 checks the highest-risk native seam.
2. Slices 3 and 4 independently verify actor input and fixture qualification.
3. Triage findings, make genuine missing decisions visible, then dispatch the separate Plan Writer. Independent source scopes permit four concurrent reviewers after the slice-map gate.

## 7. Verification per slice

| Slice | Verification |
|-------|--------------|
| 1 | Read installed source and CLI --version/--help only; existing launcher --dry-run only after checking help; never start an inference, install, inspect secrets/config dumps or alter external files. Hash relevant installed scripts to compensate for unavailable Git snapshot. |
| 2 | Trace prepare/dispatch/settle/synchronize/backup/fork branches and cite exact symbols/lines; static review only, existing lifecycle tests assigned to Slice 4. |
| 3 | Trace scoped projection and actual native validation path; inspect source references/optional-resource handling; static review only. |
| 4 | Inspect unittest discovery instructions and existing tests; run only focused offline tests with PYTHONDONTWRITEBYTECODE=1 and disposable synthetic fixtures if they do not write outside docs/plans or temporary directories; record commands/results and unverified OS boundary. |

## 8. Teammate assignment per slice

Routing policy SHA256: `8157d306aa87eaec84a7e41d1dfea3b3b7c5d94abd44a8638a36649280a4e99b`. Role-context and working directory stay the primary AGE checkout. Prepared role instructions are loaded by package dispatch; labels alone do not load roles. Report model/runtime errors without substitution or cost-increasing retries.

| Slice | Teammate name | Role | Model profile | Model | Effort | Skills | Tools |
|-------|---------------|------|---------------|-------|--------|--------|-------|
| 1 | CO-CLI | team_slice_reviewer | mechanical | gpt-6-luna | high | package plan-branch | read-only shell/file search; no inference |
| 2 | CO-Native | team_slice_reviewer | mechanical | gpt-6-luna | high | package plan-branch | read-only source search |
| 3 | CO-Packets | team_slice_reviewer | mechanical | gpt-6-luna | high | package plan-branch | read-only source search |
| 4 | CO-Fixtures | team_slice_reviewer | mechanical | gpt-6-luna | high | package plan-branch | read-only search; focused offline unittest |
| compile | CO-Plan-Writer | team_plan_writer | planning | gpt-6.1-sol | high | package plan-branch | read approved artifacts/template/validators; write final plan only |

## 9. Skip or skim

| Path/glob | Skip or skim | Why |
|-----------|--------------|-----|
| Historical gameplay archives, private HA.3 bytes and full raw prompts | skip | no live play or private-source acquisition; reference pins and future compatibility gate suffice |
| Other Prime catalogs, scenario fixtures, Strategic runtime, UI/service, MR | skip | unrelated to bounded transport seam |
| Full external scheduler/QA implementation | skim only dispatch confinement/lifecycle symbols | no external implementation or scheduler work |

## Meta

- Default branch: main (origin/main).
- Initial HEAD: d9067762b63636edba496b1b97c825e9f5631d1b. Current HEAD/base: dcfbcca0dc1d961bc210af017403a525c24f449b (PR 802).
- PR: none; no committed feature delta.
- Created: 2026-12-07.
- Context: `_context/co-integration/main-meta.txt`, `_context/co-integration/main-diff.patch`, `_context/co-integration/main-diff.stat`. Empty patch/stat mean a zero-diff initial branch, not missing evidence. Prior tracked branch snapshots were preserved unchanged.
- Review gate: user approved all four reviewers and separate Plan Writer on 2026-12-07. All work remains planning only; execution approval pending.
- Local commit: not made; v70:28 preserves the no-unapproved-commit boundary. Planning artifacts remain available for review; no publication authorized.

## Team orchestration

| Setting | Value |
|---|---|
| Backend | tmux |
| Maximum workers | 4 |

## Reconciliation and recovery

Current baseline supersedes the Phase 1 source snapshot only; initial evidence remains under `_context/co-integration/`. Current bootstrap is `_context/co-integration/current/`. Intervening diff is `_context/co-integration/intervening-main.patch`. PR 802 adds generic DXD roster-derived provisioning and shared literal coverage while retaining frozen Second Whistle/Seal adapters. Do not replace this with a new source compiler or reprovision admitted sessions. Review real reconcile/source-review guards and explicit quiescent mid-session opt-in. Historical close12/current-engine compatibility remains unverified.

Workspace hooks state is `no_hooks=true`: preserve it and existing native hooks; package inline hook registration is suppressed. No global/project hook configuration edits are authorized. Development subprocess isolation evidence is separate from synthetic OS/tool denial tests and future live role/model qualification. Existing user approval authorizes planning delegation, not gameplay spending.

Recovery: inspect package `jobs` and unchanged artifacts before any redispatch. No completed assignment is repeated merely because a reply was interrupted. If allowance/runtime access fails, retain raw status and artifacts and stop paid work; list missing reviews/writer/validation stages explicitly. Do not increase model cost or silently substitute routes.

## Durable run ledger

| Assignment | Artifact | Route/profile/model/effort | Policy SHA256 | State |
|---|---|---|---|---|
| CO-CLI / Slice 1 | main-findings-merged.md (Slice 1) | team_slice_reviewer / mechanical / gpt-6-luna / high | 8157d306aa87eaec84a7e41d1dfea3b3b7c5d94abd44a8638a36649280a4e99b | approved/merged; completed and closed; job CO-CLI-5d06c8ad |
| CO-Native / Slice 2 | main-findings-merged.md (Slice 2) | team_slice_reviewer / mechanical / gpt-6-luna / high | 8157d306aa87eaec84a7e41d1dfea3b3b7c5d94abd44a8638a36649280a4e99b | approved/merged; completed and closed; job CO-Native-f82a62ec |
| CO-Packets / Slice 3 | main-findings-merged.md (Slice 3) | team_slice_reviewer / mechanical / gpt-6-luna / high | 8157d306aa87eaec84a7e41d1dfea3b3b7c5d94abd44a8638a36649280a4e99b | approved/merged; completed and closed; job CO-Packets-82817844 |
| CO-Fixtures / Slice 4 | main-findings-merged.md (Slice 4) | team_slice_reviewer / mechanical / gpt-6-luna / high | 8157d306aa87eaec84a7e41d1dfea3b3b7c5d94abd44a8638a36649280a4e99b | approved/merged; completed and closed; job CO-Fixtures-c7c7baea |
| CO-Plan-Writer | main-development-plan.md | team_plan_writer / planning / gpt-6.1-sol / high | 8157d306aa87eaec84a7e41d1dfea3b3b7c5d94abd44a8638a36649280a4e99b | completed/closed; both validators OK; job CO-Plan-Writer-fe59428c |

## Final planning gate

Four independent slices and separate Plan Writer completed. Findings validation passed before merge/cleanup. Development plan traces all 45 requirements across five S/M tasks and explicit owner deferrals. Both required validators printed OK and exact kickoff dry-run exited 0 with only AGE as an edit Git repository, Backend tmux and Maximum workers 4. Source HEAD remains dcfbcca0dc1d961bc210af017403a525c24f449b; tracked diff is empty and all created artifacts are under docs/plans. No product implementation, new gameplay/model probe, external edit, hook/config change, commit or publication occurred. User review before separate execution remains outstanding. Actual independent role-model behavior, information isolation and live qualification remain distinct unverified gates.

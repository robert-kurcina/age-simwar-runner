PLAN BRIEF v1
Mode: read-only
Model: gpt-6-luna
Effort: high
Model profile: mechanical
Task: Slice 4 review — CO-Fixtures
Role: team_slice_reviewer / CO-Fixtures
Repo: /Users/kitrok/projects/age-simwar-runner (read-only source)
Primary repo: /Users/kitrok/projects/age-simwar-runner
Role-context: /Users/kitrok/projects/age-simwar-runner
Skills: /Users/kitrok/codex-team-orchestration/codex/skills/plan-branch/SKILL.md
Skills to load first: /Users/kitrok/codex-team-orchestration/codex/skills/plan-branch/SKILL.md
Tools: read-only shell/file search; apply_patch for assigned findings only; package complete-agent for lifecycle report
Requirements: R-11–R-17, R-19–R-24, R-26; preserve all applicable rows in /Users/kitrok/projects/age-simwar-runner/docs/plans/main-plan.md
References: /Users/kitrok/projects/age-simwar-runner/docs/plans/main-plan.md; /Users/kitrok/projects/age-simwar-runner/docs/narrative-v70-codex-orchestrator.md; /Users/kitrok/projects/age-simwar-runner/PLAN.md; /Users/kitrok/projects/age-simwar-runner/PLAN_NARRATIVE.md; /Users/kitrok/projects/age-simwar-runner/00_Meta/CONTENT_HANDLING.md; /Users/kitrok/projects/age-simwar-runner/AGENTS.md
Template: /Users/kitrok/codex-team-orchestration/codex/skills/plan-branch/templates/findings-slice.md
Helpers: /Users/kitrok/codex-team-orchestration/codex/skills/plan-branch/scripts/
Routing policy: /Users/kitrok/.agents/codex-team/plans/plan-cvqgdhwz/model-routing.json
Policy SHA256: 8157d306aa87eaec84a7e41d1dfea3b3b7c5d94abd44a8638a36649280a4e99b
Constraints: Read-only source; write repository files only to assigned findings artifact. No product code, delegation, branching, committing, publishing, installs, global settings changes, or gameplay/model inference. Package-managed lifecycle report in assigned job directory is allowed; no other artifacts outside primary docs/plans. No nested delegation.
Write: /Users/kitrok/projects/age-simwar-runner/docs/plans/main-findings-slice-4.md

Review ONLY Slice 4 from /Users/kitrok/projects/age-simwar-runner/docs/plans/main-plan.md. Exclusive source scope (all source paths absolute under /Users/kitrok/projects/age-simwar-runner): tests/test_prime_exchange.py, tests/test_prime_host.py, tests/test_prime_seal_host.py, tests/test_creative_exchange.py, tests/test_explicit_resource_fidelity.py; tools/run_e2.py; .github/workflows; README.md test instructions.
Shared controlling references are context only; do not duplicate findings owned by another slice. If necessary, flag an out-of-scope dependency explicitly to the lead.
Focus: Inspect existing offline tests/runner and recommend a bounded acceptance matrix for schema/binding failures, duplicates, late responses, interruption/recovery, unchanged originals, replay/paired closings, and two-role synthetic canaries. Run focused existing unittest modules only with PYTHONDONTWRITEBYTECODE=1 if they write exclusively disposable temporary fixtures; otherwise give the exact command and honest limitation. Do not run repo-root smoke commands that write checkpoint.json or output dirs. No model inference, live scenario/HA.3 restoration, external tools/config changes or generic benchmark. Distinguish fake-process tests from actual OS filesystem/tool containment qualification and future model/gameplay qualification.

Use supplied findings template with exact branch main and slice 4. Findings only, severity ordered, no praise. Each real finding must cite precise source path:line/symbol, impact, suggested plan adjustment and verified/unverified spot-check status. Do not manufacture findings by repeating requirements without source-specific evidence. Keep exactly one Orchestrator triage block with Decision: PENDING. Full questions and numbered suggested choices must go to the lead in your report and mark blocked; do not ask the user or infer consent from defaults/time. Genuinely hard architectural decisions return to lead; do not self-escalate model cost.
Use absolute paths above, not implicit lead history. Report concise counts by severity, commands run and unavailable verification. Finish via package complete-agent using your dispatch-provided lifecycle instructions.

User-approved reconciliation amendment (controlling): current main is dcfbcca0dc1d961bc210af017403a525c24f449b, advanced from Phase 1 d9067762. Read /Users/kitrok/projects/age-simwar-runner/docs/plans/_context/co-integration/intervening-main.patch as shared change context and the updated ledger. Preserve existing hooks; no_hooks=true in this planning workspace suppresses package injection without disabling native hooks. Distinct contexts and information isolation require separate qualification. No new scheduler, persistent orchestration database, source compiler or creative subsystem. Keep all completed artifacts/outstanding work durable if allowance/runtime fails. No silent retry or cost escalation.
Slice 4 scope additionally includes /Users/kitrok/projects/age-simwar-runner/tests/test_prime_profiles.py; include current generic roster/profile regression and frozen legacy checks in bounded fixture verification. Requirements additionally R-32 and R-34.

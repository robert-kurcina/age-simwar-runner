PLAN BRIEF v1
Mode: read-only
Model: gpt-6-luna
Effort: high
Model profile: mechanical
Task: Slice 1 review — CO-CLI
Role: team_slice_reviewer / CO-CLI
Repo: /Users/kitrok/codex-team-orchestration (read-only source)
Primary repo: /Users/kitrok/projects/age-simwar-runner
Role-context: /Users/kitrok/projects/age-simwar-runner
Skills: /Users/kitrok/codex-team-orchestration/codex/skills/plan-branch/SKILL.md
Skills to load first: /Users/kitrok/codex-team-orchestration/codex/skills/plan-branch/SKILL.md
Tools: read-only shell/file search; apply_patch for assigned findings only; package complete-agent for lifecycle report
Requirements: R-1–R-7, R-15–R-18, R-25, R-28, R-30; preserve all applicable rows in /Users/kitrok/projects/age-simwar-runner/docs/plans/main-plan.md
References: /Users/kitrok/projects/age-simwar-runner/docs/plans/main-plan.md; /Users/kitrok/projects/age-simwar-runner/docs/narrative-v70-codex-orchestrator.md; /Users/kitrok/projects/age-simwar-runner/PLAN.md; /Users/kitrok/projects/age-simwar-runner/PLAN_NARRATIVE.md; /Users/kitrok/projects/age-simwar-runner/00_Meta/CONTENT_HANDLING.md; /Users/kitrok/projects/age-simwar-runner/AGENTS.md
Template: /Users/kitrok/codex-team-orchestration/codex/skills/plan-branch/templates/findings-slice.md
Helpers: /Users/kitrok/codex-team-orchestration/codex/skills/plan-branch/scripts/
Routing policy: /Users/kitrok/.agents/codex-team/plans/plan-cvqgdhwz/model-routing.json
Policy SHA256: 8157d306aa87eaec84a7e41d1dfea3b3b7c5d94abd44a8638a36649280a4e99b
Constraints: Read-only source; write repository files only to assigned findings artifact. No product code, delegation, branching, committing, publishing, installs, global settings changes, or gameplay/model inference. Package-managed lifecycle report in assigned job directory is allowed; no other artifacts outside primary docs/plans. No nested delegation.
Write: /Users/kitrok/projects/age-simwar-runner/docs/plans/main-findings-slice-1.md

Review ONLY Slice 1 from /Users/kitrok/projects/age-simwar-runner/docs/plans/main-plan.md. Exclusive source scope (all source paths absolute under /Users/kitrok/codex-team-orchestration): scripts/pane_runner.py, scripts/tmux_workspace.py, scripts/probe_runtime.py, bin/codex-plan, bin/codex-kickoff, bin/codex-team, docs/TMUX_USAGE.md; installed codex --version/--help only.
Shared controlling references are context only; do not duplicate findings owned by another slice. If necessary, flag an out-of-scope dependency explicitly to the lead.
Focus: Evaluate installed CLI and confinement capability: actual exec --output-schema/ephemeral flags, request framing, sandbox/file reads and tools/MCP/environment surfaces. Read help/version and no-inference launcher dry-run only after checking supported syntax. Never execute a model/probe inference or spawn a child. Hash relevant source files; installed package is not a Git worktree (snapshot helper already reported that). Determine smallest AGE-owned reusable transport seam vs explicit manual-transfer fallback. Be precise about what static/help evidence cannot prove; no privacy claim from cwd/read-only/ephemeral. Do not inspect real environment values, credentials, global config dumps or private data. Include relevant version/help output summaries and hashes in findings; no additional repo artifact.

Use supplied findings template with exact branch main and slice 1. Findings only, severity ordered, no praise. Each real finding must cite precise source path:line/symbol, impact, suggested plan adjustment and verified/unverified spot-check status. Do not manufacture findings by repeating requirements without source-specific evidence. Keep exactly one Orchestrator triage block with Decision: PENDING. Full questions and numbered suggested choices must go to the lead in your report and mark blocked; do not ask the user or infer consent from defaults/time. Genuinely hard architectural decisions return to lead; do not self-escalate model cost.
Use absolute paths above, not implicit lead history. Report concise counts by severity, commands run and unavailable verification. Finish via package complete-agent using your dispatch-provided lifecycle instructions.

User-approved reconciliation amendment (controlling): current main is dcfbcca0dc1d961bc210af017403a525c24f449b, advanced from Phase 1 d9067762. Read /Users/kitrok/projects/age-simwar-runner/docs/plans/_context/co-integration/intervening-main.patch as shared change context and the updated ledger. Preserve existing hooks; no_hooks=true in this planning workspace suppresses package injection without disabling native hooks. Distinct contexts and information isolation require separate qualification. No new scheduler, persistent orchestration database, source compiler or creative subsystem. Keep all completed artifacts/outstanding work durable if allowance/runtime fails. No silent retry or cost escalation.
Slice 1 scope additionally includes installed scripts/team.py hook collision/command construction symbols only; static evidence of existing hook preservation, not global config dumps. Requirements additionally R-33–R-36.

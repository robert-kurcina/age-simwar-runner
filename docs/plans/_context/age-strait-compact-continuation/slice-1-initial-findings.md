# Findings: age-strait-compact-continuation — Slice 1

> Phase 2 artifact. Findings only. Severity ordered.

## Slice

- **Name:** Runtime and resume
- **Paths/globs:** `age_runtime/core/checkpoint.py`; `age_runtime/core/runner.py`; `age_runtime/core/strategic_interaction.py`; `age_runtime/core/strategic_state_only.py`; `scenarios/qualification/strait-compact-s5a.json`; private `runtime.py`, `quiet.py`, `verify.py` and Months 46–48 records
- **Review focus:** Verified resume source, actual import and replay interfaces, Month 48 commit at minute 2,073,600, separate scenario end at 2,073,601, compatibility, and safe recovery

## Findings

### Blockers

1. **The cycle-level operation for the one-minute terminal closure remains unverified.**
   - Evidence: `scenarios/qualification/strait-compact-s5a.json` sets `turn_minutes` to 43,200 and `end_minute` to 2,073,601. `age_runtime/core/runner.py::advance` caps an individual native runner step at `end_minute`. The scoped private `quiet.py` imports `strategic_cycle.review_advance` and `confirm_advance`, alters the zero-round guard at runtime, and requires an explicit `standing_authority` field. The private `verify.py` replays committed months only; current evidence has no `month-48.json`, `month-48-context.json`, or committed Month 48 advance.
   - Impact on plan: A raw runner step from 2,073,600 can reach 2,073,601, but this does not establish that it is an authorized strategic-cycle closure or that it produces the required terminal status. The cycle API and its authorization basis are outside this slice.
   - Suggested plan adjustment: Route this narrow question to a stronger prepared reviewer with the `strategic_cycle.py` and any needed settlement dependencies in scope. Require an explicit decision procedure and read-only spot-check for either (a) a native cycle-level closure with a documented authority basis and resulting minute/status, or (b) a documented reason no additional native closure applies. Do not treat Month 48 commit as terminal proof or use `quiet.py` source rewriting as an assumed production step.
   - Spot-check: unverified; the Month 48 boundary and terminal closure do not yet exist in the inspected evidence.

### High

1. **Two assigned runtime source paths do not exist at either reviewed revision.**
   - Evidence: `rg --files age_runtime/core` and `git ls-tree -r --name-only 487da7514d9091fd799dc9809bb72c160f4c7627 age_runtime/core` contain `runner.py` and `strategic_interaction.py`, but no `checkpoint.py` or `strategic_state_only.py`. Private `runtime.py` imports `runner`, `strategic_cycle`, `strategic_interaction`, `faction_deliberation`, and `strategic_settlement`; `verify.py` imports `runner`, `strategic_cycle`, and `strategic_agent_pilot`.
   - Impact on plan: An execution task that follows the listed paths literally will miss the checkpoint verifier and the runtime actually used for this campaign. `strategic_cycle.py` and `strategic_settlement.py` are concrete dependencies but are outside this slice.
   - Suggested plan adjustment: Correct the runtime path map to `age_runtime/core/runner.py` and `age_runtime/core/strategic_interaction.py`; name `age_runtime/core/strategic_cycle.py`, `age_runtime/core/strategic_settlement.py`, and `age_runtime/interfaces/strategic_agent_pilot.py` as dependencies requiring a separately scoped review or explicit lead acceptance. Keep the existing `runtime.py` sequence: `collect`, `prepare`, `stage`, then `advance`; `stage` calls `validate_consent`, checks `ready_for_referee_confirmation`, and confirms the round. `strategic_interaction.review` is advisory only and explicitly carries no consent, execution, persistence, or time-advance authority.
   - Spot-check: verified by current checkout file inventory and pinned-revision tree.

### Medium

1. **Resume and deterministic replay need the context checkpoint and an import-aware verifier invocation.**
   - Evidence: Private `runtime.py` chooses `month-47-context.json` for round 1 when present, then calls `runner.verify_checkpoint`. Its SHA-256 is `1012dac98e759d5b4bf34ab641d18755ac44a92561b10c54dd6a7dba28e41cc9`, matching the goal; its minute/turn are 2,030,400/47 and its scenario digest matches the current scenario. The ordinary `month-47.json` has the expected separate SHA-256 `e20d869dda0ffac3e5b433cb1cb097f0688f7cdffc3145824d929885473361b9`. `month-48.json` and `month-48-context.json` are absent. Running `python3 <private-run>/verify.py` without an import path failed with `ModuleNotFoundError: age_runtime`; `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<repo> python3 <private-run>/verify.py` passed and reported deterministic replay through Month 47. The private 48-prefixed files are unestablished artifacts, not a committed Month 48 state.
   - Impact on plan: Resuming from the bare Month 47 checkpoint can omit the verified context update. A verifier launched without the repository import root fails before checking replay. The successful replay proves only through Month 47, not the requested boundary or terminal end.
   - Suggested plan adjustment: Pin the resume input to `month-47-context.json` unless a newer checkpoint is independently verified; verify its SHA-256 and scenario identity before fresh Month 48 collection. Preserve the unestablished 48-prefixed artifacts as quarantined and collect a fresh scoped window. For execution replay use `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<absolute-repo> python3 <absolute-run>/verify.py`, then verify the newly committed Month 48 state and its exact minute separately. Do not claim terminal status from the Month 48 replay.
   - Spot-check: verified through Month 47 with the command above; Month 48 and terminal checks remain unverified.

## None found

No other slice finding is asserted. Current HEAD is `495f21de019829580026d562aa92714577963b61`; the private `revision.txt` names the pinned `487da7514d9091fd799dc9809bb72c160f4c7627`. The reviewed `runner.py`, `strategic_interaction.py`, and scenario have no diff between those revisions. `verify.py` replayed committed months 25–47 successfully against the current checkout. No campaign state was advanced or written.

## Orchestrator triage

Decision: RE-RUN
Notes: RE-RUN same logical reviewer Runtime-Resume via team_slice_reviewer, profile review, Sol/high; include actual cycle, settlement, establishment and directly required dependencies. Resolve terminal applicability and capacity stop conditions. No user decision needed to perform this read-only review; no source edit or cost retry loop authorized.

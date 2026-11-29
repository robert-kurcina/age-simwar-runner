# Strategic Chat play qualification — facilitator run card

This is a **play procedure**, not an additional engine or a fictional SH44SER source. Use it to run a bounded player-led strategic session with the current executable runtime and record reproducible evidence. Follow [PLAN_STRATEGIC.md](../PLAN_STRATEGIC.md) for scope and qualification state.

## Entry checks

1. Use a pinned `age-simwar-runner` main-branch revision and an authorized, pinned scenario package. Run `python game.py list` and `python game.py describe <campaign> <scenario>`; present only scenarios actually listed as executable. Private SH44SER package selection requires authorized access. Do not silently fall back to invented canon or a public civic fixture and call it SH44SER.
2. Run scenario validation and create the initial checkpoint with the existing Python entry points. Retain the exact scenario digest, engine revision, scenario source revision, seed (if configured) and checkpoint. Do not use an LLM summary as game state.
3. Identify the player's faction, its observable objectives, time horizon and 6/12/24 Critical Decision pacing target when specified. A target is advisory; simulation Turns and conversation exchanges do not consume decisions automatically.
4. Give the player only their actor-local observation. Keep referee checkpoint and other factions' unseen interests private. A report delay, missing key or unknown circumstance must remain unknown.

## One playable strategic exchange

1. **Situation.** State the current Turn/date, changed observable circumstances, faction goals, known commitments, capacities or bottlenecks and outstanding deadlines. Differentiate observed facts from LLM inferences.
2. **Tension.** Present two or more materially different *legal* courses of action, including a plausible refusal/delay when appropriate. Explain opportunity costs and what is uncertain; avoid fabricated odds or outcomes. If no consequential choice exists, offer deliberate waiting and advance only with explicit player authorization; do not invent pressure.
3. **Commitment.** Ask for the player's intent and confirmation only when necessary to identify a supported operation. Use `commit_decision` with a unique stable decision ID, revision-bound command and legal action for a genuinely consequential commitment; routine inspections, negotiations and follow-through do not count as new Critical Decisions. The model chooses the interpretation; scripts decide validity.
4. **Other factions.** For configured model factions, use their actor-local `faction_packet` and record a legal choice or abstention through `accept_faction_choice`. Do not show the player's hidden state to them, or infer their private plans from referee state.
5. **Resolution.** Execute the supported engine operation(s) and `advance` only when required. Reject invalid or stale proposals; do not narrate an unexecuted effect as real. Re-open the player's `observe` projection and show the actual outcome, changed reports, unanswered questions and the next choice.
6. **Evidence.** Preserve the checkpoint and ordered inputs for `verify_checkpoint`; distinguish an accepted legal request from a fulfilled effect, observed information from current referee truth, and canonical history from hypothetical play divergence.

## Matrix gameplay path

For matrix sessions, use the compact referee and faction inference procedures
in [CHAT_GAMEPLAY.md](../00_Meta/CHAT_GAMEPLAY.md#strategic-matrix-conversational-cycle).
Do not require the player to handle JSON or commands. On the local terminal,
enter ordinary-language orders, confirm the displayed reviewed proposal, and
enter next to authorize one simultaneous turn. With a configured loopback
model, each pending independent faction receives a separate compact packet;
one exact historical order recall round is available to each model. Any
invalid or unresolved choice blocks advancement. Previously confirmed player
orders remain pending on disk. No synthetic abstention, hidden-data disclosure,
or fallback to a remote model. Dynamic negotiation is not supported by the
local batch adapter; use the existing sequential facilitator procedure.

Test both successful resolution and failed inference followed by resume from
the last committed checkpoint. Record serialized packet sizes and actual
model token usage where available; mocked choices do not qualify model behavior.
Verify that changing the conversation does not change the checkpoint or erase
accepted rulings. The terminal is a minimal operational interface, not a claim
of completed staff-style UX or historical calibration.

## Qualification matrix

Run the **same pinned scenario** through at least two plausible player strategies with the same frozen setup and independent factions. An abstention or delayed commitment should be one candidate when legal. Preserve:
- initial and final scenario/checkpoint hashes, source and engine revisions, and ordered decision IDs;
- at least one intermediate actor-local observation per path, plus an actual changed condition, project, agreement or resource where available;
- the opportunity cost and causal explanation grounded in recorded request/effect ledgers, not imagined prose;
- the independent factions' actual recorded choices, their visibility boundaries, and events that matter even when the player does nothing;
- exact replay verdict for each path and a comparison of materially different intermediate states or conclusions;
- player feedback on whether choices were understandable, consequential, surprising and worth revisiting.

A successful CI run or mechanical branch comparison is **not** experiential acceptance. If the candidate scenario cannot produce consequential alternatives without new rules, document the specific gameplay blockage before changing the shared engine. Keep the Fallout coalition setting historically bounded; any pre-2003 institution or 2044 national statistic used in a 2003 episode requires direct dated evidence or explicit scenario-review assumption.

## Stop conditions

Stop and record BLOCKED (rather than improvise mechanics) if the required authorized scenario is unavailable, the engine fails verification, a rule necessary to resolve the player's action does not exist, hidden data would have to be exposed, or source revisions cannot be frozen. Preserve the last valid checkpoint. Narrative scenario qualification follows its own plan.

## Consequential diplomatic decisions

When the player explicitly commits to a consequential proposal, counteroffer, acceptance or refusal, record it as one Critical Decision and one negotiation command atomically. For private sessions use `python play.py private commit-decision SESSION DECISION_ID --intent "CONFIRMED INTENT" --negotiation COMMAND.json --revision REVISION`. Use `--action` instead for a conventional order, or neither for deliberate abstention. The two effect options are mutually exclusive. Do not submit the same negotiation separately or record an artificial abstention to count it. Ordinary negotiation remains available without advancing the pacing count. A negotiated commitment is not guaranteed settlement: the existing due date, counterparty consent and resource checks still decide the result. The LLM and player determine significance; the script validates the command and records the choice, rather than trying to infer dramatic value from command type.


## Local scripted matrix qualification

From the runner root, execute:

```sh
python -m age_runtime.core.matrix_qualification /private/inventory.json /private/cases.json /private/new-results
```

Use the actual private inventory and action IDs. The cases file is an array
of objects with exactly scenario, actor and preference. Example using the
public synthetic fixture's identifiers (an inventory wrapping that fixture
is required):

```json
[
  {"scenario":"quarterly-matrix-synthetic","actor":"patron_a","preference":["patron_a_routes","patron_a_cohesion"]},
  {"scenario":"quarterly-matrix-synthetic","actor":"patron_a","preference":[]}
]
```

A preference list selects the first opening-feasible action, or deliberately
waits if none is feasible. An empty list always waits. Null selects the
actor-local weighted goal heuristic. All other factions independently use
that same heuristic with their own observations and ordered objectives;
it is a deterministic scripted baseline, not independent LLM inference.
It does not anticipate rival actions, invent custom orders or predict net
outcomes. A goal already met may cause the heuristic to abstain, which is
a limitation rather than evidence of good strategic judgment.

The output directory must not exist; keep it outside version control.
Each case saves opening and every resolved checkpoint, verifies each from
disk, and records actual submitted orders, fulfillment, net matrix changes,
first boundary hits, terminal goals and values, compact versus legacy
faction packet UTF-8 JSON sizes, and measured local reload/replay time.
The comparison file includes an opening-basis digest excluding only scenario
ID and model-faction routing; compare equivalent starts before attributing
differences to policy. Reports include referee-only information. Do not
upload or paste them wholesale into a player or faction conversation.
A failed case stops execution and leaves earlier verified checkpoints intact.
No tokens, canonical approval, live-model competence or author acceptance
are claimed. Use actual Chat/loopback model play separately for those gates.


## Terminal strategic debrief

At a completed matrix session, the existing private briefing and staff-brief
commands expose campaign_evidence. The local terminal renders the same
evidence without model inference. This includes opening-to-final changes
for currently observed matrix conditions, all reviewed own orders and
fulfillment counts, summed accounted contributions, own reserve allocation,
spending, release, consumption and recovery, and account-specific stock
expenditure, transfers, production and losses. Objective outcomes retain
the existing uncertainty and terminal semantics. Delayed or unknown reports
do not establish final conditions. No foreign account balance or foreign
order ledger is exposed. A net change is not attributable to a particular
intervention merely because the intervention contributed in the same period.
Influence does not establish an independently authorized policy or consent.
The debrief does not assert a counterfactual outcome, infer motives, or
assign a new victory score. No further orders are invited after completion.


## Author UAT handoff — feature closure

The private historical opening remains an unreviewed rehearsal. Extract the
private archive outside the repository; do not publish its inventory,
scenario data, checkpoints or referee-only reports. Update the local runner
to the merged terminal-accounting repair (#354) or a later tested revision.
From its root, select the scenario and actor IDs from the private inventory
and use a fresh checkpoint for each perspective.

```sh
python play.py private list /private/inventory.json
python play.py private rehearse /private/inventory.json SCENARIO_ID ACTOR_ID /private/session.json
python play.py private staff-brief /private/session.json
python play.py private interactive /private/session.json --model MODEL_ID --base http://127.0.0.1:1234/v1
```

The model identifier and loopback endpoint must match an actually running
local OpenAI-compatible server. The interactive command resumes the pinned
checkpoint; omit inventory and owners on resume. A model or validation error
must leave the interval unresolved, not silently substitute scripted decisions.
Use the existing Chat-first instructions separately to qualify the
conversational experience. Do not disclose full referee checkpoints or rival
packets to a player-controlled faction.

Minimum acceptance exercise:

- Run one complete eight-quarter campaign from each divine perspective.
  Retain the same baseline opening and document different strategies.
- Exercise at least one direct intervention, indirect political intervention,
  deliberate restraint and reviewed custom order where feasible. Inspect
  actual costs and fulfillment; distinguish contribution from net outcome.
- Evaluate whether independent mortal decisions respond credibly to pressure
  without automatically obeying a Deity. Observe whether rivals adapt based
  on their own information and personality rather than optimizing hidden state.
- Stop and resume at an intermediate checkpoint; request an older own order
  using scoped recall. Verify that commitments and consequences survive and
  that the player is not shown hidden balances or intentions.
- At completion, inspect the terminal staff report and verify objective
  outcomes, campaign changes, owned resource totals and uncertain reports.
  No further orders or advance should be offered.
- Record any blocker with runner revision, scenario revision/digest,
  model ID, turn, actor, observed behavior, expected behavior and the smallest
  authorized reproduction. Keep private evidence local.

Accept, reject or request targeted correction based on the actual strategic
experience. Do not require a particular winner, historical ending, number
of crises or success rate. Scripted outcomes are calibration diagnostics,
not acceptance criteria. Do not expand the engine merely because an
optional feature is absent. Historical approval and the master independent
UAT gates remain separate.

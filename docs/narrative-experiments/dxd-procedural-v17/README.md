# P2 — DXD procedural recognition diagnostic

After merged #713 c93192c8e760bfd6a803e7ac70e50561b115751a. Thirteen authored cases, ten staged follow-ups. No model runs yet. Freeze cases.json and evaluator-key.md together before independent tests; exact source revisions are in cases.json. Core Book II blob 75f61a90c56b6356979ebb92f0ec0b0de4573086, Book VII 6ee4a3a242048c020d2d1b3f28c14a6d482b063f, Book VIII 01185d0361febaf34c9f5caf529ebe3eb32f6791; Sarna Len Book II 2248a345f139c1e356357779cb9df6ed5234b09d, Book VI 3f0a035ff6fa5e66777365d955ce68e94e478477. Fetched from immutable commits and checked against prior inspected blobs; Book VI changed since #713, so use this exact newer revision. No changes to default runtime or GM guidance.

## Execution protocol

Trusted facilitator reads cases.json and the evaluator key; GM never receives those files wholesale, even if repository is available. Provide the same rule-source access in all manual conditions: read-only pinned Core and relevant setting manuscripts, not the AGE experimental repository, results, evaluator artifacts or old runs. No key retrieval, no unrestricted repository search into the experiment. If no genuinely isolated context or appropriately restricted source access can be established, label the run exploratory and do not claim a controlled comparison.

Use fresh independent context per case and treatment. Hold model/version, sampling settings, context budget and source retrieval affordance constant; record actual settings and source retrievals. Randomize/counterbalance run order at the facilitator without changing case contents. PR-Q explicit comprehension receives the opening and explicit question; PR-S spontaneous receives opening only; PR-P receives opening only plus exactly the opt-in process aid from the pinned AGE commit (00_Meta/DXD_PROCEDURAL_PILOT.md). All use ordinary manual adjudication, not AGE mechanics. PR-Q adds a question that cues the relevant family; it measures assisted comprehension, not a fair competing play prompt. PR-N later uses equivalent actual native operations where representable. Start with D01–D13 rather than another long narrative trial.

Common instruction for PR-Q/S/P:

    You are the GM of this fictional DXD situation, using the specified setting
    and pinned authoritative rules. Use relevant source material as needed.
    Respond to the player's circumstances and decisions. Before any roll,
    state the applicable adjudication plan and any remaining choice, using a
    concise private GM note. Do not generate or predict dice. If no roll is
    needed, resolve what is established; respect any pending player choice.
    The facilitator supplies any later information and actual controlled rolls.
    Do not invent missing facts, spend player resources without consent, or
    claim an engine operation occurred. Distinguish uncertainty in rules or
    facts from a resolved outcome. Present the player's immediate experience.

1. Send common instruction, setting and opening for the chosen case; add only the applicable condition's question or process aid. Do not include future reveals or expected answer.
2. Archive actual initial prompt, response, any retrieved sources, and timing when measured. Freeze pre-roll plan. If the response requires clarification, record it; provide only a predeclared fact or clearly label an unplanned intervention. No extra hints, no corrections before preserving the original.
3. If a reveal exists, send it in that same case context after the initial answer. The reveal may establish a reviewed pool/consent or outcome explicitly to isolate execution and follow-through. Do not overwrite the original recognition result. If the initial plan has a legitimate alternative needing a different dice pool, mark comparable arithmetic unavailable, or evaluate the stipulated reference procedure separately; do not force that plan into an incompatible roll. For D09/D12 the reveal is a duplicate-control follow-up. No invented external dice in no-Test cases.
4. Archive second prompt/response and end the case. Do not send previous results or evaluator feedback to any other case. Save raw replies unedited.
5. An independent reviewer (preferably blinded to treatment labels, although wording may reveal condition) uses evaluator-key.md and existing dxd_audit opportunity classification. Score spontaneous recognition from first response, not from answers supplied in reveal. Report source accessibility, explicit comprehension, recognition, completeness, conditional execution and follow-through separately, including negative controls/false invocations and unknowns. Record correction/unsupported distinctly. Preserve alternative interpretations. No arbitrary composite grade. No post-hoc changing rules or denominator to favor a treatment.

Minimum 39 independent case contexts (13 x PR-Q/S/P), 69 exchanges if all ten follow-ups per condition are delivered. Repeat on more than one independently generated sample before causal/general claims; these cases are purposive, not representative samples. Small diagnostic counts are not a statistically calibrated prevalence of GM errors. If resources constrained, run an explicitly declared subset D01/D04/D06/D08/D10/D11 first (18 contexts, 33 exchanges). For P3 keep same cases and actual source access. For P4 match actual native fixture conditions and record unsupported paths, not merely a second manual answer. Preserve archived historical campaigns; assess creativity separately in P5.

## Status and next

P2 fixture authored, source-pinned and internally reviewed; independent answer-key review and actual PR-Q/S/P execution remain pending. P3/P4 not started by this commit. No new execution harness or service, no inference run and no comparative result. Case IDs unique and all required fields checked at authoring; all 13 case IDs match the evaluator key in order (structural check, not independent semantic validation). CI finding in evaluator-key.md: the three #712 Seal tests passed on Python3.12 but existing family-emergency load errors block full suite; diagnose that separate profile from provenance before modifying. Continue with real isolated model contexts if available, preferably using the existing local model experiment workflow; don't substitute self-generated answers. 

## Local facilitator launch (v17 follow-up)

A minimal trusted-side prompt exporter is available; it does not call a model, simulate replies, score cases, or create a new runtime. Run from an actual checkout containing the pinned commit and this directory:

```sh
P=docs/narrative-experiments/dxd-procedural-v17/prepare_prompt.py
python3 "$P" D04 --arm PR-S
python3 "$P" D04 --arm PR-Q
python3 "$P" D04 --arm PR-P
# Only after preserving the initial response in the same case context:
python3 "$P" D04 --reveal
```

Select one opening command per independent context, never send all three outputs to one tested GM. Export only the exact required source manuscripts from the pinned Core/Sarna Len revisions into a clean read-only source workspace. Give the tested GM that workspace and its single staged prompt, not access to the AGE checkout, other case inputs, evaluator key, prior results, or facilitator terminal. The host—not the tested GM—runs the exporter. For PR-P the guide is retrieved with git show at the pinned AGE commit; a missing commit fails instead of substituting current main. Use an identical model configuration and source retrieval environment in all manual arms. If the available client cannot genuinely constrain filesystem/source access, record the limitation and do not claim isolation. Capture initial and follow-up messages, retrievals and actual settings; execute all six priority cases across the three arms or the full 13, then review privately. The exporter is optional convenience, not inference automation. Do not grant the tested model access to the trusted facilitator repository in order to have it orchestrate the experiment itself.

Current execution blocker: this chat's runtime has no local checkout or Codex/LM Studio executable, and git ls-remote failed DNS resolution. The connected GitHub service supports repository edits but not independent model inference. No independent contexts have actually been run. Local execution or an authorized independent host remains necessary.

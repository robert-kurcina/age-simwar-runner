# III.S6 strategic experiential trial

Use the explicit experimental runner in age_runtime.interfaces.strategic_trial to compare matched opening checkpoints. It does not save or modify live sessions. A configured loopback model is required for actual inference; injected callbacks are for controlled tests only.

From the repository root in a Python session, load a synthetic rehearsal via start_rehearsal from age_runtime.core.draft_rehearsal. Use strategic/scenarios/qualification/inventory.json and either river-basin-relief-synthetic / water_board or disputed-succession-synthetic / council. Prepare a trusted shortlist of corpus ID/text pairs; ensure the text matches the corpus. Call paired(opening, model=actual_model_id, prompts=shortlist, approve_concern=review_callback). The callback must return an explicit boolean after semantic review; do not approve every proposal by default. Retain results privately because the final checkpoint and concern reviews contain hidden facts. The runner logs actor-visible before/after briefs, selected player intent, interpretation, concern review/admission and elapsed wall time. Compare both branches; they share opening but independent choices may diverge, so differences are not causal estimates.

Assess decision variety, strategic tradeoffs, institution-specific motivations, meaningful uncertainty, credible independent causes, preserved achievements, pacing, human stakes, player comprehension, terminal closure and inference burden. Record specific turn evidence, counterexamples and whether to adopt/refine/reject. Do not derive experiential ratings automatically from property totals.

Player decisions now contain an accounted-order intent and/or one exact reviewed permission command. A combined decision is staged on a detached session; the player receives a fresh actor-local interpretation/cost review and must explicitly approve before either part is committed. Declined or unresolved combinations commit neither part; diplomacy-only commands originate directly with the player and remain subject to native independent consent. Rejections advance only through the explicitly authorized experimental resolution. The current trial supports one diplomatic command per interval and no iterative clarification round; these are pilot interaction limits, not native campaign rules. Concern shortlist retrieval remains trusted/manual; actual local inference and human review have not been performed in CI. No remote fallback. Failures stop rather than replacing decisions with abstention. A complete independent-model trial remains a separate gate.

## Local executable trial

Start LM Studio's local server and use its exact loaded model identifier. From the repository root:

```sh
python -m age_runtime.interfaces.strategic_trial_cli \
  --inventory strategic/scenarios/qualification/inventory.json \
  --scenario disputed-succession-synthetic --actor council \
  --model YOUR_LOADED_MODEL_ID \
  --concern DSC-076 --concern DSC-099 --concern DSC-119 \
  --concern W-001 --concern W-034 \
  --max-turns 2 --output /tmp/succession-trial-01.json
```

Begin with a two-turn smoke trial; omit `--max-turns` for the entire horizon. Repeat for `river-basin-relief-synthetic` / `water_board` with a suitable shortlist such as DSC-007, DSC-016, DSC-104, W-034. The CLI binds exact corpus text, rejects duplicate/unknown/setting-specific IDs in synthetic trials, asks the trusted operator to review each proposed admission, and creates a new private result file only after successful completion. Keep it outside version control. A failed run does not save partial evidence; capture the error separately. No actual endpoint invocation is claimed by CI. Local model accessibility and inference quality must be verified by an operator.

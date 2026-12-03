# MC3 — Local Major NPC deliberation and private GM handoff
2026-12-02. Adapter implementation and transport fixture qualification; genuine independent inference and experiential episode remain blocked/unqualified.

## Invocation
Use a trusted verified checkpoint, a small operator-selected actor set, and an explicit model ID on an OpenAI-compatible local loopback endpoint. Run from repository root:

```sh
python -m age_runtime.interfaces.crucible_local deliberate CHECKPOINT.json vane hale --model MODEL_ID
```

The existing local_model.complete_json transport sends one single-message request per actor, temperature zero, max_tokens 1024, to a loopback /v1 endpoint. Every call uses its own actor packet from one opening revision; no actor sees another response or GM guidance. Separate HTTP requests are not proof that a particular server isolates inference or memory. No remote fallback, automatic adjudication or checkpoint write. The returned private GM handoff contains exact detached intentions, opening revision and guidance; never send this aggregate to actors or player. The operator must re-read/verify live checkpoint revision before applying any existing revision-checked AGE operation. Do not treat response text as executable or as evidence of consent, capability or outcome.

For separate external contexts, export ONE actor prompt at a time and retain actual responses and model/call provenance outside shared state:

```sh
python -m age_runtime.interfaces.crucible_local prompt CHECKPOINT.json vane
python -m age_runtime.interfaces.crucible_local prompt CHECKPOINT.json hale
python -m age_runtime.interfaces.crucible_local collect CHECKPOINT.json RESPONSES.json vane hale
```

RESPONSES.json maps each selected actor to exactly its packet_id, intent, optional basis. Null intent is explicit inaction; missing, invalid, stale or cross-actor responses fail collection. Duplicate JSON keys are rejected by existing parse_json at the transport/CLI boundary. A failed request yields no partial GM handoff; prior inference requests may have occurred but no state is advanced. Review is detached and may go stale if a checkpoint changes during inference. The operator must retain private prompt/response material securely. Manual collect does not certify inference origin.

## Evidence
On archived executable eb608a9144eb plus MC2 and the two added files, 27 focused tests passed: test_crucible_local, test_crucible, test_local_model, test_gm_facts, test_npc_agenda, test_narrative_memory. New code blob e38b08c8285a76d3eebc2b25614f1569f9d6de83 and test blob 6398d50bb8b7e93a8f7c744ebea32b83a3f5134a. Test log SHA256 8a784fa7d342c2afb59586c083a7aea4135fb86ac79690a2d717e83cf6a7fbf9. Real loopback HTTP fixture verifies two separate requests with exact actor prompts, no response carryover, explicit null, detached/nonmutating review. Mocked failures and malformed responses rejected without fallback; stale handoff rejected after a real time advance. These are transport and authority tests, not model deliberation. Full merged CI pending.

Verified MC1 seven-entry pre-sale branch at 09:30, revision b55e546efbf5bbb3a7fb2f7f6a4fedf159626508e55cdfeb8783145139aa316f. Explicitly authored fixture intentions: Vane seeks defensible expert advice before noon without losing crew income; Hale has no waterfront report and chooses inaction. Review validates both packets. Trusted GM mediates Vane's intention into existing npc_objective create goal:crucible_vane only; no travel, communication, consent, sale cancellation or resource effect assumed. Replay verifies new revision 378c49bd1ef023981bc7e2cc4377c9bbaad0886c8ffb88847a923b7416fbc288; time, inventory and flags unchanged. New Vane packet includes own objective; Hale's objectives remain empty. Old response set rejected against new revision. This is an actual state-transition diagnostic with authored responses, not an independent GM/NPC exchange or experiential qualification. Original integrated pilot unchanged.

External diagnostic artifacts (not published in repo): mc3-pre-sale.json SHA256 a7fd2566f7949d85f5a4c169ed09d3ba7dced26ff952d630d34bbc6ea044e4d2; mc3-fixture-review.json SHA256 4abc744c5df63de86b771d564e053b7ed531c1ce7f291ce7ed4873c3aa81d64e.

## Gate and next action
Both 127.0.0.1:1234 and :11434 refused connection in execution container. No genuine model call or independent adaptation observed. Do not create another orchestration subsystem to work around unavailable inference. MC3 implementation/handoff delivered; actual independent episode (including subsequent changed-evidence reassessment) remains unqualified until separate inference is available. Resume integrated literary play rather than block X1a on MC3; MC4 comparative episode requires genuine MC3 evidence. Preserve frozen A1 vanilla, native authority, player agency and separate author UAT. No Strategic changes.

## Superseding v12 experiment

The current high-drama adapter defaults to temperature 0.85 (override with `--temperature 0` for comparison), max_tokens 1536, intent up to 1200 characters and basis up to 600. Separate actor requests, packet/revision validation and no automatic execution remain. Regenerate prior exported prompts/packet IDs; retain exact prompt and temperature with each experiment. See [high-drama experiment](narrative-crucible-high-drama.md). Historical MC3 evidence above remains historical; no newly executed inference is claimed.

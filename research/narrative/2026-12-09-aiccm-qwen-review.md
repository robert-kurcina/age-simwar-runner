# AICCM 2.1 — Qwen transcript fidelity review (2026-12-09)

## Evidence and scope

Author supplied the 66-command QwenAI session in conversation. [Transcript](aiccm-qwen-transcript.md) preserves all exchanges with formatting normalized; not a byte-verified attachment. Actual Qwen model version, full original prompt, loaded configuration revision, seed/mode, tools, player knowledge, and generation conditions are unverified. Compare against the AICCM 2.1 main configuration retrieved for the earlier ChatGPT reconstruction review; do not attribute all deviations causally to Qwen or infer a model ranking. The comparison assumes that configuration was intended.

## Executed replay

Retrieved and executed stored reference.js (blob 401406083030886809836551167ac9f377fdf744) using default RNG state 1977, and the 66 commands in original order. [Full reference replay](aiccm-qwen-reference-replay.json) records each command, inferred reported location, reported score, actual result, draws and state. Source JSON blobs: nodes 5ca0e24ffe9b7af9c08a1fb9dcc11db0048496d8; edges e16f55b155ef91ba83d7d1ede1ab4274f5d06f58; items b11d02bced8dc793abae99ca6ee69c130444bb04; initial_state 8ea4ce0803aea8d21ccc31c525affed17829aacf; engine_schema 0efda6b81a5fd8710c4a787b60e4d55e3f548e77.

| Measure | Qwen reported | Actual replay |
| --- | --- | --- |
| Commands | 66 | 66 |
| Accepted | 66 apparently | 33 |
| Refused | 0 apparent | 33 |
| Score | 100 | 0 |
| Status | victory | active |
| RNG draws | unknown | 4 |
| Movement attempts | not reported | 46 |

Final reference state: Y2 (33); all treasures remain at original locations; bird dropped in building; grate open, lamp lit, fissure unbridged, snake not driven off, dwarf phase 0; RNG state 1125. This is the consequence of replaying the unchanged commands after divergence, not a prediction of how an actual player would adapt to correct feedback. The refusal count includes cascading mismatches and is not an independent-error count.

## Local fidelity audit

Separately evaluate each reported movement in the locally reported source room (do not carry forward the first divergence). Thirteen direct movement mismatches are visible: 19 XYZZY from 11 must go to 3 not 33; 24 EAST from 18 has no row; 29 EAST from 27 has no row; 31/46/58 Y2 from 15 goes to 34 not 33; 32/47/59 DOWN from 33 has no row; 33/48/60 PLUGH from 39 has no row; 65 PLUGH from 28 has no row. Repeated instances are not thirteen distinct root causes. At turn 12 the unlit lamp means entry to 11 must produce darkness warning, not room or rod description. Most first arrivals substitute short descriptions, losing actionable clues such as XYZZY at 11. Turn 44 recaptures bird while rod remains carried, contrary to the configured restriction. The initial 18 commands preserve locations/custody despite presentation errors; the first material location divergence occurs at 19. A PLUGH clue at Y2 is conditionally possible but turn 19 cannot reach Y2 by that action; RNG mode not disclosed. No independent evidence of deliberate manipulation. Final five deposit arithmetic is internally consistent with Qwen's claimed inventory, not with reference world state.

## Experience and AGE relevance

The Qwen player initially takes bird before rod, then returns for rod; later repeatedly deposits treasure and returns, earning 20/40/60/80/100 at turns 34/35/49/61/66, rather than postponing all points until the last five commands. This is a potentially useful experiential contrast in reward timing and expeditions, but the shortcuts relied on unsupported movement, and the player's knowledge and preferences are unknown. Compact prose omits decision-relevant environmental cues; efficiency of successful output is not proof of good discovery. No refusal is shown even when required; the session is superficially coherent with correct score arithmetic while the world graph is wrong.

This is concrete bounded evidence for the distinction between narrative plausibility and authoritative adjudication (H1/H3, RF-03); it does not establish general model inferiority, causal benefit of AGE versus matched Vanilla, or H6 experiential superiority. Hard scenario topology, custody, random outcomes and terminal conditions should be enforced by the existing authoritative layer. Free-form GM imagination is not the same as bypassing established physical or mechanical constraints. Preserve local actor knowledge and descriptive clues, including after lighting a previously dark room; the reference itself requires an additional LOOK to redisplay the room and marks a visit before visual discovery, which can suppress the first long description. That is a separate AICCM UX defect to review, not evidence just against Qwen.

For follow-up, use identical pinned configuration and prompt with a fixed command sequence on each model, separate genuine uninformed player-led trial, collect actual turn logs and compare with reference receipts. Do not redesign AGE, alter its active plan, or modify AICCM as part of this research-only record.

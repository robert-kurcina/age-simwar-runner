# P5.1 — Seal S12 exploratory native play

2026-12-05. Author directs no execution on personal machine, CI unavailable. Engine baseline #721 merge 614091e9b422a3cfa08f76ac0718a4502e9060c3 from workflow 47576420486 artifact 15957065054 (chat runtime). Archive integrity verified. Reconstructed executable/config/test files from exact comparison through #723 merge 1165b2458ee23fc4323a056ddf60b32049b49d73; eight changed executable/config/test files match GitHub blob hashes. Not a full Git checkout. Prior 11 focused Magick/economy passed after #723. New focused suite: 42 passed, 2.501 s (sandbox), command `python -m unittest -v tests.test_dxd_magic tests.test_native_silver tests.test_dxd_damage tests.test_native_adjudication tests.test_npc_morale tests.test_confirmed_damage tests.test_adventure_xp tests.test_ad_hoc_hooks tests.test_session_resources tests.test_seal_dxd_qualification`. Prior full suite timed out at 170 successful tests, no recorded failures; no claim of complete regression. No CI or personal machine used.

## Design and provenance

Profile seal-beneath-city-dxd-economic-qualification, seed42, fresh native initial state. Existing short bounded Seal, not extended Corom. Same assistant authored GM circumstances and simulated player choices, with actual engine execution at each exchange and native verification after each Spotlight. Not independent inference, blinded recognition, actual human consent/play, or a controlled comparison; the GM had previously worked on the rules and reviewed planned procedures. No independent dramatic-event selection or fresh model host. Do not treat manually chosen facts, TN, hooks, resource choices or XP opportunities as automatically recognized or semantically verified by runtime. The new optical relationship, hoist accident, watchman, foreman and independent appraisal are run-specific GM inventions, not additions to canon or authored scenario.

Accepted-history.json is exact committed checkpoint history (76 entries, blob 0467975f813342fddd31a3f80ffbeb1e673c373d; compared against sandbox-generated blob). For reconstruction use mythos.initial(profile,42) and replay history entries using the existing verify/replay dispatch. Original sandbox checkpoint.json SHA256 44fb5d0624bb43407533b152f4af727c0056fec715e7766dedd1591e7107f01e (formatted bytes, not engine revision digest). Raw operations log: 100 records (76 accepted, 12 exchange setups and simulated intents, 12 closing reviews); zero rejected. Replay verified at every completed Spotlight and terminal checkpoint. Engine history is the durable executable record; private simulated narrative summaries are not an independent transcript or a player evaluation.

## Actual Spotlight outcomes

| S | Purpose and experience | XP delta | Turn after | Time after |
|---:|---|---:|---:|---|
| 1 | Accept 10sp commission; Taren promised 2sp contingent share, not paid yet. | 0 | 2 | 09:04:00 |
| 2 | Compare repair alignment with Ilar, preserve uncertainty about seal origin. | 0 | 7 | 09:15:00 |
| 3 | Inspect crossing, Float safely, locate worker; new visible optical alignment with marker. | 10 | 9 | 09:20:52 |
| 4 | Runaway hoist endangers worker; react and catch brake, worker clears rope. | 10 | 10 | 09:21:02 |
| 5 | Report accident to Sherash; obtain non-removal examination permission. | 0 | 13 | 09:29:02 |
| 6 | Borrow Radiance lamp, Identify, return with charge intact and no title change. | 10 | 14 | 09:31:14 |
| 7 | Insist on witnessed competing claim, no unauthorized title/access; party stands down. | 5 | 17 | 09:35:34 |
| 8 | Independent watchman attempts to confiscate notebook; Graen clears obstruction without striking. | 10 | 18 | 09:35:54 |
| 9 | Foreman disputes accident account; persuade Mera to accept truthful report. | 0 | 20 | 09:39:54 |
| 10 | Daren's independent owned-fitting appraisal; honest qualified result, actually receive 3sp. | 0 | 22 | 09:44:54 |
| 11 | Pay Taren promised 2sp in advance from independent earnings, acknowledged settlement. | 0 | 22 | 09:44:54 |
| 12 | Deliver survey; actual terminal commission reward 10sp; preserve unresolved historical questions. | 0 | 23 | 09:49:54 |

12 completed Spotlight records, 23 game turns, 49m54s fictional time, no abandonment. S11 is a meaningful settled interpersonal commitment with no elapsed time in existing settlement authority; its classification is GM judgment, not a clock-based proof. Complete_survey terminal, worker located, compensation earned, evidence_count10. Not artificially continued past closure.

## Native Test receipts

| Turn / S | Action | Raw active dice | DM | TN | Score | Margin / DoS |
|---|---|---|---:|---:|---:|---|
| 7 / 2 | INT Investigate repair alignment | 6,3 | 8 | 13 | 17 | +4 / 0 |
| 10 / 4 | REF brake | 4,2,3,4 | 2 | 11 | 15 | +4 / 0 |
| 13 / 5 | PRE Persuade access | 6,3 | 4 | 7 | 13 | +6 / 1 |
| 17 / 7 | PRE Persuade salvage | 2,3 | 4 | 8 | 9 | +1 / 0 |
| 18 / 8 | REF Narrative defense | 6,2,4 | 2 | 10 | 14 | +4 / 0 |
| 20 / 9 | PRE Persuade hearing | 4,6,3,2 | 4 | 13 | 19 | +6 / 1 |
| 22 / 10 | KNO Lore Crafting appraisal | 6,4 | 7 | 12 | 17 | +5 / 1 |

All seven passed; no DoF, no Challenge XP. No rerolls or rejected requests. No meaningful evidence of failure handling from this playthrough. S8 is a player-facing objective Test with provisional GM-assessed opposition +3; no native NPC profile or independent NPC test, no Hit, no Damage, no forced combat after S7 agreement. No exact Hybrid, Injury, Morale, significant NPC physiology, or technical Initiative tested in actual play.

XP pool 45: Phenomenon Discovery10, distinct Heroism10, Invention Discovery10, voluntary professional Emphasis5 (adjTN+1), distinct Goal10. No automatic XP for payment or ordinary permission, no duplicate Goal/Duty for rescue, no Challenge on pass, no terminal Participation or session boundary. 3.75 XP per completed Spotlight as descriptive observation, not target or estimate of long-run rates. Drama gained1 at S7 (test:3), spent1 at S9 (test:5). Favor4 ->2 S4 ->1 S8 ->0 S9; Emicted DM+2 S10. No resource restoration or fake session rollover. Ad hoc favorable Cue not exercised. Scope and actual award eligibility remain GM-reviewed; the Heroism risk and distinct discovery significance require semantic review.

Mana14 initial, two actual ordinary invocations (Float and Identify), each cost living1, fatigue1 and Rad1; recovery returned living to14 by S10; final Rads2 Fatigue2. Identify revealed actual reviewed item properties; native loan return preserved ownership custodian, charges1. No Flow/external store, Cellburn, offensive spell, sustained effect or specialization execution. HP30/30, Injury0/11, Stress0, Weariness0. Absence of Injury not a success criterion. Actual two receipts 0 ->3 (Daren) ->1 (Taren); authored reward +10 =>11. Gross13 paid out2. Contingent share fulfilled before terminal; no automatic XP, no new legal title to ancient seal or lamp. Mundane purchase not exercised in play (focused regression passed).

## Material findings and next decision

1. Positive evidence of ordinary procedural integration, replay and resource accounting across a short causal sequence. Improvised accident, independent threat, hearing and economic work persisted without modifying canonical authored event schedule or forcing extra combats. Resource/XP amounts are materially greater than narrow DoF-only reward behavior in historical Corom, but vastly different run lengths, scenarios and guidance; not a comparable improvement estimate or proof of autonomous recognition.
2. Remaining creative conservation: initial survey and final report dominate; new conflicts plausible but local/low escalation, no long-horizon reversal, calamity, faction transformation or extraordinary magical stakes. All seven successes and no Stress/Injury leave most negative procedural paths unexercised; do not manufacture failures or recalibrate TN after dice. A future fresh more fertile scenario or genuinely different seed/choices is more useful than forcing this successful adventure to 100.
3. Actual reporting defect: native_adjudication with narrative=true resolved S8 but pacing.narrative_beats remains 0. S04 and S08 have zero pacing activities despite accepted native Tests and turn advancement; S02, S09, S10 similarly omit their ad hoc Test activity. Native Float and Identify advanced time without a turn or activity entry (intentional scope or reporting gap, review before changes). Identify returned stale last_result=examine_recess; the actual magic.uses and identifications receipts correctly recorded completed invocation. Do not use pacing activity counts or generic last_result as sole adherence/Spotlight evidence. Review source/replay compatibility for a small reporting fix before longitudinal comparisons; do not retrospectively modify the run.
4. One same-frame Scene throughout; only one Drama award eligible and no artificial scene transitions. This run's 12 explicit close records reflect facilitator classification, not independent certification of meaningful spotlight density. S11's zero fictional seconds under settlement is particularly relevant; actual conversation duration not modeled. Profile has no significant NPC Morale policy; do not infer coverage from focused unit tests.
5. Proceed to small targeted receipt/pacing repair and a fresh short run with higher dramatic fertility before 36/100. P2/P3 independent manual recognition diagnostics still blocked; no causal claims, no actual user machine use, CI unavailable. Preserve prior P4 limits and archived historical trajectories.

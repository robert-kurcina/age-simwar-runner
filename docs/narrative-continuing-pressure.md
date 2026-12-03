# Continuing psychological pressure — close the prior ratcheting gap

2026-12-03. #644 merged at 1198b74bcb6493de3a7e406c6fb387f88417cfd5. Fictional tabletop RPG and abstract DXD mechanics; provider safety requirements remain in force. Author requests checking provenance rather than rediscovering an established principle.

## Provenance and diagnosis

- [#444](https://github.com/robert-kurcina/age-simwar-runner/pull/444) established Fear! Progressive Adversity and Protagonist Mortality, compounding independent pressures and persistent effects.
- [#569](https://github.com/robert-kurcina/age-simwar-runner/pull/569) strengthened dramatic ambition, creative GM Fiat and causal convergence.
- [#577](https://github.com/robert-kurcina/age-simwar-runner/pull/577) integrated causal succession into Dramatic Obligations.
- [#613](https://github.com/robert-kurcina/age-simwar-runner/pull/613) implemented actual elapsed exertion and environmental Stress in native adjudication, including interrupted and successful work. #642 added discrete Rushing/Hasty Fatigue.
- [#644](https://github.com/robert-kurcina/age-simwar-runner/pull/644) introduced shared consequential adjudication and earned XP. Subsequent manually mediated #645 trial: seven Spotlights, 152 accepted operations, 64 PC–NPC utterances, eight emotional episodes, 40 PC and 10 Vane XP, Injury 7, peak Stress 11 points (one Degree). No independent inference.

These earlier increments already express the intended deterioration and ratcheting. The demonstrated integration gap: #613's `Strain` object lives within one native adjudication. When the body-recovery Event interrupts that Action, elapsed environmental Stress ceases even while the established circumstance continues. Further prompt modifications alone cannot ensure accounting. Prior trials did not test pressure continuity as an explicit stateful acceptance criterion.

Core Book VII Stress Basic Sources verified at meta-dxd main 4456fa3d71325d8d084ba79a8c999415ee16dd20: +1 per minute, ten minutes, hour or other appropriate interval of hostile/extremely disruptive exposure. Distinguish longer-lived Stress, immediate Fear, Fatigue and Weariness. Relationships and applicable Morale/Commitment effects are separate native mechanisms. No new trauma resource, fixed scene award, target Stress, additional arbitrary modifier or predetermined outcome.

## Executable slice

On existing cumulative_v1 narrative_establishment profiles, trusted GM may establish:

`{"continuing_pressure":{"kind":"set","fact":"fact:recovery_exposure","scope":"local","interval_seconds":60,"basis":"Reviewed continuous distress at actual fatal recovery."}}`

Or use kind=set with a new current PC-known fact and personal scope (e.g. unresolved personal predicament). Rate 60/600/3600 seconds. Explicit `{"continuing_pressure":{"kind":"end","basis":"Established relief."}}` ends ongoing exposure, not accumulated Stress. Lazy record; no changes to sources or prior checkpoint shapes. Full/compact referee projections expose record and authority, not extra private evidence in player view. Actual elapsed activity segment boundaries call native Concern add and sleep-limit refresh before subsequent Tests. Same-rate source transfer preserves fractional remainder; rate change restarts fractional interval. One dominant exposure, local pressure ends on departure; personal pressure applies through awake travel. Known supersession stops charging until reviewed, sleep/incapacity breaks awake continuity. Actual safe Stress recovery is withheld during established continuing awake distress, physical Safety and other native recovery remain distinct; explicit relief restores ordinary safe recovery. Review changed conditions and intensity before long elapsed intervals. Rest is not automatically relief from an active predicament. Reject simultaneous action-local timed Stress when the continuing rate is active. GM reviews semantic distinctness of one-off emotional or Morale effects. No automatic inference of pressure from prose, no new source-defined clock or NPC pressure executor. Existing Major NPC emotion/Concern and reassessment authority is still available and should be exercised.

## Executed matched diagnosis (not a new seven-Spotlight run)

Original #645 final checkpoint verifies unchanged. Reconstruct exact first 78 history entries through 10:05:50 at the docks, seed42, Stress1, revision fff4e59d1962adaead48d4be3f0e278a144c954597239e5c6bbc825719c9593d. Control replays original next 16 entries; experimental branch establishes reviewed local pressure and replaces only original Action-local timed strain with continuing exposure. All other Actions and dialogue follow the original sequence. The GM explicitly judges that the fatal recovery and immediate aftermath remain intensely distressing through the interactions with Vane. That judgment is a counterfactual design choice, not proof that the original trial had exactly those additional points. Actual time, body-recovery interruption and the subsequent casualty Morale Test pass are the same in both branches; no reroll or retroactive edit.

| Time | Control Stress | Continuing Stress |
|---|---:|---:|
| 10:05:50 | 1 | 1 |
| 10:10:00 | 5 | 5 |
| 10:15:00 | 5 | 10 |
| 10:20:00 | 5 | 15 |
| 10:25:00 | 8 | 23 |

Both branches complete the same 1150 seconds; control timed exposure 4 points, continuing exposure 19, discrete relational episode +3 in each. At 10:25 Stress 23 (2 Degrees at Resilience11), Weariness3 versus control Stress8 (0 Degrees), Weariness1. Experimental branch separately transfers to the established tragedy and household obligation at 600-second rate, completes Spotlight5 and opens a follow-on Spotlight. Accepted ten-minute conversation credits one further native point, Stress24 at 10:35; no new Test or literary transcript claimed. Earlier #645 full continuation is not overwritten; subsequent outcomes could differ due to real Concern Hindrances.

Private checkpoints outside repository: control revision bb73b2604b54c021ba9c527e370eb86621f175b2f973a8bb781c3e47551c43d5 (94 history entries, age646-control.json SHA256 aac6c61b10972d7e19ac9a1cc1e405998265fb56752d426c91782d08067eba89); experimental bfeae0cbfe529d576867daeb9c93a9ad5af2f754873ed23757691e245f31cbc1 (95, age646-pressure.json SHA256 2a29c4e98483c73b70fb34d82134609f3d3612ed48afb5177dfc599fc482379a); transfer 385f57b5f61e679050bb76dd3bbe90348301980a58bbd8683a1203da3a333795 (99, age646-transfer.json SHA256 d38f9f77a11ca44b5ff3d9343db04ddb573e5c355716c0ba19aea71b48963190). Probe log SHA256 ef8633f06bce4ae3fe2d50aec6675c9975e1bca189df75f93e0f75cca80341ad. Previous #639/#640/#642/#644/#645 checkpoint replay verified unchanged; #645 revision 5439d587b8b47a61be04293639a4a111e54c6750d5a5ade023496235a264114c.

## Qualification and next acceptance evidence

261 focused offline tests passed in 18.606s, log SHA256 0021cfe717281e9bcf4e05b68110e0091b96e8cadaf75a1bd146bd05720b3224. Five new tests: cross-action fractional transfer/replay, interrupted actual exposure, local/personal scope and duplicate timed-strain rejection, supersession and native Weariness threshold, genuine relief and sleeping pause. Actual matched recovery replay separately demonstrates existing-source continuity. Exact four tested file blobs verified against commit before PR. CI unavailable.

Retain explicit pressure continuity, source transition, actual relief and no duplicate exposure as regression criteria rather than relying on guidance assertions. Next play successive developments from one established predicament across at least several meaningful Scenes, with full delivered literary transcript; exercise real psychological aftermath, separate eligible Morale triggers, actual relationships/Commitment and Major NPC native Concerns/actor-local reassessment. Review actual exposure rates and duration rather than trying to reach a numerical target. Existing Core Grit/Stress trigger ambiguities and lasting Disability qualification remain open. No claim of independent inference, improved entertainment, complete horror experience or broad NPC pressure simulation. No additional prompt-rewrite project.

## Executed literary qualification

**Continuing predicament — executed literary continuation:** [four-Scene qualification](narrative-continuing-predicament-trial.md). #645 merged. Exact retained seven-Spotlight #645 gameplay checkpoint continued through four new Scene occurrences, Spotlights 8–11, 12:00:20–13:55:40. Native Stress 11→19→32→36→40 (three Degrees), Weariness 2→5, Injury7 unchanged. 25 elapsed Stress +3 Shock +1 voluntary Emotional Commitment. Acute personal symptoms transfer to slower uncertainty, family secrecy and actual job-offer withdrawal; two genuine NPC–NPC utterances, 29 additional PC–NPC utterances, five new emotional episodes, two commitments, Eleanor/Ruth each Stress9, private actor-local Concern feedback/reassessment verified. PC XP40/Vane XP10 unchanged; PC Lure resolution remains unsupported. 80 new accepted operations, two rejected attempts corrected without modifying earlier state; 232-operation final replay verified. Manual role-play, not independent inference. Next qualify remaining Core XP/Commitment authority and native NPC sustained psychological consequences; exercise the unresolved predicament with genuinely independent actor decisions. Do not reopen a broad guidance-rewrite project.

# P4 — native procedural reconciliation, first increment

After merged #715 (1cb2c13ae22ecad13670fc0d21c602e554bc1394). Source inspection and a prospective native operation, not a PR-N inference trial. Compare against the frozen D01–D13 fixture and evaluator key; never claim exact case parity from a related unit test. PR-Q/S/P independent inference remains blocked in this environment. The #715 main push Tests workflow 47567665222 succeeded; bundle 47567665138 was still running at review.

## Capability inventory and priority

| Case | Existing native authority | Gap or qualification action |
|---|---|---|
| D01 | GM Fiat, certain local facts; native_adjudication certain exposure when warranted | Recognize no-Test ordinary action; do not use a mechanical exposure operation merely to represent a shelf placement. |
| D02–03 | core/dxd.py test, _roll, _pool; mythos/resolution.py; native_adjudication test with owned Skill | Core arithmetic reusable. Exact fixture actor/DM/pool and result comparison remains; ad hoc fixed DM/bonus is not unrestricted input. |
| D04 | core/dxd.py narrative_npc_dm; authored danger Beats, native_adjudication narrative flag | Generic objective resolution with both actor-scoped opposing DMs, opposition reach/ally position and variable duration not fully qualified. Do not invent arbitrary crowd modifiers. |
| D05 | Native Hitpoints/Injury, bounded fall and authored combat/magic paths | Generic current Amount of Damage Test and full exact Hybrid combat consequence path not established by this audit. Resolved Injury input is not Damage authority. |
| D06 | core/dxd_morale.py specification/apply, actor-native condition paths, PC ad hoc Morale | Significant NPC applicability and exact compulsory lost Action, initiative handoff and timing remain unqualified in generic ad hoc combat. |
| D07 | Native chronological activity, dxd_conditions, actual recovery paths | Match safe nonstrenuous interval and capacity. Do not assume narrative-only rest advances native state. |
| D08 | hooks.py, scoped player choice, drama_awards.py; #712 representative professional Hook | Current authored actions only; ordinary free-form Bond recognition and arbitrary adjTN+2 unqualified. The same-scene exclusion in hooks.scene_key uses reusable frame label; a genuine later occurrence may be incorrectly blocked. Correct prospectively, retaining legacy replay. |
| D09 | adventure_xp.py fact-linked Discovery/Goal/Heroism/Duty/Leadership/Insight/Challenge | Exact distinct-contribution fixture and anti-duplicate review next; GM verifies accomplishment semantically. Not a full Participation, Secrets/Lures, Showing Off or Milestone system. |
| D10 | #712 verified Favor spend, exhaustion, Emiction; Drama already expires at closure | This increment adds explicit next-session PC resource transition for an ordinary reviewed Sarna Len profile. Real downtime, Major NPC Favor, Deity and PML-changing advancement remain unqualified. |
| D11 | core/dxd_magic.py quote_use/invoke_ordinary; scoped native spell operations | Ordinary resource arithmetic separate from casting/effect authority. Recheck against current Book VI pin; nitcache/Cellburn/exceptional effects not certified. |
| D12 | Authored action rewards/costs, equipment and agreement facts | Arbitrary currency transfers, inventory/ownership and economic consequences not fully supported; do not duplicate payment on recap or assert general economy from authored routes. |
| D13 | dxd_drama validates Psychology primary Attribute; actual profile defines Favor | Do not grant Sarna Len resources to Fear!; preserve setting-specific activation and exact available pool. |

Inspected source blobs: dxd.py d5a33f81d4f79c90666bd09dced22c8673d72e95, dxd_morale.py 39313bca1bab6ee0764a55edf6dea1b29e93a393, native_adjudication.py d5b51aafa78c2228a601a126b45abd852565582d, hooks.py a6943f051f4a597df12dc7650d7103f1edfe4438, adventure_xp.py a4c55a96b01e160163bf4b17d8ca27a487214c33, dxd_magic.py f2509a5303a1f8a5999fcd42019e91eead1fa5c1. Source inspection is not executed qualification.

## D10 — ordinary PC game-session resource boundary

Authority: vault-sarnalen d749169cde243a63f6a6429d3a40e8fa8bd968e7 Book II blob 2248a345f139c1e356357779cb9df6ed5234b09d, SL_618_favor_dice, SL_DRAMA_DICE, SL_629_advantage_dice. PML4 begins each game session with 4 ordinary Favor; ordinary Maximum Advantage2. Favor does not accumulate; with exhausted pool Emiction is flat +2, not +2D. Unspent Drama lost on session closure. Drama is not constrained by Maximum Advantage. No inferred refill at fictional sleep, time passage, Spotlight closure, save/restore or Scene change.

Add new catalog ID seal-beneath-city-dxd-session-qualification reusing exact #712 story/rules and resolved pacing/cumulative injury. Only reviewed additional session_resource_policy ordinary_sarna_len_pc_v1 participates in source digest. The four earlier IDs are unchanged. No extended city campaign, migration, setting-wide default or automatic activation. Validate ordinary fixed PML starting pool/maximum, enabled Emiction, explicit player allocation and Drama, and exclude Deity trait. No PML advancement in this profile.

For the new profile the trusted host uses the existing revision-bound narrative-request:

```json
{"kind":"next_session","confirmation":"begin next game session"}
```

Use only on actual confirmed resumption at a new game session, after completed play and closed Spotlight; not at every fictional rest or before/after each Test. The boundary atomically closes prior resource pools and opens the new ones (no simulated downtime). Do not play during the real-world break; preserve the prior checkpoint and execute the transition before resumed play. This is an explicit bounded design choice, not support for separately playable downtime. The existing close_session remains available on terminal closure; on nonterminal new-policy play it rejects with direction to next_session on resumption, avoiding double session increments. Old profiles retain their original close behavior. Current game-session index advances through dxd_drama.close_session, clearing Drama, and ordinary Favor is replaced, not incremented. Record previous Favor, lost Drama, time/turn and session in existing pacing state; no extra state store. No other time, rolls, Concern recovery, XP or facts change. Existing pending-Morale guard and terminal/active Spotlight rejection apply. Intervening time-bearing play or a completed Spotlight is required as a bounded replay/duplicate guard; the host must establish a genuine session boundary. A model can falsely assert consent, so this is not authentication. No authority to fabricate sessions to refill resources. The guard cannot prove meaningful roleplay from a completed Spotlight alone. Do not claim support for downtime Emiction, session-end participation, Major NPC pools, Deity exceptions, PML advancement or actual real-world pauses; these require separate qualification.

Three native regression methods exercise source/legacy isolation, 2+2 Favor spend, third Test Emiction, explicit refill with no time/other resource changes, rejected duplicate/early/legacy/incorrect confirmation, earned Drama loss and no Favor accumulation, replay, wrong policy/source validation. Tests use actual engine seed and reviewed local survey/claim operations, not exact D10 dice or independent GM responses. CI pending, no local checkout execution. The private GM packet advertises the new authority only for enabled profile.

## Next

P4 WIP: confirm CI and actual native test results, then prioritize Hook/Cue occurrence identity and scoped generic voluntary Emphasis, Adventure XP recognition/evidence, Narrative/Hybrid and significant-NPC Morale gaps. Use the existing current-source rule procedures and validated operations rather than generalized arbitrary state patches. Keep P2/P3 independent trial blocker explicit; P4 cannot establish whether procedural guidance helps spontaneous recognition. Do not expand unqualified architecture simply to create feature parity with every probe. Retain R1–R7 and SL.1–4.

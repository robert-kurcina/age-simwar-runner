# Earned relationships — ordinary Demeanor lifecycle qualification

2026-12-03. #649 merged at ce4c39866a2f3314cb553a04b73985c0d8eceaa6. Source review: meta-dxd main cee1b1be6ce86ee1eb9a00989ae2e35bff754c36 Book IV Demeanors, Changing Relations, Interaction Tests; Book II Fate Checks verified at 64ae173a4a8382528eb68cdad432bf587334466e. Fictional tabletop RPG scope remains in force.

## Audit and implementation

The previous runtime copied configured relationships at initialization, counted authored contacts, and applied signed native Interaction Test margin to ordinary Demeanor. No first-impression Fate path was present. Generic consequential conduct supported only negative adjustments, and social reparation required prior relationship harm. Crucible's relationship projection included qualitative trust/loyalty and reactions but omitted the actual native numeric Demeanor. Ordinary rolling limits remain unchanged.

New GM-reviewed establish operation for an actual, current local mutual contact:

`{"demeanor_review":{"kind":"first_impression","npc":"eleanor","fact":"fact:contact","basis":"Genuinely new unestablished relationship."}}`

Only a configured Neutral and still-Neutral relationship with no prior encounter, PC–NPC dialogue, relationship history or first-impression receipt qualifies. GM reviews whether an authored Neutral represents an already established relationship; if established, preserve it instead of rolling. Non-Neutral configured dispositions remain untouched. Native 4D Fate, sixes minus ones, plus existing PC PRE attribute DM (interpret PRE of the person whose impression is being formed, here the Pivoton); clamp -6..6. One deterministic independent seed domain per NPC, never reroll. Separate initial receipt records dice, effect, PRE, index, evidence and basis without consuming monthly gain/loss allowance. Explicit GM operation, not automatic contact initialization; existing counted authored encounter semantics unchanged. Prior checkpoints do not acquire retroactive impressions.

General beneficial conduct:

`{"demeanor_review":{"kind":"benefit","npc":"eleanor","fact":"fact:assistance","increase":2,"basis":"She witnessed the completed assistance and judges it meaningful."}}`

Existing Demeanor and narrative-establishment authority; local available NPC and awake PC. A mutually known fact of current local conduct, or previously established fact disclosed to NPC locally now. GM reviews actual attributable completed contribution, not intention or offer, including honoring an obligation. Requested +0..3, existing rate limits and change_demeanor; record requested/applied change including zero. Duplicate fact and fact supersession lineage, first-contact fact and previously credited same-time relationship change rejected. Same-time guard intentionally conservatively treats existing relationship changes as potentially the same incident; separate legitimate deeds at identical timestamps can require separate later review. Text is trusted reviewed evidence, not automatic proof of semantic eligibility. GM must not double credit distinct IDs for the same incident, or use later native operations to claim the same event again; old authored/Test paths do not universally carry an incident ID and cross-path deduplication is not complete. Existing harmful conduct and reparation paths unchanged.

Full/compact GM context supplies reviewed authority and private receipts. Crucible private relationship packet now includes effective numeric Demeanor and label toward the Pivoton; existing reassessment compares relationship so a change triggers affected actor, not unrelated actors. No new trust score, automatic consent, knowledge grant or autonomous inference. Actual existing PRE Test uses effective Demeanor; do not claim universal Morale/Loyalty modifier coverage. Demeanor is not forced behavioral compliance.

## Controlled evidence

Seed55, original Boothbay integrated Unrestrained source. Move to diner, establish first-contact fact with Eleanor, roll [1,1,5,1], net -3 plus PRE DM +1, index -2 Dislike. Review a controlled GM-established completed-assistance fact for +2; no new actual literary Adventure or independently chosen deed is claimed. Two branches from same fact, with/without reviewed benefit, then same authored talk_eleanor Test:

| Item | No reviewed benefit | Reviewed benefit |
|---|---:|---:|
| Demeanor before Test | -2 | 0 |
| Relationship DM | -2 | 0 |
| Dice | 4,5 | 4,5 |
| TN | 7 | 7 |
| Margin | +3 | +5 |
| DoS | 0 | 1 |
| Final Demeanor | +1 | +1 |
| Final time | 08:50 | 08:50 |

Both pass. Monthly positive limit +3 includes the deed, leaving only +1 additional improvement in benefit branch. First impression is not an earned change. Private packet Neutral and relationship reassessment verified before the next Test. Guard tests cover repeated/late impression, mutually known evidence, out-of-range benefit, duplicate/superseded evidence, zero application at monthly limit, disclosure and review after existing same-time relationship adjustment. Existing ordinary weekly/monthly regression cases retained. Five focused new tests; broader 243 focused tests in 16.399s, log SHA256 41ee036c464cd45fcf6a9324f3777c8462f50299f72632e88159b220d182d067. Nine retained checkpoints (#639/#640/#642/#644/#645, three #646 diagnostics, #647 continuation) replay with unchanged digests. CI unavailable. Exact four tested code/test blobs verified before PR.

## Limits and next

The ordinary earned-Demeanor gate is qualified mechanically. Temporary next-Day shifts and campaign-defining sacrifice/betrayal remain unimplemented; source permits both, but expiry/restoration, effect on ordinary limit histories and reversal extra -1 edge cases warrant bounded clarification. Retain ordinary existing rate semantics rather than silently changing replay. Explicit first-impression operation requires GM invocation; no blanket automatic reroll or enforcement on all legacy contacts. Existing configured Demeanor is not itself evidence of a rolled first impression. Actual player-visible changed NPC behavior and independent role-player response are not established by the fixture. No new Adventure, no independent inference, no new playthrough. NEXT P1b admit contrasting personally implicated outsider premise, with meaningful earned rapport, grounded differing starting relationships, audible NPC interactions, continuing predicament and actual player-facing choices. P4 native lifecycle gaps parallel/evidence-led. No general NPC simulation expansion.

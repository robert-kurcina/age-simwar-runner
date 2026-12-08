# HGM — Boothbay Expanded Adventure-significance probe

## Selection and provenance

Author correction in #804: routine surveying, permissions, property protection and family assistance are diversions occupying at most a single Spotlight or Scene, not a sufficient Adventure. Select for Adventure significance before convenient access to mechanics. Reviewed executable scenario catalog: Castine Revised is principally record/consent/relief mediation; Ram Island revised/fertile has extraordinary displacement but many institutional procedures and no structured roster for generic composed delivery; Last Dry Road and Water at Edith's Door emphasize local work and household assistance. Seal and Ruth are terminal and preserved. Second Whistle is the root trajectory, not this research continuation. Boothbay Expanded is the best existing candidate because it offers an actual missing-person mystery, xenobiological coastal change, extraordinary communication, independent ecological/social clocks, rescue opportunities, Character-specific psychological Properties, native Injury and recovery. This is candidate selection, not proof of Adventure-scale adequacy. No new Adventure or rule architecture.

Fresh `boothbay-expanded`, seed 43, declared before admission, at 08:00 1927-10-13. Used exact previously successful #802 merged runtime dcfbcca0dc1d961bc210af017403a525c24f449b, artifact 16136332808, inner SHA256 eb7b3356d8c99045327410ae3e93d29babd3f4cd86456fef2e6a6764fa11c990. Main at selection 9b15afcc43363974a93275ac1e1d6048033b9e49 differs only by the three documentation files reported in comparison (scoped protocol, Ruth report, and associated documentation). No source modification to engine or actual scenario. Ordinary existing NARRATIVE_GM guidance, combined selected-only composed exchanges, periodic trigger, ordinary policy. No extra treatment or role reminder. Same assistant authors both roles: actor-visible intent captured before private packet, proposal saved before native operations, delivered prose reconciled to receipts. Not independent inference or causal comparison. No caption acquisition.

## Actual library coverage and reproducibility

Generic admission works; actual default Fear expression library lacked exact coverage across nine Character rosters, including Investigate, Grit, specialized Fishing/Seafaring/Lodging/Telephone work, actual Veteran Traits, private tragedy/hook, professions, demographic/settlement and relationship-related sources. Default compatible distinct counts ranged 46–82; every owner had missing sources. Add 327 authored literal expressions in 48 exact-selector groups using actual source values only; no invented Properties, no automatic cross-setting aliases, no scenario-specific host code. Preserve the default 1,000-record library and previous pins unchanged. Explicit supplement: [semantic-supplement.json](narrative-experiments/boothbay-hgm/semantic-supplement.json), Git blob 2b7c76445d2ee35c70cefee4254bf5e9960496a9. With the default records, 1,327 total records; exact library pin b019f84262e084a63d565af912b56d4d2051fb56b8a8d481153839c9e2b0fb47, rebuilt and checked. These are optional associations, not Character utterances or past facts. Private assignment selectors bind only the exact actual source, not unrelated profiles. Retain the conservative generic Dramatic setting scope; no new local powers asserted.

| Owner | Initial composed cards |
| --- | ---: |
| Journalist (pc) | 120 |
| Burroughs | 111 |
| Croft | 106 |
| Eleanor | 108 |
| Elias | 120 |
| Gilman | 110 |
| Hale | 114 |
| Ruth Bell | 120 |
| Vane | 116 |
| Scenario | 120 |

All 10 decks meet existing 100 minimum (1,145 cards across decks). Actual source coverage verified; every new selector exists in native roster. Reusable data is a reviewable explicit supplement, not a default-library migration; future use can load it with the current host's explicit-library path. Same data and record construction reproduce exact library pin:

```python
import json
from pathlib import Path
from age_runtime.mythos import prime_profiles, prime_library
data = json.loads(Path("docs/narrative-experiments/boothbay-hgm/semantic-supplement.json").read_text())
records = prime_profiles.records("Fear!")
for family, value, expressions in data["semantic"]:
    selector = {"family": family, "value": value}
    for i, text in enumerate(expressions, 1):
        records.append({
            "id": data["id_namespace"] + ":" + prime_library.digest(selector) + ":" + str(i),
            "kind": "semantic", "text": text,
            "metadata": {"sources": [selector], "role": "owner",
                         "provenance": data["provenance"]}})
# Build at a new host-private path; restore existing sessions with their original library.
pin = prime_library.build(Path("boothbay-library.sqlite"), records)
```

The supplement has genuinely useful occupation/skill/psychological expressions but also broad demographic cards that may dilute selection. Do not count deck size as experiential success. Review expression quality before promoting to the shared default; no blanket content qualification for other profiles.

## Actual experiences

| Boundary | Native and creative outcome |
| --- | --- |
| S1, 08:00–08:40 | Reporter requests to see the covered catch as a subsidiary part of an extraordinary encounter. Vane grants access. Native documented synchronized specimen contraction with violet filaments attached, INT/Investigate DoS1. Native Shock (horrifying) passes at threshold, no hesitation or new condition. DoS realized in comparative sketch and ordinary Vane lead toward Elias; scoped GM facts distinguish observation and unsupported cause. Awarded 10 XP Discovery Phenomenon on committed actor-known evidence. No XP for ordinary permission. |
| S2, 09:00–12:20 | Ordinary 20-minute travel compressed. Elias grants journal access, then actual successful reading imposes 3 Stress; reporter elects to continue examining the coast from dry ground, does not have a psychological reaction imposed by GM. Actual violet kelp, landward crab movement and connected-branch contraction documented; separated strands do not visibly respond. Journal and conversation remain within same extraordinary shore Spotlight. No second Phenomenon award or verified link to missing person. |
| Recovery interlude, 12:20–15:50 | Player accepts actual boarding house cost $1.50 and three hours of rest, with 30-minute travel. Native Stress 3 to 0; flask untouched, no new Spotlight. All resulting events and state retained. No assertion that remote events were perceived or preventable. |
| S3, 16:00–16:25:30 | Reporter seeks missing-person contact. Ruth Bell recounts actual disconnected-circuit call (claim of missing man, not identity). Successful cooperation DoS1 prompts an independent offer to listen when an indicator moves again; this new local recurrence is explicitly GM Fiat consistent with established scenario phenomenon, not a second simulated event-clock occurrence or a new causal mechanism. Player elects to hear a usable request/location. Native contextual INT/Investigate TN13: score 9, failed by 4, DoF0. Signal ends and no actionable location or identity obtained. Actual failure honored; no compensatory clue, no unearned Challenge XP, no forced condition. |

Three completed Spotlights, 11 native turns, 23 history operations, 7 delivered creative exchanges. At close3: Telephone Exchange, 16:25:30, nonterminal. From opening XP 0 to 10; Stress 0 to 3 to 0, HP 14 and BP 12 unchanged, no native Injury or Fear. Cash $22.00 to $20.50, 2 flask servings unchanged. Favor 3 to 0.

| Actual Test | Score | TN | DoS | DoF | Favor |
| --- | ---: | ---: | ---: | ---: | ---: |
| inspect_returning_catch | 8 | 7 | 0 | 0 | 0 |
| document_returning_catch | 13 | 7 | 1 | 0 | 1 |
| document_returning_catch:morale | 7 | 7 | 0 | 0 | 1 |
| visit_elias | 11 | 7 | 0 | 0 | 1 |
| read_journal | 11 | 7 | 0 | 0 | 0 |
| inspect_glass_kelp | 9 | 7 | 0 | 0 | 0 |
| ask_ruth_call | 13 | 7 | 1 | 0 | 0 |
| native:fact:bay-live-circuit | 9 | 13 | 0 | 0 | 0 |

Legacy profile does not enable explicit player dice allocation. The opening explicit zero request was rejected atomically before state write; retried same authored access action without unsupported dice field. Native legacy policy subsequently consumed three Favor automatically, including two on catch observation and Shock. This is not the player's informed voluntary allocation and is a concrete agency limitation. Do not treat full expenditure as success. Review enabling the already-existing explicit choice policy in a compatible prospective profile; do not rewrite historical receipts, refund Favor or modify this live scenario definition in place. No deliberately engineered failure or difficulty target: the short, broken, unfamiliar signal with no reliable repetition justified TN13; actual DM+4, probability 5/18, no Favor left.

## Experiential diagnosis

- **H0 partially supported, not passed as full Adventure qualification.** This is actual extraordinary experience and meaningful risk, not the ordinary survey/household premise. Nonetheless the trajectory has so far been dominated by investigation, observation and talking. Access and recovery were subordinate; there is no actual rescue, decisive confrontation, extraordinary accomplishment beyond Discovery, or sustained transformed predicament yet. The missing person's fate and actual regional events remain unresolved. Do not label this a compelling Adventure solely because it has more unusual subject matter, Stress and XP. Next advance a genuine consequential choice arising from actual circumstances, not more interviews or cataloging. Do not pretend failure yielded a lead, force a catastrophe, or mandate Combat.
- **HGM.4b acute consequence:** actual Stress3 from successful reading, player chooses to continue and then rest. Native consequence influenced pacing; no demonstrated unique mechanical activation of Veteran Traits or independent personally resonant response. Veteran tragedy card selected only after recovery and not used. Retain remaining individualized-consequence question.
- **HGM.4c mechanical recovery:** native actual Stress reduction in a compressed three-hour interval without spending a Spotlight. Supported bounded recovery (not Injury recovery, days/weeks, or proof of sophisticated thematic expression). Ruth's earlier interruptions and Boothbay's completed recovery are distinct evidence.
- **HGM.4d graded realization, preliminary:** two DoS1 passes, including meaningful opportunity to hear the live signal that genuinely failed. Creative realization not formal extra Standard Benefit, no double award or mechanical bonus. Final failure margin -4 is DoF0, not evidence of high DoF realization. No Challenge award. Review actual greater degrees and other DXD rules later.
- **H1 mixed / concern:** 14 Semantic receipts, 6 used (NPC only), 8 unused. PC 0/7; Vane 1/2, Elias 3/3, Ruth Bell 2/2. The actual PC selectors are Journalist, Investigate, Discipline twice, Service, current region, WWI shell shock. Several were relevant but redundant with declared intent, broad, mistimed or would impose a voluntary reaction. Not just source shortage: even newly compatible skill/profession/private cards can go unused. NPC utterances sometimes close to literal selected text. No proven independent Prime improvement. H2 not exercised: no Dramatic draw due through three completed Spotlights under ordinary periodic policy. Do not force a new request to meet a metric.
- **H3 feasible, with agency caveat:** contextual Test selected at TN13, authored tests all TN7, automatic Favor behavior exposes legacy profile limit. H6 actual continuity: first observed pattern grounds later choice and DoS1 cooperation becomes firsthand opportunity; failed resolution stays failed. Need material subsequent consequences and actual independent-context comparison.
- Critical facilitation limitations: same author knows private scenario structure; contextual extra observation and live call recurrence are GM-authored facts, not independently simulated world processes. No causal explanation or confirmation of caller identity. The S1 sketch and local Elias presence are ordinary GM Fiat in addition to native evidence. A source reconciliation basis at Ruth interview mentioned Burroughs -1, but the actual diff since S2 close showed only Ruth 0 to +3; Burroughs -1 was pre-existing. Corrected interpretation in private evidence without rewriting the review ledger. Three actual source reviews reconcile Vane, Elias and Ruth Demeanor. No new production code or active prompt change.

## Verification and next boundary

All 23 native operations independently replayed with exact before/after digests; all four paired checkpoints restored through existing host.fork, native verification, SQLite integrity/foreign keys, bindings and dispositions passed. Initial independent replay check omitted the public wrapper's activity_receipt v1 stamp on native adjudication; corrected the verifier, not the state. Seven packet digests match settled exchanges; all 14 receipt dispositions recorded; zero pending. Source supplement rebuild reproduced exact pin. No new full CI claim, exact previously verified runtime used.

- Opening: eda6258fb4ea1c65244091b8c96149ec457a1b776277810de2065d455e661d26
- S1: 0ca4c065019894259f36a5512288a9a745a50a7a82819f71841a670346cade47
- S2: ca4f118f1d709c838a1d86b91dcf31b0fa4d1416bd9f7b90587ddced64d9c7b7
- S3: 9a5b2caa6a5725fd78ccff961025718440842e821ab677b4d84b0539221253ce

Private AGE-HGM-Boothbay43-private.zip, 1,109,270 bytes, 72 files (71 manifest entries), SHA256 5a0611f6cfbc0fdbd1638ae12d5ee5015f462ef164a45e4bf2f0db0d562de189. ZIP read-back hashes verified and terminal-increment (nonterminal Adventure) pair restored from archive; uploaded to personal Library, no separate Library download round-trip. Restore live/close-hgm-bay-s3 with archive's pinned library.sqlite and #802 runtime. Raw private packets not committed. Next actual choice from 16:25:30 Telephone Exchange, Favor0, XP10, composed ordinary treatment unchanged. No routine investigation extension solely for more cards or grades. Consider existing native support for a consequential response to unresolved local danger, extraordinary contact or missing person, in actor-visible context. Independent inference may be brought forward under HGM.6 without new orchestrator. Root roadmap untouched.

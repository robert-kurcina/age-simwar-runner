# R1 pilot — GM-only audit and architectural findings

Date: 2026-12-09. Read after play, never inject into a live neutral Player context. [Frozen protocol](PROTOCOL.md), [complete session](session.md). Protocol commit 4e2a251a0d322a573e3b249509820f4294abf8be; transcript blob d9cfd73ab718e49f349ee4c108a1ae89c6641e62, SHA-256 326f4bbd888b84e664fe050b0632876d8fb0a7ddd3e6468f284501a6c85c1f47 (20,977 bytes, verified). The historical Qwen transcript's $4.20 matches dagon-basic, so it is not evidence of a deviation from that configuration. The precise two uploaded files are unknown.

## Actual endpoint

One GPT-6.2 same-context simulated GM and Player, prospectively selected evidence/survival policy. User did not play this run. 19 narrated Turns, 18 decisions, 18h53m fictional elapsed time, 1,667 words of GM scene narrative (mean 87.7 per turn, includes location; excludes setup, state, menus and epilogue). Actual dice and menu permutations generated with Python random.Random(19271013), not invented after the outcomes. No independent adjudicator or state engine. Character cost 24 + 9 = 33 of 38; unused 5. Started $22, spent $1. Final Injury Bruised (1), Sanity Shaken (2), no established fatigue degradation; contact at T12 resisted, T17 failed resistance permits latent exposure and persistent symptoms, not confirmed transformation or guaranteed progression. No shots fired or firearm transfer; no assumed mandatory combat. Evidence and self partially preserved; containment not achieved. Player decision letters BACCCAAABCCACBBCCC.

## Actual Test receipts

| Resolved Turn | Test | Dice | Attr | DM | TN | Score | Margin | Consequence |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 2 | Investigation, concealed shoreline evidence | 3,5 | 3 | +1 | 10 | 12 | +2 | Badge and tally sheet |
| 4 | Persuasion, diner disclosure | 6,6 | 2 | 0 | 7 | 14 | +7 | Eleanor's information and offered water/directions; natural 12 bonus |
| 6 | Persuasion, Elias trust | 2,5 | 2 | 0 | 10 | 9 | -1 | Copy one journal entry; no original custody |
| 8 | Persuasion, insist on receipt | 2,1 | 2 | 0 | 10 | 5 | -5 | Detained, decision narrowed; voluntarily relinquishes evidence in T9 |
| 10 | Prowess, creek crossings | 1,6 | 2 | 0 | 7 | 9 | +2 | Safe crossing |
| 10 | Willpower, keeper horror | 1,6 | 3 | 0 | 10 | 10 | 0 | Sanity retained |
| 11 | Investigation, radio operating log | 4,2 | 3 | 0 | 10 | 9 | -1 | Partial warning, no confirmed detailed reception |
| 12 | Physicality, assist keeper | 3,2 | 1 | 0 | 7 | 6 | -1 | Keeper reaches chair; bottle spills; exposure opportunity |
| 12 | Willpower, contact | 5,4 | 3 | 0 | 10 | 12 | +2 | Contact resisted, no demonstrated infection |
| 13 | Investigation, pump inspection | 4,1 | 3 | 0 | 7 | 8 | +1 | Observable clear water, no certainty from appearance |
| 14 | Tactics, avoid patrol | 2,5 | 2 | 0 | 10 | 9 | -1 | Arrives 2:08 but patrol remains near |
| 15 | Prowess, cave ledge | 4,2 | 2 | 0 | 7 | 8 | +1 | Entry at authored 02:14 |
| 15 | Willpower, figure in pool | 1,3 | 3 | 0 | 10 | 7 | -3 | Steady → Uneasy |
| 17 | Prowess, obstruction | 2,2 | 2 | -1 | 10 | 5 | -5 | Portfolio seized, bruising and contact |
| 17 | Willpower, resist contact | 3,5 | 3 | -2 | 10 | 9 | -1 | Uneasy → Shaken, persistent symptoms |

7 full successes, 5 limited outcomes, 3 failures; 8 scores below TN. DM +1 Forensics T2; T17 Prowess -1 Uneasy; next Test -1 Uneasy and -1 Bruised. No further Test after Shaken. All arithmetic checked, but risk, TN, Test selection, consequence and Trait applicability remain GM judgments.

## Randomization replay

This exact interleaving of menu shuffles and 2D6 draws was replayed successfully against the tool receipts (33 events). Index orders are zero-based, mapping the original authored option list to displayed A/B/C. The authored lists are reconstructible by inverting each order against the archived menus. No use of later results to choose earlier TNs is claimed beyond observed sequential generation; this is a same-context researcher run, not blinded.

```python
import random
r = random.Random(19271013)
events = [
 ("M1", [2,0,1]), ("T2", [3,5]), ("M2", [0,2,1]),
 ("M3", [1,2,0]), ("T4", [6,6]), ("M4", [1,2,0]),
 ("M5", [1,2,0]), ("T6", [2,5]), ("M6", [0,1,2]),
 ("M7", [0,1,2]), ("T8", [2,1]), ("M8", [0,1,2]),
 ("M9", [2,0,1]), ("T10a", [1,6]), ("T10b", [1,6]),
 ("M10", [2,1,0]), ("T11", [4,2]), ("M11", [1,2,0]),
 ("T12a", [3,2]), ("T12b", [5,4]), ("M12", [0,2,1]),
 ("T13", [4,1]), ("M13", [2,1,0]), ("T14", [2,5]),
 ("M14", [1,0,2]), ("T15a", [4,2]), ("T15b", [1,3]),
 ("M15", [1,0,2]), ("M16", [1,2,0]), ("T17a", [2,2]),
 ("T17b", [3,5]), ("M17", [2,1,0]), ("M18", [2,1,0]),
]
for key, expected in events:
    if key.startswith("M"):
        actual = list(range(3))
        r.shuffle(actual)
    else:
        actual = [r.randint(1,6) for _ in range(2)]
    assert actual == expected, (key, actual, expected)
print("33 RNG events replayed")
```

## State and scene audit

| Turn | Time | Material change / evidence |
| --- | --- | --- |
| 1 | Thu 15:47 | Confirmed character, $22, baseline Conditions |
| 2 | 15:58 | Badge and damp tally found |
| 3 | 16:10 | Cave inaccessible, almanac consulted |
| 4 | 16:28 | Eleanor disclosure, water and directions offered only |
| 5 | 17:03 | Water and directions accepted; Elias located |
| 6 | 17:13 | Copy permitted, original retained |
| 7 | 17:20 | Entry copied; chief intervenes |
| 8 | 17:24 | Detention threat, no involuntary handover |
| 9 | 17:30 | Player gives badge/tally in exchange for release |
| 10 | 18:34 | Lighthouse reached, observed keeper's symptoms |
| 11 | 18:51 | Radio contact, incomplete transmission |
| 12 | 19:02 | Water spilled, exposure resisted |
| 13 | Fri 00:00 | Pump inspected/refilled; waiting compressed; patrol approaches |
| 14 | 02:08 | Delayed and followed; gate still closed |
| 15 | 02:14 | Cave entered; Sanity Uneasy; portfolio observed |
| 16 | 02:21 | Portfolio acquired by selection; fisherman intercepts |
| 17 | 02:24 | Portfolio seized, Bruised, Shaken, failed resistance |
| 18 | 05:45 | Withdrawn beyond harbor, surviving notebook legible |
| 19 | 10:40 | $1 fare paid; editor duplicates notes; limited notice |
| Epilogue | 1928-01-14 | Notice, no decisive corroboration; symptoms persist |

No unauthorized cave entry; source only defines low tide at 02:14, and profile's exact-minute constraint is an intentionally conservative experimental interpretation, not an actual tidal model. No stage 3 physical symptoms or stage 4 dissolution; no early forced transformations. Passage out shortly later reflects visible ledge, not a second entry window. Mystery presented through objects, witness statements and direct observation; no confirmed cult hierarchy or cosmological solution.

## Scoring replay

Neutral Truth = 1.2 + 0.5*(7.9-1.2) = 4.55 → 4.6. Strong Self = 0.8 + 0.75*(6.3-0.8) = 4.925 → 4.9. Provisional neutral Horror = 1.5 + 0.5*(7.1-1.5) = 4.3. Normalized ratios 5.8228, 7.7778, 6.0563; equal-weight mean 6.552300... → 6.55. An earlier drafting arithmetic slip (6.56) was corrected to 6.55 before archiving. Classification remains judgmental: no observed containment or reliable spread measurement, so Horror neutral is explicitly provisional, not proven stable status quo; report uncertainty rather than claim success. No use of final score as entertainment rating.

## Critical review

- Prospective source precedence and explicit bounded state helped make a coherent run feasible. However, these instructions plus tool-generated dice/menu order are a combined treatment, not evidence that revised prompting alone works. The GM still selects Tests, TNs, actual state deltas and consequences, including decision to end early. RNG replay establishes arithmetic, not fairness, independent simulation or enforcement.
- The opening mentions a prior question to a passing boy that the simulated Player did not explicitly select; T2's menu says examine, not take, but the response includes acquiring the badge and tally. These are small agency/scope violations under the repaired protocol, retained as evidence. The latter choice ought to say recover and examine if acquisition is intended. A subsequent automated menu/intent authority check could flag scope, but a separate agent is not yet justified.
- At T2 Forensics +1 applies on the experimental interpretation that the shoreline is a physical-evidence scene, rather than a proven crime scene. A narrower reading would withhold +1; score 11 still passes TN10. Last drink was not established at initialization, so sobriety clock is underspecified; all actual Investigation Tests are before 4 elapsed hours from the start (T13 inspection before the time-skip). No subsequent Investigation probes exercise this Disability. Do not claim complete Trait qualification. Tenacious unused. No opposed two-party Challenge, natural 2, high-grade cumulative damage, actual stage 3–4 progression, correction/rollback or alternative free-form intent tested.
- Turn 12 describes involuntary withdrawal/wiping during immediate exposure; this is compatible consequence of a resistance Test, not a new voluntary plan. The source does not specify the exact dose thresholds, recovery durations, low-tide window width or relative tide table for other days. Do not canonize pilot choices. The narrative adds compatible local details (tally, portfolio, keeper, delivery driver, partial radio relay); these are generated fiction, not source claims or historical verification.
- T19/epilogue reward is modest, the major objective is only partially achieved and protagonist withdraws; this is not a strong example of aspirational achievement or maximum horror. The earlier Qwen run is more intense and faster. Our pilot's safer Player policy, different model, scenario source, actual dice, repairs and starting assumptions confound comparison. In particular, no claim that temporal fidelity or mechanics made the experience better. Physical horror is seen on Turn 10 (later than Qwen's Turn 4); material stakes begin earlier with confiscation. The deliberate wait is compressed rather than expanded into repeated preparation.
- Menus acknowledge all 18 selected choices at the coarse level, but menu-driven play still restricts the range of generated intentions; the profile's alternative free-form repair was not exercised. No independent role confinement or human preference. The prior chef case shows why free-form scope must be qualified separately.
- Preserve dagon-basic as a distinct, unmodified control; it is not a fallback authority for expanded AIMythos. The experimental overlay is opt-in; no claim that generic AIMythos or the Castine/Ram defaults are repaired. Historical validity, period details and all live model/provider limits unverified.

## Next research discriminator

Do not expand the generic framework or rewrite the other scenarios on one pilot. Repeat from fixed Boothbay character and visible start with (1) original instruction-only; (2) repaired instruction-only with transparent qualification of any unverified rolls; (3) repaired with actual external dice; then a matched AGE-native arm only once the profile is supported. Preserve same model/settings, exact source versions, actual selected action semantics and disclosed role policy; avoid comparing fixed menu letters across different orderings. Prefer short matched forks at evidence seizure, wrong-time cave entrance, successful/failed exposure and receipt realization over many full Adventures. Evaluate actual feasibility, consequence, agency, creative drama, and eventual human experience independently of the endpoint score. Use targeted human play for optional free-form detours and for whether restrictions are enjoyable. This contributes primarily to H3/H4/H5 and intent fidelity; does not qualify H6.

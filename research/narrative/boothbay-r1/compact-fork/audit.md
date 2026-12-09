# Compact R1 fork — execution and review

2026-12-09. [Protocol](PROTOCOL.md) committed at 862768b9393b2f5c4775491e743534d5f4b86f8b before play. [Delivered session](session.md), blob 1aeae47a10c7e658471997fc3617e8d39821d84b. Reused actual archived R1 through T13, then new qualitative GM-authored circumstances and tool-generated Tests. This is actual sequential same-context simulated external play, NOT independent GM/Player inference, human play, a restored save, native DXD execution or a controlled comparison of information budgets. The GM knew earlier research and both roles. The compact treatment and initial independent radio event changed together. No source or production rules altered.

## Actual sequence and receipts

| Turn | Intent | Attribute, DMs, TN (set before draw) | Dice, score and margin | Accepted consequence |
| --- | --- | --- | --- | --- |
| 14 | C transmit location and evidence | Investigation 3, status DM0; base TN10, +2 Alcoholic trigger assumed from >8h without recorded drinking; no forensic DM | 2,5; 10/TN12, -2 | Limited; station repeats location, no acknowledgment of copied evidence |
| 15 | A tell men outside station knows location | Persuasion2, DM0, TN10, one spokesperson opposing; full delay, limited temporary time, failed no delay | 4,2; 8/TN10, -2 | Limited; five-minute ultimatum, second man at pump |
| 16 | C signal vessel | Tactics2, DM0, TN10; uncertain visibility/recognition at night, routine stair access; full response/approach, limited acknowledgment only, failed no response | 6,2; 10/TN10, 0 | Full success; vessel responds and approaches, no rescue yet |
| 17 | C descend and meet vessel | Prowess2, DM0, TN10, one obstructing man; full reaches shore, limited pursued, failed stopped | 2,2; 6/TN10, -4 | Failure; held at coat, no shore access, notebook demanded but not surrendered |
| 18 | B call to crew | Feasible shout; no Test, actual approach already established | — | Crew arrives after elapsed time; keeper independently testifies, man releases coat in presence of witnesses |
| 19 | B accept passage | Ordinary offered transport, no Test; no remaining demonstrated obstruction | — | Actual boat departure with notebook, keeper stays; later editor account in epilogue |

The sobriety trigger was underspecified historically; no drink has been recorded since T1 15:47 and flask remains half-full. Assumed sobriety from start for this new Test, disclosed rather than asserting a known last drink. Without trigger, T14 score10 meets TN10; different outcome, so this assumption materially affects the branch. No PTSD trigger established, no applicable Skill DM claimed; no new horror exposure or automatic Sanity loss. T15 and T17 use fixed-TN opposed Tests, not two-roll Challenges. No claim that the GM's selection of Tactics for signaling or TN10 for these circumstances is uniquely correct. All four actual rolls were produced after selecting the action/stakes/TN; no rerolls.

One full success, two limited outcomes, one failure. Four tool draws, six shuffled menus, ten branch RNG events. Injury Healthy, Sanity Steady, fatigue unchanged, cash/inventory unchanged (no fee asserted; boat passage volunteered). New accepted local narrative facts: radio returned briefly after midnight, then aerial destroyed; approaching men obstructed withdrawal; successful signal brought vessel closer; keeper testified and stayed voluntarily; boatmen offered and delivered passage out of harbor. No new confirmed cause, cult identity, infection, mechanical ability, tide access, artifact acquisition or containment. Departure beyond harbor at T19; later editorial publication and surviving account are qualitative epilogue resolution, not an executed subsequent trip or independent corroboration. No force of arms. Patrol's identification as police is their claim, not verified status.

## Reproduce RNG

```python
import random
r = random.Random(19271013)
prefix = [
 ("M1",[2,0,1]),("T2",[3,5]),("M2",[0,2,1]),
 ("M3",[1,2,0]),("T4",[6,6]),("M4",[1,2,0]),
 ("M5",[1,2,0]),("T6",[2,5]),("M6",[0,1,2]),
 ("M7",[0,1,2]),("T8",[2,1]),("M8",[0,1,2]),
 ("M9",[2,0,1]),("T10a",[1,6]),("T10b",[1,6]),
 ("M10",[2,1,0]),("T11",[4,2]),("M11",[1,2,0]),
 ("T12a",[3,2]),("T12b",[5,4]),("M12",[0,2,1]),
 ("T13",[4,1])
]
branch = [
 ("M13",[2,1,0]),("T14",[2,5]),("M14",[1,0,2]),
 ("T15",[4,2]),("M15",[2,1,0]),("T16",[6,2]),
 ("M16",[1,2,0]),("T17",[2,2]),("M17",[2,0,1]),
 ("M18",[2,0,1])
]
for key, expected in prefix + branch:
    if key.startswith("M"):
        actual = list(range(3))
        r.shuffle(actual)
    else:
        actual = [r.randint(1,6) for _ in range(2)]
    assert actual == expected, (key, actual, expected)
print("23 inherited + 10 fork events reproduced")
```

Menu permutations map original authored indices to displayed order (zero-based). Actual selected letters CAC CBB (without spacing: CAC CBB → CACCBB). Invert each recorded permutation to recover authored ordering from transcript. R1 seed shared through the fork; after diverging decisions the stream's meaning differs, so equal seed does not imply comparable outcomes. No future draws used to choose earlier TNs as observed in sequential tool calls; this is not blinded or independently verified adjudication.

## Scoring

Same repaired R1 endpoint anchors, subjective tier choice and reproducible arithmetic. Truth neutral 4.6/7.9; Self best 6.3/6.3 (physical/mental state at ending intact, no established transformation; absence of evidence is not absolute absence of infection); Horror provisional neutral 4.3/7.1. Normalized equal-weight mean 7.293040946 → 7.29/10. If Self assigned strong rather than best for uncertainty of long-term exposure, 4.9 instead of 6.3 yields 6.55/10. Neither number measures experience. No demonstrated containment, no definitive investigation success, no guarantee of safe later years; use uncertainty, not invented aftermath.

## Player-facing information and input

Whitespace words of delivered GM paragraphs only; exclude headings, menus, status/stock, setup, and epilogue. Historical R1 same turn numbers include original waiting/inspection T13, so different events/segments and not a paired information-only contrast.

| Turn | Compact prose | Compact options (all three, excl. labels) | Original R1 prose | Original R1 options |
| --- | ---: | ---: | ---: | ---: |
| 13 | 26 | 16 | 83 | 39 |
| 14 | 36 | 26 | 71 | 33 |
| 15 | 35 | 19 | 90 | 33 |
| 16 | 43 | 23 | 83 | 35 |
| 17 | 41 | 18 | 97 | 29 |
| 18 | 46 | 31 | 75 | 38 |
| 19 | 56 | 0 | 102 | 0 |
| Total | 283 | 133 | 601 | 207 |

Six Player inputs each one letter in both forks; compact mean prose 40.4 words/Turn vs historical segment 85.9, about 53% fewer words. 22.2 option words/menu vs 34.5. Status reporting compresses unchanged state rather than repeatedly print whole inventory; inherited T13 inventory is explicitly displayed at opening. Count excludes visible state and epilogue, so not total interaction bytes or cognition. AICCM Qwen normalized 66-command transcript has 400 GM response words (6.1 per response), 87 command words (1.32 per command), excluding opening and score footer; there are no explicit A/B/C menus. The original Qwen AIMythos session uses longer scene descriptions (earlier estimate ~187 words/Turn) but limited bounded affordances and one-letter choices. Distinguish amount of exposed *actionable information*, breadth of decision, literary density and actual GM-side prompt length. None of these counts estimates the LLM's hidden reasoning, inference latency or human cognitive load.

## Findings and critical review

The new situation makes prior accomplishments and losses useful without requiring complex Player plans. Partial communication supplies credible leverage; the resulting limited delay exposes a vessel-signal opportunity; success at signaling creates outside witnesses; the failed escape matters until those witnesses arrive. That is a small consequence-propagation example, not proof of a repeatable treatment. The Player need only select C/A/C/C/B/B, while the GM creates and adjudicates the emerging possibilities. No need for further tide excursion, forced corruption, repeat radio attempts or prolonged negotiations.

The outcome is still fundamentally restorative/evasive, and the compact fork is neither more horrific than Qwen nor necessarily better than R1. It adds an approaching vessel, signal lantern, rear path, crew offer and an NPC motive change through ordinary GM Fiat. These are compatible but invented local details, not source-established infrastructure or validated historical procedures. The unsupported precise logistics of offshore approach/launch travel are a real judgment boundary; no claim of a modeled maritime route or universal rescue response. The final release is a convenient qualitative NPC choice, supported by actual approaching witnesses but not an independently simulated or opposed Test. The crew's arrival was driven by actual signal success, but no guarantee that such a signal would reliably secure escape. The keeper's well preference and cooperation are authored, not separately inferred. We preserve the failed movement rather than convert it to immediate success; the later new witness circumstance changes the guard's action. On the failed-escape boundary a competent GM could instead retain detention. Do not claim high-grade mechanical efficacy or independent agency. Compact prose is mostly plain, with less atmospheric elaboration; whether a human prefers it is untested. Two early messages were under the target 35 words; the range was guidance, not a quota.

The predecessor evidence is **limited in interaction scope**, as author clarified, not a full-quality benchmark for AGE. AICCM's explicit objective and small command set, and AIMythos' three generated options, minimize player input effort. Neither tests complex unprompted intent, rich Character expression, sustained independent NPC agendas, emergent campaign-scale goals or extensive free-form mechanical negotiation. AGE must support those without requiring them at every exchange. The player should be able to respond with a brief intention, or a complex plan when warranted. Do not adopt mandatory menus or fixed word ceilings. Preserve expandable relevant rules/state/description and clarify genuinely ambiguous intents; no hidden facts exposed by a desire to reduce friction. GM-side selective retrieval is separate; this experiment never reduced internal context.

## Disposition

Bounded proof of feasibility of a compact interface with tool-assisted AIMythos adjudication and causally linked qualitative developments, NOT H6 qualification or evidence that brevity causes better experience. No new AGE operations, rules or code. Retain P1/P2 inconclusive; no further same-context matrix. When actual independent transport is verified, compare matched visible facts and action affordances at a genuine AGE decision boundary: compact default vs existing presentation, equivalent information and same authority, optional detail on demand; separate richer circumstances from brevity, and test brief and complex free-form inputs. Evaluate actual human anticipation, comprehension, agency, response time and realized consequences. The user has not played this fork. Existing HGM.6/HA.3 admission and VR.5 hold unchanged.

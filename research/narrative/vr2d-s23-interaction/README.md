# S23 — read-only interaction presentation screen

2026-12-09. Continuation of [VR.2d](../2026-12-09-interactive-fiction-delivery.md). PR #878 merged before this work. Exact [published S23 source](../../../docs/narrative-ea1f-unflooded-close23.md) and [PT.1 diagnostic](../../../docs/narrative-pt1-rc1-offline-baseline.md) reread. The private packet ZIP identified in S23 was not recovered in the accessible Library search; the historical report is the basis, not the original packet bytes. No new native execution, actual panel, independent inference or human preference test.

The [fixture](fixture.json) reconstructs historical public facts, intent, terms, acceptance and result. Dialogue except the two quoted lines is newly paraphrased, not original role packets. The three presentations are scripted alternatives sharing a single historical selection and receipt; they are not three played Adventures. The fixture is research-only and contains the known future outcome; do not send the whole JSON to a Player or untrusted role in a live experiment.

## Shared opening and Player intent

**GM:** The auctioneer’s bell rings once. From the platform comes your own voice. “Elsie. Tell them who I am.” The stranger bears your face and claims you have stolen his identity. Elsie says her brother died in 1925. The stewards hear both claims. The road remains open.

**Player:** I want to expose a contradiction in his account without force or giving up my notebook.

## A — Combined presentation

**GM:** The GM recommends INT / Reasoning: challenge the stranger’s account directly. Alternatively, INT / Investigate compares witnesses’ accounts. A success establishes a contradiction sufficient to discredit the accusation. Failure means exclusion from the market; the road remains open. Your notebook is not at stake. Effective TN 13; DMs +5 and +4 respectively. Favor 0; Drama 0. You can propose another approach.

Base TN 10; severe Injury adds 3. Historical ordinary Test probabilities: Reasoning 5/12 (41.7%); Investigate 5/18 (27.8%). No reviewed ad hoc Hook or authored Inspiration cue applies to this recorded request.

**Player (historical selection, paraphrased):** Use INT / Reasoning to challenge his account. I accept the risk of exclusion and authorize the Test without spending Favor or Drama.

**GM:** Recorded Test: dice 3, 1; DM +5; score 9 vs TN 13; failure, DoF0. No Favor or Drama spent; no new XP.

The stranger answers that the name on a coffin does not prove who was buried. The stewards find no decisive contradiction. They exclude you from the market, but you keep your notebook. Elsie takes your arm. “Then I’m leaving too.” She accompanies you to the road edge. His identity remains unresolved. Your intended visit to Arthur remains unfulfilled.

## B — Conversational delivery

**GM:** The GM recommends INT / Reasoning: challenge the stranger’s account directly. Alternatively, INT / Investigate compares witnesses’ accounts. A success establishes a contradiction sufficient to discredit the accusation. Failure means exclusion from the market; the road remains open. Your notebook is not at stake. Effective TN 13; DMs +5 and +4 respectively. Favor 0; Drama 0. You can propose another approach.

**Player (scripted inspection, not a recorded historical action):** Why TN 13, and what are my chances with each approach?

**GM:** Base TN 10; severe Injury adds 3. Historical ordinary Test probabilities: Reasoning 5/12 (41.7%); Investigate 5/18 (27.8%). No reviewed ad hoc Hook or authored Inspiration cue applies to this recorded request.

**Player (historical selection, paraphrased):** Use INT / Reasoning to challenge his account. I accept the risk of exclusion and authorize the Test without spending Favor or Drama.

**GM:** Recorded Test: dice 3, 1; DM +5; score 9 vs TN 13; failure, DoF0. No Favor or Drama spent; no new XP.

The stranger answers that the name on a coffin does not prove who was buried. The stewards find no decisive contradiction. They exclude you from the market, but you keep your notebook. Elsie takes your arm. “Then I’m leaving too.” She accompanies you to the road edge. His identity remains unresolved. Your intended visit to Arthur remains unfulfilled.

## C — Conversational with optional disclosure

**GM:** The GM recommends INT / Reasoning: challenge the stranger’s account directly. Alternatively, INT / Investigate compares witnesses’ accounts. A success establishes a contradiction sufficient to discredit the accusation. Failure means exclusion from the market; the road remains open. Your notebook is not at stake. Effective TN 13; DMs +5 and +4 respectively. Favor 0; Drama 0. You can propose another approach.

*Optional mechanical details — collapsed by default. Expand if wanted.*

**Player (scripted local expansion, not an in-fiction action):** Expand details.

**Expanded text:** Base TN 10; severe Injury adds 3. Historical ordinary Test probabilities: Reasoning 5/12 (41.7%); Investigate 5/18 (27.8%). No reviewed ad hoc Hook or authored Inspiration cue applies to this recorded request.

**Player (historical selection, paraphrased):** Use INT / Reasoning to challenge his account. I accept the risk of exclusion and authorize the Test without spending Favor or Drama.

**GM:** Recorded Test: dice 3, 1; DM +5; score 9 vs TN 13; failure, DoF0. No Favor or Drama spent; no new XP.

The stranger answers that the name on a coffin does not prove who was buried. The stewards find no decisive contradiction. They exclude you from the market, but you keep your notebook. Elsie takes your arm. “Then I’m leaving too.” She accompanies you to the road edge. His identity remains unresolved. Your intended visit to Arthur remains unfulfilled.

C emulates a view, not an actual interactive implementation. A combines relevant proposal information before explicit acceptance, not before the Player expresses intent. B and C deliberately have identical default proposal and optional detail content; they differ only in access mechanism. All arms have a free-form route. The recorded outcome is displayed only after the historical authorization. A different method or resource allocation cannot use this receipt and is out of scope.

## Executed checks and volume

[Structural audit results](presentation-audit.json) calculated against the authored data: all three place the entire expanded historical terms before authorization, do not reference receipt/outcome fields before authorization, display one historical result afterward and use the same receipt. Enumerated 36 ordinary 2D6 outcomes independently check 15/36 (DM5) and 10/36 (DM4) for TN13; actual dice3+1+5=9, margin -4. These checks are of data structure/arithmetic, not runtime security, actual state isolation, native replay, exactly-once execution, legal preview support or generated prose fidelity. The display text was manually reviewed against the report. The fixture's wording that the Arthur visit is still ahead means only unresolved; the renderings use the more precise wording. No guarantee of future travel.

| Measure | A | B | C |
| --- | ---: | ---: | ---: |
| Shared opening Fiction words | 46 | 46 | 46 |
| Terms visible by default (words) | 92 | 61 | 61 |
| Additional detail words if inspected | 0 | 31 | 31 |
| Separate scripted inspection exchange | 0 | 1 conversational | 1 local expansion |
| Historical authorization | 1 | 1 | 1 |
| Receipt and outcome words | 80 | 80 | 80 |

Whitespace counts exclude labels and explanatory instructions. All arms disclose the same information on the scripted expanded path. Without optional inspection B/C show 31 fewer words, with the objective, stakes, effective TN, both approach DMs, no spendable Favor/Drama and alternate-intent availability still visible. This is not a measured reduction in cognition, model calls or latency. The two odds are derived from the recorded ordinary Test terms, not general predictions for other Character states. No general claim that all mechanics can be inspected locally; an unanticipated alternative or changed state requires contextual arbitration and possibly a new inference.

## Architect review

The principal candidate benefit of C is not reduced narrative volume: it removes the need for another conversational request merely to re-display known information. Once a trusted proposal exists, presentation-only inspection/collapse can in principle be handled by the client without new adjudication. B provides the same expressive flexibility through conversation. A may be faster and clearer when the entire proposal is already short. For this simple two-method case (no spendable resources), C's incremental benefit is likely small; it might be inferior if it draws attention to odds rather than Fiction. A panel should not automatically open on every Test or turn every intention into a mechanical negotiation.

This is also why a generic panel implementation is premature. PT.1 documented the absence of a general production preview API and activity-dependent modifiers. A projection cannot make unavailable or stale terms true. Reuse scoped proposals when present; surface uncertainty and revalidate material changes. Do not implement a second resolver, show future receipts, use diagnostic interception as a production interface, or infer authorization from a view event. The current fixture checks sequencing, not enforcement. Verify the actual runtime on admitted later trials: no-Test routine path; optional detail skipped; clarification of method; alternate approach; genuine resource spend where permitted; cancellation; stale revision; duplicate submission and role visibility. Test only supported cases, no invented resources or repeated historical roll.

**Disposition:** bounded presentation exercise complete; human preference and production feasibility remain unqualified. The next informative step is a real human comparison using a fresh admitted decision boundary, with the Player able to choose whether to inspect, negotiate or accept. This historical case may serve as a rehearsal only, especially since the outcome is known. Do not run more authored A/B/C matrices. Keep the length-only comparison and independent creative qualification distinct, retain VR.5/HGM.6/HA.3 gates. No runtime, native state, GM instructions or source rules modified.

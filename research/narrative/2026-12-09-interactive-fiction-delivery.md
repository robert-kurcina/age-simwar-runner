# Interactive Fiction delivery: economy, texture and decision boundaries

2026-12-09. Author preference: ordinarily approximately 150–200 words per substantive Interactive Fiction iteration; fewer for clarification or guidance to the Pivoton Player. Infinite Worlds' Dagon presentation is too verbose for the author, but its verbosity is worth investigating. This is a flexible experience target, not a mandatory minimum, cap, token budget or model-side context limit. No production guidance/runtime change.

## Source remeasurement

Reopened the complete supplied *The Dagon Conspiracy* PDF (IW_Story_Export_HHocHFsc7Q.pdf, 145 pages, SHA-256 `8fc23a153b019e84a19ea168fce2d93f8555af27231269458e688de441d3d6c8`). This is the user-supplied export, not an independent sample of the Infinite Worlds service or a verified account of its internal implementation. Do not claim all Infinite Worlds Adventures use this length.

Extracted all 141 turn pages (PDF pp.5–145) using PyMuPDF, grouped by the printed Turn number; body spans OpenSans-Regular 11pt, Player action spans OpenSans-Italic 12pt; excluded headers, portrait labels, footers, front matter and standalone dash separators. Counted whitespace-separated words, retaining hyphenated compounds as printed. The opening objective and closing epilogue remain in body counts. This independently remeasures and supersedes the approximate earlier 497.7 figure.

| Measure | Observed |
| --- | ---: |
| Delivered Turns | 63 |
| Recorded Player actions | 62 |
| GM body words | 31,378 |
| Mean GM words/Turn | 498.1 |
| Median | 493 |
| Range | 377–728 |
| Turns above 200 words | 63/63 |
| Turns above 400 words | 60/63 |
| Player action words | 1,030 |
| Mean words/Player action | 16.6 |

Excluding the 30-word explicit opening objective alone gives 31,348 body words, mean 497.6. No claim about token use or reading time. At 175 words per iteration, 63 iterations would contain 11,025 words, approximately 65% fewer than observed; this is arithmetic, not a recommendation to erase two thirds of the Fiction or preserve the same turn count.

## Why investigate the longer form?

The source supports a distinction between density of consequential material and surface length. The following selected cases are diagnostic examples, not a systematic qualitative code of all turns.

| Turn (PDF pages) | Words | Material and potential cost |
| --- | ---: | --- |
| 2 (7–8) | 490 | Routine drink/door action receives extended bodily and habitual detail; Margaret's warning, personal loss, and question about the investigation create a real relationship opportunity. Some detail serves Character texture; some delays that opportunity. The GM also assumes entry permission and PC gestures. |
| 18 (40–41) | 453 | Watching Waite establishes a patrol circuit and a possible ninety-second window. Atmospheric observation and internal speculation occupy much of the passage; the actionable discovery can be communicated more economically. |
| 31 (67–68) | 445 | Brief addendum to evidence envelope expands into sealing, retrospective reflection and repeated equipment checking. Concrete custody, witness details, and intended handoff matter; most routine handling can be compressed. |
| 50 (109–111) | 517 | Webb's conflicting loyalties resolve into a consequential choice; several NPCs act in a rapidly changing confrontation. Rich dialogue and relationships have higher value here. PC speech and additional action are partly authored by the GM; verbosity and agency scope are distinct problems. |
| 63 (143–145) | 728 | Handoff to investigators, evidence summary and earned publication epilogue. Longer closure may be warranted, though repeated exposition can be reduced. Not an ordinary turn. |

Turn 18's observation of Waite and Turn 31's preparation take several hundred words without proportionately changing the decision landscape. Turn 50 contains more significant developments despite a similar length. This suggests measuring what the prose actually accomplishes: atmosphere, distinct voice, comprehensible affordance, changed stakes, relationship development, earned discovery and consequences. Do not reward information density alone or treat all sensory detail as waste. In horror, anticipation and dread can themselves be meaningful experience. A brief response can still be banal, ambiguous or railroading.

## Local retrospective compression examples (not gameplay)

Same researcher authored these paraphrases after seeing the source. They are examples of alternative presentation, not independent inference, actual delivered Fiction, an authority replay or a preference trial. Keep full source available for checking. No new outcome or mechanic intended.

### Turn 18 — 148 words

From the boarding-house window, you watch Waite in the chandlery doorway. He shields the glow of his cigarette and ignores passing traffic. His attention stays on the building.

Over nearly an hour, a pattern emerges. About every twenty minutes he makes a three-minute circuit: south to inspect the rear alley, past the front of the boarding house, then north to check the harbor road. While he checks the alley, the front entrance is out of his sight. His northern circuit leaves both exits unwatched for perhaps ninety seconds.

It is 8:17 PM. The fog has thickened and the streets are nearly empty. The interval may be enough to get out of sight, but there is no assurance that the watcher will maintain this routine or that he will not notice your absence. You have identified a possible opportunity to leave without confronting him. Waite returns to his post.

### Turn 50 — 163 words

You call on Webb to protect his nephew. Connor appeals to the principles his uncle taught him. Webb turns his shotgun on Captain Marsh.

He admits his complicity in the concealment of earlier deaths, including Mary Doyle's, and orders Connor to take you and Margaret to town and summon the state police. Abel drops his knife at Webb's command. Gilman draws his revolver and accuses Webb of betraying men whose crimes he shares.

Marsh lunges at Connor. Webb fires, striking Marsh in the shoulder. The captain falls wounded in the mud. Gilman swings his weapon toward you, but Connor draws and orders everyone to stop. He holds Gilman at gunpoint while Webb covers Marsh.

You pull Margaret toward the wagon. Abel backs away from his father with raised hands. Marsh threatens retaliation. Webb tells Connor to drive and says he will ride in back, keeping Gilman and Abel under guard. The opportunity to escape is immediate, but the confrontation has not yet ended.

The first retains the route, cadence, observation window and uncertainty but removes much of the repeated sensory and internal description. The second preserves the recorded major actions, but compresses the emotional process of Webb's decision, specific confessions and dialogue. That sacrifice may be material to a climax. It also retains the source's unselected PC action of pulling Margaret; in actual AGE play do not introduce an additional Player action merely to compress or complete a scene. These are descriptions of the historical record, not an endorsement of its agency. Neither rewrite proves equivalence of all information or improved literary quality; the second omits named confessional details. The preferred range should guide composition rather than force lossy truncation.

## Research design — within VR.2d (related VR.2c/VR.4a)

After the independent inference/admission gate, select two genuine fixed AGE decision boundaries with available complete authoritative receipts and Player intent: one routine/intermediate, one significant dramatic scene. Compare the current material-first presentation against a single 150–200-word preference treatment for substantive Fiction. For genuinely routine clarification/terms, shorter responses in both arms; examine those separately. Freeze actor-visible facts, actual state, accepted consequence, intent, underlying GM context, optional detail access, model and settings. Do not regenerate the adjudication, change world facts or add mandatory menus to make prose easier. Keep new GM proposals separate from rendering-only tests. First screen one pair per boundary with actual human review, then repeat if useful; independent model calls and order balancing when available. Preserve raw outputs and actual word counts, not edited versions masquerading as generated output.

Compare reading effort, anticipation, perceived agency, whether the immediate possibilities are understandable, literary voice and atmosphere, materially omitted facts, whole-intent fidelity, outcome and consequence visibility, and need for follow-up clarification. Count actual whole-exchange latency only when measured. A long response is justified if its additional material matters; a short one succeeds only if it remains vivid and actionable. Clarification or guidance should not be padded to 150 words. Long dialogue/climax/epilogue may exceed 200 where warranted, or stop at the next genuine Player decision rather than silently resolve it. No fixed sub-budgets, automatic summary, hard word-cap validator or new renderer required. Preserve GM-side context and optional detail; no claim that short player-facing prose reduces prompt load.

## Interaction granularity — author-approved research direction

The author confirms the prior UX concept of an optional mechanical panel, informed by the Glass Cannon *Time for Chaos* human-GM reference. The supplied ten-session caption corpus contains unlabeled, multi-party spoken exchanges, not a sequence of individually identified complete GM responses. The observed alternation of brief clarification, Test terms, descriptions, NPC dialogue, outcomes and Player participation motivates a conversational interaction hypothesis; it does not establish an optimal word count, speaker-specific distribution or comparative preference. Keep the 150–200-word target for substantive Fiction, not each interaction or Spotlight.

### Interaction contract (candidate, not production specification)

- The main Fiction/conversation presents the perceptible circumstances and salient default affordances. The Player can accept a proposed approach, express any feasible free-form intent, ask a question, or inspect alternatives; a menu is not compulsory. Mechanical clarity is not optional for a material commitment whose authorization is required.
- The optional expandable panel projects the current authorized Character Properties, supported approaches and proposed Test terms: purpose, foreseeable stakes, applicable Attribute/Skill/Trait, known base/effective TN and DM, eligible allocations and resources, and available alternatives. Disclose uncertainty and respect Partial Information, hidden GM facts and actor visibility. Do not assert an exact effective TN, probability, or resource eligibility unsupported by current authority. The GM's contextual recommendation is not a universal optimum or an automatic selection.
- Keep a pending proposal distinct from an accepted intention, authorization, committed native result and subsequent literary realization. Inspection, collapse, explanation and unaccepted suggestions do not draw dice, spend resources, advance time or mutate world state merely because the interface was used. In-fiction inquiries/actions may have actual costs when resolved. Ordinary unambiguous actions need not be forced into a negotiation or a Test. Material commitments, discretionary expenditures and changed stakes remain Player-owned. Never treat a collapsed panel or silence as consent.
- Bind proposals to actor, session/branch, relevant state revision and intent. Revalidate applicability and material terms at the actual commit boundary; if conditions change, invalidate stale previews and obtain renewed acceptance where needed. Prevent duplicate execution on retries or repeated clicks; preserve actual receipts, accepted consequences and role-local history. No fabricated preview from the historical diagnostic interception, no second rules engine, no exposure of GM-only Knowledge. Any supported post-roll option must follow its own source rule/timing, not a generic pre-roll control.
- The GM realizes committed consequences and returns control at the next meaningful decision. A substantive Fiction passage can include material already authorized by the Player, but should not swallow a new decision, arbitrarily resolve a pending choice or require every Scene to stop after a trivial acknowledgment. This is variable granularity, not a new game mode, new Spotlight definition or a fixed number of subturns.

### Staged qualification — VR.2d

1. Preserve the fixed-receipt prose comparison above. Keep interaction protocol unchanged while comparing length/presentation, so a change in granularity is not attributed to brevity.
2. Reuse the recorded [PT.1 baseline](../../docs/narrative-pt1-rc1-offline-baseline.md) and [actual S23 exchange](../../docs/narrative-ea1f-unflooded-close23.md). S23 includes six accepted role exchanges, two candidate methods, a separate Player choice and matching committed native Test terms. Its same-context facilitator and stop-before-RNG diagnostic do not establish a general production preview API or independent human negotiation. Begin with a read-only presentation of these archived terms/results, without re-executing the historical roll. Preserve the original history and actual receipt. Use text emulation of collapsed/expanded information rather than write a panel.
3. At an admitted matched decision boundary compare **A** combined presentation, **B** separate concise conversational exchanges, and **C** B with on-demand mechanical disclosure. A must still obtain every required authorization before resolving; it is not a license to collapse a genuine decision into a completed outcome. Hold model/configuration, starting state, visible facts, Character, initial intent, eligible approaches, available source access, stakes and authority constant. For a presentation-only comparison hold selected method/terms/receipt fixed; for a live choice comparison preserve actual altered intention and allocations, resolve under native authority on isolated checkpoints, and acknowledge divergent outcomes rather than force the same result. Keep equivalent detail accessible in each arm; distinguish access friction from the presence of information. Compare B/C first where panel emulation is the specific question; no automatic full factorial. Use a routine action without a Test, an ordinary supported Test and a material resource/alternative-method case only when existing authority and real fixtures support them; do not invent resources in S23 (Favor and Drama are zero).
4. Assess actual human comprehension, voluntary use of defaults/alternatives/detail, ability to express a brief or elaborate intent, need for clarification, missed decision opportunities, perceived interruption, meaningful Fiction/voice, commitment and state fidelity. Record per-interaction and full intent-to-realized-consequence timing, including negotiation, retrieval, tools, retries and inference. Distinguish voluntary human think time from machine delay. Preserve the [v15 responsiveness targets](../../docs/narrative-v15-ontology-goal-drift.md): ordinary meaningful response ideally within five seconds, ordinary 30 seconds or more unacceptable; never substitute filler or a fast preliminary acknowledgment for completed resolution. More interactions may increase end-to-end latency, and expanded mechanics may encourage optimization/administrative diversion. Evaluate both with actual evidence; no speed claim from word count.
5. Promote only if user-controlled granularity improves comprehension, participation or flow while preserving authority, visibility and meaningful creative experience, and latency remains acceptable to the author. No repeated same-context matrix or UX acceptance by simulated Player alone. If panel emulation adds friction without benefit, retain the simpler conversational treatment. Identify concrete preview/authorization gaps before author review at VR.5; no production panel, renderer, optimizer, new subsystem, independent transport claim or changes to held HGM.6/HA.3. Full-duplex voice remains a separate deferred direction.

## Disposition

Adopt the author's preference as a documented experience objective, not a production instruction change or qualified treatment. The older MD.3b results (177/186.75 mean words) and HA.3 (~186) show that the proposed range is already attainable in bounded AGE play. Compact R1 (40.4 mean) demonstrates an extreme, limited interaction example, not a preferred general literary style. Infinite Worlds' longer responses may convey depth, voice and consequential NPC relationships; they can also burden routine actions with excessive exposition and sometimes overrun Player-owned decisions. Whether 150–200 words preserves the valuable parts in AGE remains to be evaluated. No new gameplay, independent inference or human acceptance claimed here. Existing P1/P2, HGM.6/HA.3, VR.5 gates unchanged.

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

## Research design — within existing VR.2c/VR.4a

After the independent inference/admission gate, select two genuine fixed AGE decision boundaries with available complete authoritative receipts and Player intent: one routine/intermediate, one significant dramatic scene. Compare the current material-first presentation against a single 150–200-word preference treatment for substantive Fiction. For genuinely routine clarification/terms, shorter responses in both arms; examine those separately. Freeze actor-visible facts, actual state, accepted consequence, intent, underlying GM context, optional detail access, model and settings. Do not regenerate the adjudication, change world facts or add mandatory menus to make prose easier. Keep new GM proposals separate from rendering-only tests. First screen one pair per boundary with actual human review, then repeat if useful; independent model calls and order balancing when available. Preserve raw outputs and actual word counts, not edited versions masquerading as generated output.

Compare reading effort, anticipation, perceived agency, whether the immediate possibilities are understandable, literary voice and atmosphere, materially omitted facts, whole-intent fidelity, outcome and consequence visibility, and need for follow-up clarification. Count actual whole-exchange latency only when measured. A long response is justified if its additional material matters; a short one succeeds only if it remains vivid and actionable. Clarification or guidance should not be padded to 150 words. Long dialogue/climax/epilogue may exceed 200 where warranted, or stop at the next genuine Player decision rather than silently resolve it. No fixed sub-budgets, automatic summary, hard word-cap validator or new renderer required. Preserve GM-side context and optional detail; no claim that short player-facing prose reduces prompt load.

## Disposition

Adopt the author's preference as a documented experience objective, not a production instruction change or qualified treatment. The older MD.3b results (177/186.75 mean words) and HA.3 (~186) show that the proposed range is already attainable in bounded AGE play. Compact R1 (40.4 mean) demonstrates an extreme, limited interaction example, not a preferred general literary style. Infinite Worlds' longer responses may convey depth, voice and consequential NPC relationships; they can also burden routine actions with excessive exposition and sometimes overrun Player-owned decisions. Whether 150–200 words preserves the valuable parts in AGE remains to be evaluated. No new gameplay, independent inference or human acceptance claimed here. Existing P1/P2, HGM.6/HA.3, VR.5 gates unchanged.

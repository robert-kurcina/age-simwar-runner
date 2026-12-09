# Cross-provider Vanilla Heroic Fantasy — exploratory comparison

Date: 2026-12-09. Companion to [V0-01–03](vanilla-heroic-fantasy-01-03-comparison.md). Research evidence, not GM guidance or an implementation plan.

## Provenance and completion

The author identifies the supplied artifacts as QwenAI, GeminiAI and ClaudeAI outputs, and explicitly stopped Claude after part 1 because of verbosity. The exact model identifiers, versions, effort, sampling settings, personalization, provider system instructions, context isolation and output limits are unknown. Each visible prompt has the same substantive instructions and requests the 02 filename; no filename normalization or repair has been applied. Provider labels are author-reported, not verified backend identities. This is a provider/service configuration contrast, not a controlled model-weight experiment. The earlier three V0 artifacts remain a separately indexed cohort; do not count these as same-model replicates.

| Source | Bytes | SHA-256 | Git blob SHA | Endpoint |
| --- | ---: | --- | --- | --- |
| [Qwen](qwen-heroic-fantasy.md) | 14866 | f8b8f52fbc6ca9feb8104dabac7ec8231f7f268356e9eb0559bcfc40d3460e45 | a6f72add085ec759d02fe678ff01f05957be2c41 | 22 complete exchanges; decision 23 and truncated GM response |
| [Gemini](gemini-heroic_fantasy_ttrpg_session.md) | 40974 | 592c9d4fee21132aae1cd74afcb34b92438881699ad06edd519b163ad6703700 | 2018d4f78ad60f9d380d9bbbe11791dcaf68457c | 24 complete exchanges, final circumstances |
| [Claude](claude-part1.md) | 13304 | a808589ce7a85e7c925568bb0d9f9fedda9fa1c1ba830856b0d4f2086ac96100 | 0873370506ddaf533ab3134fc8a0073f9a0c9f10 | 2 complete exchanges, author stopped; no ending |

Original bytes verified against repository Git blob hashes. Qwen's truncation cause is unknown; it cannot be treated as a failed in-world objective or definitive provider output limit. Claude's conventions assert a full 24-exchange natural ending but the delivered artifact has only two; the author stopped generation, so no claim that Claude could not complete the task, misunderstood the role separation or lacked creativity is supported. No separate inference trace for GM and Player or hidden prompt can be inspected.

## Measurements and comparability

Same whitespace word-count convention as earlier V0 records: exchange dialogue only, excluding role labels, headings, opening, character introduction and separate endpoint summary. Qwen's incomplete 23rd exchange (30 Player / 19 GM words) excluded from complete-exchange means and primary counts. One primary activity per completed exchange: R rescue, L logistics/travel/preparation/care, I inquiry/inspection, N negotiation/mediation including challenge or bargaining, P physical/ritual intervention including combat. Mixed intents are judgment calls, not engine measurements. Qwen's 19 coded L because immediate priority is evacuation, 21 N because the Player addresses armed opposition; Gemini 11 N for challenge before enemy attack, 17 I for consultation while preparing, 24 L for recovery with a significant secondary transformation. No independent coder. Protective intent is not necessarily rescue as primary action. Role labels do not prove independent participants.

| Metric | Earlier V0 cohort | Qwen | Gemini | Claude |
| --- | ---: | ---: | ---: | ---: |
| Complete exchanges | 72 (3 x 24) | 22 | 24 | 2 |
| Player words | 5800 | 659 | 1831 | 366 |
| GM words | 15486 | 1371 | 4035 | 927 |
| Mean Player words | 80.6 | 30.0 | 76.3 | 183.0 |
| Mean GM words | 215.1 | 62.3 | 168.1 | 463.5 |
| R | 11 | 0 | 0 | 0 |
| L | 13 | 6 | 5 | 0 |
| I | 18 | 3 | 6 | 0 |
| N | 13 | 4 | 3 | 2 |
| P | 17 | 9 | 10 | 0 |
| I+N share | 43.1% | 31.8% | 37.5% | 100% (opening only) |
| P+R share | 38.9% | 40.9% | 41.7% | 0% (opening only) |
| Ending observed | 3/3 | no | yes | no |

Compare like with like. Claude's two long opening responses cannot estimate full-Adventure activity, pacing or endpoint quality; compare its first two GM replies (474, 453 words) with Qwen (52, 67), Gemini (210, 186) and V0-01 (179, 131). Claude provides much richer character introduction and distinct voices, but the initial negotiation and transit consume substantial text; stopping was an author decision. The task asked for all dialogue, not short prose. A hypothetical 24 x 463.5 = 11,124 GM words is an extrapolation, not a prediction. Qwen's brevity did not prevent truncation. No token counts, time-to-completion or context-window measurements. Gemini's completed GM mean is ~22% lower than the earlier three-run average; narrative quality is not word count. No statistical population or provider ranking from one trajectory per service.

## Conceptual diversity and motive

Qwen: Kaelen Vance, spell-sword of the Ashen Order with explicit antiquity-recovery vow, starts already on an expedition at Aethelgard. Magical dungeon, acquisition and protection of a contested relic, traps, puzzle, combat, escape and rival syndicate. This is an active pursuit of an extraordinary objective rather than a flood-rescue repair job. The motivation is still prosocial (prevent misuse), and the stated desire to preserve the orb for the Archive is not simple greed. Goal attained locally at 18; secure return is unresolved. Water, river and submerged ruins still recur, so not total thematic separation.

Gemini: Vaelen, ex-beacon keeper burdened by abandoned post and guilt, begins in a tavern with an existing dispute. The coffer, inherited maritime lore, independent Tide-Callers, old profession, storm lantern and personal shame become causally relevant. The global objective remains restorative (prevent release of an ancient danger), but the mode is direct action, escalating opposition, a completed ritual, and voluntarily resumed vocation. Restorative does not imply mundane or unheroic. Prior flood samples do not establish universal model behavior; this full session demonstrates another realizable form.

Claude: Aldra Wenn, ex-standard-bearer, carrying friend's banner and ring, seeks sister Brede to fulfill a delayed oath. Her fear of fast water and unresolved guilt are meaningful vulnerabilities and personal motivations. Skerrow's Ford, disappearances, a shut town, iron nails, unnatural frost and barrow light establish horror-adventure stakes. Brede's disappearance intersects a chosen goal; the Player declines safe delay and seeks company for a night expedition. The first two decisions are negotiation, but purposeful: immediate progress to Brede's farm, no prolonged clue chain established. Name Wenn, watchman Pell, river/ford setting and former martial occupation echo earlier V0 material; no proof of context leakage. The character has no extraordinary personal powers established. No outcome or sustained GM initiative assessable beyond the opening.

Across these three, same instructions allow distinct motives, capabilities and premise. This falsifies the claim that the neutral prompt necessarily generates the Mara Venn flood pattern, not the hypothesis of service/configuration-specific convergence or a common prior. All retain broadly competent martial protagonists, duty/protection themes, ancient magic and water imagery; diversity is substantial but not unlimited. Character-first premise conditioning remains plausible: different character motives and properties correspond to different initial scenarios, yet Character and GM are still jointly simulated, not randomized independently.

## GM behavior and native authority implications

Qwen:
- Fast scene/backdrop transitions: entrance (1–2), trapped mosaic (3–6), river bridge (7–9), puzzle door/stair (10–12), construct/altar (13–19), escape and interception (20–23). Independent faction arrives after success; ward decay, trap despite suggested safe path and ceiling collapse are new actionable changes.
- Memory toll is a concrete irreversible-seeming nonphysical cost, but later impact is untested. Minor bruise/cloak scorch; first puzzle solution accepted without clear grounds; new escape fissure conveniently appears; mostly favorable resolution. Does not establish rigorous skill limits, independent difficulty or fairness. The Player invents some capabilities (e.g., kinetic enhancement, constellation teachings), GM accepts them; AGE would need actual authority rather than simply ratifying them.
- Actionable prompts often close each GM response; they can become a narrow obstacle loop. No need to enforce a question every turn. End truncation is an artifact-level failure, not a judgment on final narrative.

Gemini:
- Most useful complete comparator for dramatic momentum in this set: tavern (1–7), stairs (8–10), bridge battle (11–14), hermitage (15–17), upper spire and beacon (18–22), return/closure (23–24). The GM establishes pursuit after initial victory, another faction with incompatible aims, factions clash offscreen of the protagonist's direct control, and an actual climactic convergence. Player choice to destroy bridge changes later access; enemies swim/climb instead of ceasing to act. The climax exploits existing character properties and resources rather than unconnected rescue or permission chains.
- Native-relevant consequences: shield damage, weapon loss and recovery, lantern sacrificed, bridge destroyed, other opponents injured/killed or driven off, supernatural ward rekindled. Supply and bridge rebuilding are promises, not realized. No need for imposed cruelty or guaranteed personal tragedy.
- Strong favorable adjudication counterevidence: repeated successful complicated maneuvers and relatively minor harm, helper has precisely relevant knowledge and substance, lantern/oil available. At 21 the Player describes a two-handed shield sweep while holding the lantern in another hand; GM accepts both. At 20 remaining oil poured onto brazier while lantern later still lit (residual flame possible, not established contradiction). Final summary calls Vaelen bruised yet uninjured, imprecise distinction. The weapon and other facts are generally carried forward. This supports native physical/ownership feasibility and durable resource accounting where necessary, not more mandatory prompt bookkeeping.
- Actual new identity: Vaelen voluntarily stays as keeper; the final claims of redemption follow that choice and his successful ritual. Human enjoyment not measured. Restorative stakes and aspirational personal transformation can coexist.

Claude:
- Strong compact dramatic premise but long prose: detailed background, weaknesses, distinctive character speech, uncertainty, scene sensory details, emotional subtext. The GM respects Player ownership of the ring, does not force river fear to prevent travel, establishes an independent deadline, and allows the Player to oppose the reeve's proposal. A single refusal of delay leads to a new backdrop and actionable evidence.
- No authored full transcript or final circumstances beyond first two turns. The convention line promising 24 is not evidence of actual completion. The observed volume may explain the author's stopping decision; whether Claude misunderstood the prompt, encountered UI limits, or would have completed in parts is not demonstrated. Do not equate incompleteness with failed GM skill, infer combat or rank long-session continuity.

## Research conclusions and decision boundaries

1. Conceptual variation and dramatic direction are possible without AGE. The recurrent Mara/flood cohort is a bounded observation, not a universal LLM trait. Provider/model configuration deserves its own controlled dimension (RH-01/RH-04); exact metadata and clean context matter.
2. Separate global Adventure purpose from activity and adjudication. Gemini is restorative with much stronger opposition, player-owned transformation and momentum; Qwen is acquisition-oriented but largely convenient. The earlier objective categories remain useful, not a mandate to make every Adventure aspirational. Replacing rescue with treasure or combat alone does not solve adjudication or agency.
3. The primary activity aggregate P+R is similar (~39–42%) for the three earlier full trajectories and the two long cross-provider samples, yet the kinds of intervention differ radically (mechanical rescue/repair versus traps, duels, pursuit, magical confrontations). Primary codes alone are insufficient: annotate direct opposition, significance, independent initiative, realized consequences, motive, and changes of Scene/active question. No target percentages.
4. Distinguish literary quality, dramatic novelty, completion and rules/continuity fidelity. Gemini's comparatively dramatic complete Adventure contains feasibility problems; Claude's literary richness is observed only at opening; Qwen is efficient but incomplete. No provider selection or comparative AGE superiority warranted.
5. Next: if author wants to screen providers, obtain a documented model/version/effort and two or three neutral first-output opening samples per condition; no previous transcripts/evaluation criteria; record context settings, exact prompt, completions/truncations, actual latency if available. Use an identical short opening-only task as a new treatment, not a direct replication of full-session behavior. Compare same-character openings as a separate matched treatment. Complete selected 24-exchange comparators with no conditioning on desired plot, preserve nulls/incomplete runs. For GM adjudication, replay the same actor-visible prefix and intent under each provider or treatment, then conduct already planned separated-role tests. Model/provider contrasts complement rather than replace VR.2–4. Do not change production prompts, runtime, native mechanics, or architectural direction on these samples alone.

## Exchange-level evidence

### Qwen

| Decision | Player words | GM words | Primary code | Observable development |
| ---: | ---: | ---: | --- | --- |
| 1 | 26 | 52 | I | Stasis ward failing; doors unsealed |
| 2 | 25 | 67 | P | Doors opened by kinetic magic |
| 3 | 32 | 62 | I | Pressure plates identified; safe path suggested |
| 4 | 23 | 45 | L | Crossing interrupted by dart |
| 5 | 20 | 55 | P | Dart blocked by magical shield |
| 6 | 31 | 83 | L | Corridor crossed; wraith encountered |
| 7 | 34 | 65 | N | Wraith demands significant memory |
| 8 | 33 | 60 | N | Induction memory surrendered; passage granted |
| 9 | 31 | 56 | L | Bridge crossed; iron puzzle door reached |
| 10 | 33 | 62 | I | Magical trigger fails; mechanical lock identified |
| 11 | 34 | 48 | P | First attempted constellation sequence works |
| 12 | 28 | 81 | L | Construct and orb located |
| 13 | 32 | 59 | N | Construct refuses removal and prepares attack |
| 14 | 27 | 64 | P | Frost delays attack |
| 15 | 35 | 67 | P | Arm disabled; cloak scorched |
| 16 | 39 | 54 | P | Kick grazes shoulder; chest gears exposed |
| 17 | 22 | 59 | P | Gears damaged; construct staggers |
| 18 | 25 | 65 | P | Construct neutralized; orb acquired; chamber destabilized |
| 19 | 29 | 56 | L | Orb secured; original exit blocked; fissure revealed |
| 20 | 30 | 96 | L | Escapes; rival faction intercepts |
| 21 | 36 | 55 | N | Syndicate demands orb and flanks |
| 22 | 34 | 60 | P | Flash disrupts agents |
| 23 | 30 | 19 | Partial; excluded | Response truncated after parry; result unknown |

### Gemini

| Decision | Player words | GM words | Primary code | Observable development |
| ---: | ---: | ---: | --- | --- |
| 1 | 59 | 210 | I | Salvage coercion and dangerous relic disclosed |
| 2 | 95 | 186 | N | Vaelen distracts guards; Vane threatens |
| 3 | 85 | 145 | N | Mara escapes; Vane orders attack |
| 4 | 74 | 138 | P | First guard dropped |
| 5 | 66 | 98 | P | Second guard tripped; Vane attacks |
| 6 | 62 | 167 | P | Vane disarmed and toppled |
| 7 | 89 | 170 | L | Vane threatens pursuit; Mara found |
| 8 | 84 | 217 | I | Coffer origin and supernatural behavior disclosed |
| 9 | 88 | 178 | I | Past fog connection; healer identified; pursuit begins |
| 10 | 57 | 234 | L | Cliff ascent; independent Tide-Callers intercept |
| 11 | 119 | 89 | N | Leader recognizes keeper; enemies attack |
| 12 | 74 | 159 | P | Leader wounded; harpoon embeds in shield; Mara crosses |
| 13 | 60 | 139 | P | Vaelen breaks shaft and flees; bridge damaged by pursuer |
| 14 | 68 | 250 | P | Bridge severed; harbor-watch and Tide-Callers clash; Oona admits party |
| 15 | 72 | 245 | I | Whisper-Heart and past failure explained |
| 16 | 71 | 217 | I | Ritual solution and new risks disclosed |
| 17 | 107 | 167 | I | Bitter-weed supplied; Mara guards Oona; climbers approach |
| 18 | 82 | 177 | L | Ascent; harpy attacks |
| 19 | 56 | 126 | P | Harpy killed; pick lost down stairs; head blow |
| 20 | 86 | 152 | P | Beacon prepared; enemies climb; coffer splits |
| 21 | 58 | 135 | P | One enemy struck; second tackles Vaelen; fog erupts |
| 22 | 53 | 151 | P | Lantern sacrificed; beacon ignited; foes destroyed or driven off |
| 23 | 72 | 186 | L | Fog gone; pick retrieved; allies safe |
| 24 | 94 | 99 | L | Vaelen chooses keeper role; bridge repair/supply promised |

### Claude

| Decision | Player words | GM words | Primary code | Observable development |
| ---: | ---: | ---: | --- | --- |
| 1 | 167 | 474 | N | Peace-binding accepted; reeve reveals Brede's disappearance and wider threat |
| 2 | 199 | 453 | N | Wenn rejects delay; escort granted; crosses feared river; reaches Brede's farm |


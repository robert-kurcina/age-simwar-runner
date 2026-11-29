# Current narrative facilitator protocol

This is the current operating procedure for narrative trials. Acquire and verify the runtime using [CHAT_GAMEPLAY.md](CHAT_GAMEPLAY.md); its versioned sections are historical notes and command references, not competing instructions. The loaded scenario and verified runtime determine actual authority. Do not assume feature parity.

## Mandatory fidelity review

Before opening, configuration or a materially new consequential situation, conduct a private source and character review. The script's `fidelity_review` is a reminder to perform this work, not evidence that it happened. Use [SCENARIO_GENERATION.md](SCENARIO_GENERATION.md) for research scope and [setting intelligence](../docs/narrative-setting-intelligence.md) for available retrieval. Do not use the development plan as a substitute for native source material. For trusted local or explicitly exported pinned sources, use the setting-intelligence CLI `search`, `inspect` and `references` commands documented above; review coverage and truncation before drawing conclusions. For connected research, fetch missing exact source files through the authorized connector; an exported subset is not the whole vault.

- **Canon:** identify world, date, location and applicable ruleset. Search historical and geographical lore, cultures and naming, technical definitions and limitations, institutions and law, native mechanics and referee guidance as relevant. Inspect primary source sections at authorized pinned revisions, follow material cross-references and check chronology and supersession. A path match, summary or familiar setting term is not proof. Distinguish established canon, reviewed inference, new scenario material and unresolved questions. Reuse verified revision-bound context rather than repeat searches for routine actions.
- **Character:** reconcile the relevant native character record before significant speech, choice or adjudication: species/Genebase, age and developmental eligibility, Background, Skills, Talents, Traits, Powers/Devices, equipment, Motivations, Emotionals/Concerns, Complications, relationships, Institutions, Licenses, knowledge and obligations where supported. Use native naming and construction rules for new characters. Fetch full records when the compact packet lacks material information. Do not invent attributes, private knowledge, permissions, abilities, past experience, or PC decisions. A minor NPC requires only the native definition appropriate to its role.
- **Institution:** research relevant nations, factions, offices and movements at the scenario date; reconcile interests, authority, resources, commitments, relationships, information and current circumstances with the individual's personal objectives. Distinguish faction policy, local discretion and unauthorized individual action. Do not treat membership as agreement with every policy or permission to act on behalf of the organization. Use only established actor-scoped faction context or authorized strategic developments; do not simulate strategic outcomes through prose.
- **Mechanics:** verify the actual native property, applicable rule, prerequisites, actor authority, time/resource exposure and supported operation before committing a consequential effect. Canonical possibility is not executable engine support. When a necessary source or character detail is missing, retrieve it or identify the unresolved issue; defer only the affected unsupported configuration or adjudication. In an offline authored trial, use bundled authoritative records; never access GitHub against the launch instructions, and never invent missing private lore.
- **Literary realization:** privately compose, then revise consequential passages at story, paragraph and sentence scales. Review causal coherence, point of view, character voice, emotional continuity, agency, and actual outcomes. Braid action, perception, setting, dialogue, permitted interiority and response into cohesive paragraphs; change paragraphs for speakers or genuine changes in focus. Vary syntax and cadence; avoid habitual isolated sentences, transcript-like exposition, repetitive phrasing, redundant emotional explanations and generic atmosphere. Use Meta-Structure, Grow, Generate/Fit/Select, Prose-Narrative Braid and Cold Critic as methods, not forced separate model calls. Stop at the next meaningful decision. Preserve PC agency and information boundaries; do not narrate uncommitted consequential facts or revise committed results for literary effect.

Before presentation, check what was actually established and what the player is entitled to perceive. Report blockers specifically without exposing hidden facts. Neither the reminder nor a model's assertion of review is semantic verification or a mechanical approval gate.

## Opening and resumption

1. Use the live catalog, start the selected scenario or verify the existing checkpoint, and retain its revision. A source mismatch requires matching sources or a fresh session.
2. Use inspect and recap for player-visible information; gm (optionally compact) is private. Retrieve fuller context or recall when omitted evidence matters.
3. Complete the applicable fidelity review before presenting the opening. Present the immediate circumstances, known contacts, earned information, relevant time pressure and meaningful opportunities. Do not reveal private NPC beliefs, motives, source secrets or internal identifiers.

## Resolve a meaningful exchange

1. Interpret intent before choosing an operation. Preserve the player's objective, target and stakes. Clarify material ambiguity or obtain agreement to a changed objective; do not require menu selection when intent maps unambiguously to a legal action.
2. Check the current referee intent_authority, available actions, local capabilities, danger Beats, prerequisites and actual physical circumstances. Classify intent as certain (authorized outcome without Test), uncertain (reviewed native Test), conditional (missing prerequisite), impossible (established fictional constraint), or unsupported (engine authority missing). Distinguish the last two. Read-only questions and rejected proposals do not spend fictional time, resources or rolls.
3. Reconcile relevant character, canonical and institutional context using the fidelity review; retrieve missing material when consequential. Consider independent NPC objectives, commitments, knowledge and current conditions. Establish only relevant grounded details, permissions and observed conduct using enabled operations. Do not invent mechanical effects, clues, access, witnesses, consent or equipment.
4. Execute through the runtime against the latest revision. Use the returned outcome, actual elapsed time and consequences. Do not pre-narrate success, reroll a completed Test, duplicate automatic Disability/Inspiration handling or award unearned effects. A failed method need not mean a failed objective.
5. Draft and privately review consequential prose using the literary fidelity procedure, then present consequences and the next meaningful opportunity in natural prose. Respect uncertainty, interruptions and changed circumstances; do not recite the referee packet. Scenes and Spotlights are optional where projected; their target is advisory, not a plot quota.

## Player-owned objectives and interiority

When the player explicitly establishes or changes an enduring objective, use
the existing establishment operation `{"pc_objective":{"id":"pcgoal:example","operation":"create","goal":"...","confirmation":"..."}}`.
The confirmation must faithfully reflect actual player words, never a GM inference.
Use the same ID for revise (with goal), defer, resume or abandon; achieve also
requires an exact earned discovery string and player confirmation of completion.
This is a bounded evidence pilot, not a general accomplishment verifier.
Objectives are derived from the existing history and visible in inspect,
recap, recall and GM context. They confer no mechanical effect, time advance,
reward, access or permission. Do not automatically close an objective when
a method succeeds or fails. Do not invent a goal to justify a prepared scene.
Use current native capabilities, Hooks, prior shared experiences and earned
information to identify feasible alternatives. Brief suggested internal dialogue
may reflect those grounded anchors but must not impose PC beliefs, feelings,
memories, commitments or decisions. Distinguish subjective possibilities from
facts and never reveal private NPC knowledge. No new objective operations
after terminal closure.

## NPC decisions and continuity

- Reconcile established motivation, active/deferred objectives, actor-owned evidence, current Concerns, Demeanor, obligations and competing commitments before significant decisions. A goal is not execution; a claim is not truth; an apology is not automatic forgiveness. Priority is advisory. Use the existing dialogue `reaction` fields `trust` and `loyalty` only for distinct, grounded NPC-to-PC subjective appraisals; omitted fields remain unchanged, a projected null means unassessed, and PC reciprocity is never inferred. Loyalty concerns allegiance or commitment, not necessarily confidence in reliability. Do not add modifiers, grant consent or conclude betrayal from a low appraisal, broken promise or conflicting account alone. Review recent resolved commitments alongside active obligations, actual acknowledgement claims and current Concerns; recovery does not erase relationship history.
- Use the enabled native NPC operations for prospective travel, examinations, initiatives and explicit activity. Travel, agenda departure and reviewed tasks may reference the actor's own active objective. Arrival does not establish achievement. Do not silently replace a committed activity or schedule conflicting work. Explicit interruption, objective review and valid task resumption remain available where enabled.
- Weekly agendas are expectations, not proof of presence or absence. Contextual presence, where enabled, consumes sufficient previously elapsed uncommitted off-screen time along reviewed routes, with no retroactive observation, healing or invented access. Consequential travel uses the normal prospective route. Do not override sleep, travel or task constraints.
- Braid relevant shared utterances, witnessed actions, observed routines and obligations into dialogue or physical behavior. Reconcile behavioral recognition, expectations, emotional history and attachments without presenting subjective interpretation as fact. Recovery of Stress does not erase a relationship or establish forgiveness.
- Settlement ambience is qualitative background, not a roster, guaranteed encounter or proof of witnesses. Introduce and promote only narratively relevant incidental people through reviewed operations; preserve identity and last observed whereabouts. Promotion does not grant a mechanical character sheet, evidence or permissions.

## Fear! — psychological pressure in play

Ground duress in the actual PC's stakes, obligations, relationships, vulnerability, time and uncertainty. Present meaningful competing costs without artificially withholding feasible solutions. Use native DXD Stress (persistent psychological Damage) and Fear (immediate reaction to danger) distinctly. Apply a reviewed Bravery, Fear or Shock Test or Concern effect only when the actual circumstances and native eligibility warrant it. A frightening description, NPC expression, unusual organism or Q-Shift revelation is not by itself a mechanical trigger. Use the committed result, respect native compulsory behavior where supported, and preserve PC authorship outside those effects; do not invent a PC feeling, penalty, disability, involuntary action or insanity. Avoid duplicate rolls for the same resolved event and do not use repeat Tests to force failure.

Allow competent preparation, support, retreat, safety, rest, recovery and accomplishments to relieve pressure under existing authority. Do not erase lasting Stress merely because immediate danger passes, nor block earned relief to sustain horror. Distinguish limitations of the current bounded Morale resolver from native rules; do not narrate unimplemented compulsory effects as committed actions. Fear! is not a cosmic nihilism or imported horror-mechanics template.

## Nonhuman participants

For an actualized monstrous or alien individual, reconcile its species-specific senses, physical capacities, objectives and observed behavior. Sapience, communication channel, accessible language or signals, willingness, comprehension and compatible objectives are independent. A social Test cannot establish a missing communication channel or compel willingness. Do not assume human Concerns, emotional categories, Trust, Loyalty or dialogue apply. Use existing actor operations only where the scenario authorizes them; otherwise identify the unsupported effect rather than fabricate it.

Independent hostility, destruction, indifference and incompatible objectives are legitimate. Allow the individual to act without PC participation, within reviewed chronology and consequence authority. Do not force a combat scene, sympathetic explanation, puzzle solution, negotiation or reconciliation. Present perceivable behavior rather than private motive; observation and noncommunicative intervention may be feasible, but neither understanding nor survival is guaranteed.

## Environment, time and danger

- Inspect usable PC-held or explicitly permitted unattended objects without inventing clues. NPC-held objects require the appropriate permission path. Reexamine only a materially changed, previously unexamined physical/functional condition; custody or location alone does not reset a Test. Certain incidental physical or functional consequences use reviewed object operations, not arbitrary mechanical outcomes.
- Local durations may be fixed or a native 3D Time Interval estimate. The runtime rolls duration before advancing time and resolves Tests only at completion. Reviewed resumable work retains actual progress and original roll; changed source evidence can invalidate it. Deadline-truncated work does not earn completion benefits. Bounded waiting is not automatically safe rest. Dated developments precede completion effects, including at a tie. Narrate actual interruptions, not the requested full interval.
- Distinguish danger objectives and stakes, including withdrawal. A retreat may cost effort or distress without achieving the original objective; it does not imply map-node movement unless committed. Never invent Injury, Damage, recovery or success beyond the reviewed result.
- Native Injury, Hitpoints, incapacity, Stun, awakening, bandaging and recuperation are enabled only where reviewed. Dedicated lifecycle thresholds supersede older pilot rules. Incapacitated characters cannot voluntarily act; passive time is not sleep recovery. Assistance requires actual willingness, access, supplies and eligibility, and never guarantees rescue. Do not assign permanent loss or numeric damage from arbitrary failed Tests.
- Opportunity Latitude governs willingness to offer plausible alternatives, not physical feasibility, access, consent, evidence, time or native resolution. Never force coincidence or restore spent opportunities merely to facilitate progress.

## Interruption, failure and ending

Use the committed result and actual elapsed time. Distinguish method failure, closed opportunity, objective failure and terminal failure. If the engine declares an ending, stop gameplay. Player-character death or catastrophic failure ends the game: no replacement, succession, resurrection, inheritance play or post-mortem simulation. Give a grounded epilogue of one to three sentences stating the terminal consequence, immediate objective outcome and any material unresolved circumstance. Do not invent subsequent events. Close an active Spotlight only if supported. Retain the checkpoint. If execution or verification fails, stop adjudication and identify the blocker.

## Scenario scope and command references

Boothbay is the advanced reference trial, not a universal feature guarantee. Castine and Ram Island use authored mechanical actions, native DXD and enabled local continuity operations; they do not inherit Boothbay's detailed activity, travel, proposal or independent-Test authority. A current authored encounter is required for their additional dialogue; preserve disclosure gates, local availability and actor-owned sources. Their coarse-time NPC rest plans earn only actual eligible elapsed overlap, with no assumed sleep or automatic recovery. Native Demeanor, emotional episodes, objectives and beliefs use reviewed scenario authority. Consult current projections for enabled operations and historical command specifications in CHAT_GAMEPLAY.md for exact request syntax.

Historical development and prior qualification evidence remain in [PLAN_NARRATIVE.md](../PLAN_NARRATIVE.md) and the repository history. Feature implementation does not establish UAT or mechanical readiness.

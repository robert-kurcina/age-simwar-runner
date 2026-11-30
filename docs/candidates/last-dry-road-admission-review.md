# The Last Dry Road — Phase II.2d source and playable-admission gate

Status: **BLOCKED for playable admission**, review in progress; not registered. Initially reviewed against `draft-10`; current candidate `draft-12` (2026-11-30). This document is a *review ledger*, not author approval, a canonical source export, or a claim that the listed issues have been resolved.

## Scope and authority

- Candidate: `docs/candidates/last-dry-road-configuration.json`; alternative PC overlay: `docs/candidates/last-dry-road-relief.json`; native fixtures: `docs/candidates/last-dry-road-characters.json`.
- Fictional Maine-region settlement, dated 1927-10-24. No assertion of a documented historical station or October 24 tide event. Preserve scientific naturalism; do not infer a Q-Gate, a new species mechanism, a hidden antagonist, or supernatural causation from the visible mat or forager.
- Read the *actual* pinned DXD/Fear! primary sections and period sources before closing each claim. Prior development notes cite Book IV `SL_8710` / `SL_8808` and Book VII `SL_6258` / `SL_6892`; those identifiers are **leads, not independently reviewed evidence in this increment**. Check current source-owner identity and exact revision before admitting. The `meta-dxd` control plane is not a substitute for the actual DXD game-rule corpus.
- Provenance classifications must distinguish: **native canonical rule**, **historical/technical evidence**, **plausible inference**, **explicitly authored scenario fiction**, and **unresolved interpretation**. A scripted test proves only the behavior asserted in that test.

## Material review gates

| ID | Present candidate behavior | Required disposition before admission |
|---|---|---|
| R1 — Occupational legality | Walter has `Craft > Pump maintenance` 3 and `Labor > Station maintenance` 2; Ruth has `Medic > First aid` 2, `Persuade` 2, `Discipline` 2, `Leadership` 2. NPCs have native-profile entries. | Verify native Skill paths, specialization permission, costs, age/trade/professional eligibility, starting resources and applicable modifiers for **both PCs and consequential NPCs**. Correct only demonstrably illegal fields; do not invent occupation-specific top-level Skills. |
| R2 — Interaction | Default PRE + Persuade; draft-12 restores contextual PRE + Discipline for reassurance through demonstrated composure. | Author confirms native affordances are contextual, not fixed pairings. Confirm ordinary versus opposed routing separately. Neither combination compels consent or grants authority over Edith. |
| R3 — Stress and temporary floor | Mercer may offer accepted Leadership support; quiet safe rest is voluntary. The candidate uses a provisional duration-index interpretation and temporary `minStress` floor relief. | Verify source language for Index Minutes and temporary-floor onset, end, stacking and recovery. Until author rule decision, keep the special treatment candidate-only and avoid presentation as general DXD doctrine. Distinguish emotional relief from Morale/Rally. |
| R4 — Engineering and chronology | A dry-side screen obstruction, portable tools, station foreperson authority, 45-minute clearance, and an 08:00–16:00 event clock support the premise. | Select a plausible 1927 drainage installation and mechanically possible obstruction/removal method. Review worker safety, elevation, water behavior, tool access, and why screen clearing would restore **drainage rather than necessarily a pump**. The timetable is fictional; do not claim real tide prediction or precise measured flow without sources. |
| R5 — Independent actors and information | Edith can independently reach the refuge on a supported high route; departure and arrival require separate observed state. Her daughter is not an instantiated actor. | No automatic daughter movement, rescue, injury or death; no omniscient confirmation that an entire household is safe. Edith's statements about her daughter are her perspective. Either explicitly scope the daughter's whereabouts outside the modeled outcomes or add the minimum actor/observation needed **only if actual gameplay requires** a daughter outcome. |
| R6 — NPC agency and PC scope | Mercer can assign station work but cannot command residents; Ruth has supplies and limited access, not Walter's repair authority. | Verify distinct initial actor authority, actual conversation and consent, commitments, movement and observation in each branch. An agreed plan, belongings prepared, independent departure and confirmed refuge arrival are four different state facts. |
| R7 — Fear! fidelity | A wet mat and an animal foraging on prey are observable, not evidence of attack or a supernatural cause. Optional Shock is based on a concrete disturbance. | Keep threat escalation grounded in witnessed causal evidence, avoid mandatory Fear, invented monstrosity or misleading mysteries. Source-review the particular Fear!/DXD Shock trigger and any biological claim before admitting it as canonical. |
| R8 — Terminal and practical branches | `depart` terminates at the high road; obstruction resolution and evacuation can diverge. | Run complete, exact-seed state histories for repair, evacuation/assistance, and changed or refused method (including a non-menu proposal). Validate real clock/route consequences, consistent terminal closure, no post-death continuation, no unauthorized rescue, and deterministic replay. |
| R9 — Publication and admission | Files are authored fixtures, not a playable catalog entry. | Review whether any source excerpt, private vault bytes or character records would leak into distributable artifacts. Author must approve **this exact version** and any unresolved native-rule interpretation. Only then separately register for play. CI or this ledger alone cannot give approval. |

## Minimum evidence to close

1. Record repository, full commit SHA, path and exact primary section for each material native-rule or Fear! claim. For period engineering, provide dated and appropriate historical technical sources; label remaining simplifications authored.
2. Run native character/Skill-cost legality for both variants and principal NPCs; enumerate any residual exceptions rather than silently allowing them.
3. Review a real dialogue transcript and committed state for consent, independent NPC action and the unmodeled daughter. Keep player perceptions distinct from NPC private intentions.
4. Exercise three **complete** contrasting trajectories with fixed seeds, scenario snapshots and replay assertions. Component-only tests are insufficient.
5. Show the author the exact candidate versions, remaining authored assumptions, source interpretations, test results and limitations. Record explicit approval or rejection. **Do not mark playable merely because a pull request is merged.**

## Narrow next implementation step

First verify R1–R4 against their actual primary sources and period evidence; choose the smallest correction (especially the `Discipline` approach if unsupported). Then execute R5–R8 complete trajectory rehearsals. This gate deliberately adds **no** resolver, data schema, scenario registration, public source bundle, UX work, or generalized new system.

## Primary DXD review — 2026-11-30

Source owner: `robert-kurcina/vault-sarnalen` commit `009cb52ab896097b4eeaa33408426b1e85db91bb`. Paths below are relative to `book-rewrite/02_Master_Manuscript_Entries/`. Reviewed actual primary text, not just keyword search. No source excerpts redistributed.

| Primary section | Finding and disposition |
|---|---|
| Book IV `04_Character_Options.md`, detailed Discipline X (line 7533), Persuade X (8675), Leadership X (8247) | Discipline bonus concerns self-control; Persuade is applicable to reasoned attempts to convince. Leadership supports common goals and Rally. Preserve calm free-form reassurance, but use Persuade for the actual agreement. Neither skill compels consent. |
| Book II `02_DXD_Core_Rules.md`, SL_844 Social Tests, SL_850 Attribute Checks | PRE is appropriate for interpersonal influence. Manipulation invokes an opposed Social Test; ordinary consensual coordination is not automatically manipulation. Review the existing ordinary Interaction TN7 source separately; do not generalize TN7 to opposed influence. |
| Book IV detailed Craft (7363), Labor (8179), Medic (8399) | Extensible Craft tradecrafts, Labor fields and Medic types are expressly permitted. Pump maintenance as a craft and first aid as a Medic type are plausible authored specializations. Labor is nontechnical: station maintenance must mean routine nontechnical station work, not machinery diagnosis. Full costs and eligibility remain open. |
| Book IV SL_8710, SL_8808; Book VII `07_Adventuring_Rules.md`, SL_6258 | Welcomed, appropriate Ameliorative activity with attention for at least one minute supports 1D minStress reduction and Stress relief by Index Minutes. Leadership and Discipline are listed Ameliorative. Duration of floor relief is not explicit. |
| Book II SL_1052 and Clamping and Presentation (2041) | Universal nearest-scalar rounding is explicit, but standard Time is indexed in seconds (10 minutes = +18). The pilot's minutes-as-scalar convention (10 minutes = 0, 20 = 3) is not established by that Time rule; requires explicit author interpretation of Index Minutes. Do not silently change or generalize. |
| Book VII Assuaging Stress (3452), Rallying (3450), Shock Test (4988) | Voluntary self-regulation is supported; GM may award contextual +1/+2 DM. Rally is distinct. Unexpected behavior can qualify for Shock, with significance adjudicated in context. No automatic Fear for unfamiliar fauna. |

Remaining: complete profile cost and eligibility review, exact ordinary Interaction authority, Fear! source and period engineering verification, author recovery interpretation, publication review and complete terminal rehearsals. This correction does not admit the scenario or change runtime recovery rules.

## Profile affordability and engineering review — 2026-11-30

Native source: vault-sarnalen revision `009cb52ab896097b4eeaa33408426b1e85db91bb`, Book III SL_SKILL_SOURCES_CHARACTER_CREATION, SL_AGE_SKILLPOINTS, SL_2048, SL_2052; Book IV detailed Skill and disability entries. Linear purchase audit of the listed positive Skills only (not a complete chargen reconstruction):

| Profile | Age | Age pool | Listed cost | Unallocated |
|---|---:|---:|---:|---:|
| Walter | 34 | 26 | 19 | 7 |
| Ruth | 30 | 25 | 22 | 3 |
| Mercer | 45 | 29 | 15 | 14 |
| Arthur | 24 | 24 | 7 | 17 |
| Edith | 38 | 27 | 9 | 18 |

Costs use Craft 2, Labor 1, Reasoning 4, Discipline 3, Medic 3, Persuade 2, Leadership 3. No disability credits, PML, or rank bonuses needed; no level exceeds 3. Do not interpret the remaining pool as awarded spendable runtime currency. Record professional/background/ordinary-life sources and check derived KNO/INT DM limits before declaring full legality. Craft 3 also requires a Goods/quality selection review. Book III's standard local heroic age budget is a conservative comparison, not a claim of an independently established Fear! generation package.

Detailed Book IV Bond (5976) requires a named person and Respect/Friendship/Romance type; Emotional (6094) requires a specified topic category and named subject; Selfless (6550) requires a named Assembly or Belief. Ruth's Residents target is not established as either. Do not invent an assembly simply to preserve a trait, apply damage-transfer mechanics, or grant disability credits. Author review/candidate correction required; changing the trait may change intrinsic minStress and requires regression review. Keep ordinary compassion distinct from a mechanical disability.

Historical screening: contemporary American drainage pumping is supported by the 1921 report [Land-drainage methods in America](https://paperspast.natlib.govt.nz/parliamentary/AJHR1921-I-II.2.1.4.9/1); the [Historic New Orleans Collection](https://hnoc.org/publishing/first-draft/pumps-built-and-sank-city-new-orleans) documents pre-1927 drainage pumps and debris-handling designs. These establish era plausibility, not the specific fictional Maine installation or safe hand clearance. Adopt only a bounded authored premise for review: a screened drainage intake accessible from an elevated dry maintenance platform, functioning pumping plant conditional on adequate inflow, obstruction removable without entering water or contacting moving machinery. Mercer authorizes only that bounded work; if access or safety fails, stop and reconsider. Exact equipment, clearance duration, flood clock and drainage capacity remain authored abstractions, not historical predictions. No actual operational safety certification or assertion that clearing any screen necessarily restores drainage. Further targeted rack/clearance evidence required before R4 closes.

R1 affordability established; full legality remains open. R4 era plausibility established; exact installation review remains open. No changes to runtime or candidate profile data in this audit.

## Author clarification — contextual DXD affordances (2026-11-30)

The earlier draft-11 restriction of reassurance to Persuade was an overreading of the detailed Skill descriptions. The author explicitly confirms that Attributes, Skills and Traits are contextual affordances selected by the GM; habitual combinations may vary between Spotlights, Scenes, Sessions and campaigns. Draft-12 restores the existing reviewed Discipline proposal where the method is composure, retaining Persuade for reasoned argument. Earlier source findings remain historical evidence, not a binding Skill-pairing rule. Explicit native constraints, actor agency, actual capabilities, committed outcomes and runtime support remain authoritative. No universal pairing table or new resolver is authorized. Phase III should exercise contextually distinct combinations, including rejected implausible methods and consistent replay, without treating the examples as exclusive mappings.

## Author-approved profile disposition — 2026-11-30

Draft-13 removes Ruth's unsupported mechanical Selfless toward unspecified residents, preserving her relief objective, compassion, Emotional trait and player-directed commitments. Expected intrinsic minStress is one, not two. No disability credits or invented assembly. Familial Bonds are accepted as contextual authored relationships without inventing extra history; other existing Traits retained. This is a bounded profile correction, not exhaustive character creation or approval of every native Trait effect. Remaining review: Fear! source fidelity, recovery interpretation, installation assumptions, publication and complete terminal rehearsals; explicit playable admission remains separate.

## Consolidated Fear! and terminal review — draft-14

Pinned Fear! source: vault-fear commit `60fb6ebae4448d212146209cd218d948ce9368ac`, Book I `01_Setting_and_Cosmology.md` (generation baseline and scientific naturalism), Book X `10_GM_Libraries_and_Appendices.md` (GM guidance, Glass Kelp and Ravelhound), and `00_vault/provenance/boothbay-bestiary.md`. Actual sections reviewed. Their developed organism profiles are provisional, and regional occurrence is not universal. The authored wet colony's connected local response and independent foraging animal are defensible; no combat statistics, proposed extension Traits, guaranteed deterrence, remote coordination or new power are required. Standalone named scenario Frame baseline, no Boothbay continuity transfer. Exact origin and transfer remain unknown; no gate event is needed. Public runner retains authored abstractions and source references, not private source excerpts. This is not authorization to export private source material.

Draft-14 freezes the bounded review inputs and clarifies the dry-side engineering premise. No new mechanical subsystem. Three terminal rehearsals extend existing component tests: successful repair preserves road; Ruth's accepted practical assistance and independently confirmed Edith arrival coexist with road closure; non-menu survey plus rejected remote intent leads to withdrawal with road closed and neither repair nor confirmed arrival. Each checks terminal projection, rejection of further play without mutation, and exact replay. Seed search remains bounded where a particular successful Test is necessary; scripted paths are not actual LLM play. CI pending. The provisional recovery pilot is unchanged and still needs author disposition (Index Minutes and temporary floor); explicit playable admission has not been granted. Full historical installation certification and complete chargen reconstruction are not claimed or required for this bounded fictional review; do not infer undisclosed capabilities.

## Draft-15 dramatic enrichment review

Author-approved creative direction: independent adult Alice Shaw, 19, at refuge on opening; new authored NPC/profile and optional actual encounter, separate travel and confirmation. No inherited knowledge or automatic reunion. Scheduled 10:00 exposure of existing colonial wet growth at sheltered outer margin; not pump-dependent, not rapid growth or new Shift, no invented toxicity, casualties or regional collapse. Local observation and acknowledged report to Mercer, no automatic institutional action. Existing repair and route clock remain intact; tests compare scope, independent travel and replay. This implements one bounded spectacular revelation and participation through observation/reporting, not a catastrophic event that the player can cause or avert; further mechanism and consequence work remains. Source and author admission, recovery interpretation and CI pending.

## Draft-16 CI correction

#432 merged with Tests 46526036435 and bundle 46526036488 failed. All 13 reported unit errors originated at initialization: Alice's Service Affinity KNO (7) was below INT (8). Correct Affinity to INT in fixture and runtime binding, retain other Attributes and native validation; add direct derivation and bound-fixture consistency regression. No other character capabilities or event outcomes altered. CI pending, no playable admission.

## Draft-17 participatory coastal episode

Glass Kelp Book X at vault-fear revision 60fb6ebae4448d212146209cd218d948ce9368ac supports attached wet colonies, fragment survival constraints and loss of coordination on separation. Local retaining gear, partial detachment, water timing and drift are new authored fiction, not canonical species powers or historical engineering certification. One timed release clock after 10:30 strain, excluded by securing or earlier player release, and one delayed landing obstruction clock. Dry-side assigned worker intervention uses existing native Craft; relief overlay excludes gear operations. Preparation of alternate receiving point does not assert delivery or rescue. No new route geometry or casualty. Regression compares prevention, intentional early release, natural release, scoped observation, terminal replay. Existing drain/road unchanged. CI and admission pending.

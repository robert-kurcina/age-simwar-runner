# Current DXD property compatibility — P8B (2026-12-02)

## Scope

Opt-in `property_rules: "human-2026-12-02"` in an authored body profile selects the revised bounded humanoid property derivation and Human activity limits. Use this selection for new or explicitly requalified Human scenarios. The legacy and human-2026-11-30 selections retain their arithmetic and state shape. No existing scenario, saved game, source digest, or active qualification queue is migrated by this increment.

Sources inspected: meta-dxd Book III (blob 73f114511dbd51e2cc426b777d80e51e48a71c2d) and vault-sarnalen Book III (blob e2430f98aad77645fe12c90ddca77cdade3706a3); approved movement changes in meta-dxd #186 and vault-sarnalen #249, including the author's Sprint correction. The dxd-chargen synchronization is #43 and #44.

## Native behavior

- Stature/20 + 5 for Walk; Jog = Walk + 3; Run = Jog + 3 + adjMOV/2, minimum Jog + 1, truncating each result. Sprint increases recorded Run/MOV, once. Existing resolved proficiency maps supply its level; a duplicate Skill/Trait representation is not an additional grant.
- Optional signed integer body fields `mov_adjustment` and `somaform_move` represent already reviewed offsets; no inferred Species adjustment. The latter applies uniformly, and the former applies to Run. Reduce lower gaits if necessary to preserve Walk < Jog < Run. No change to sustained travel.
- Current Human Gasp Limit is the whole R10 Scalar of FOR - 12, minimum one Combat Turn. The older 2026-11-30 calculation incorrectly subtracts 12 after Scalar conversion; retain it for replay, not new qualifications.
- Current Human Sleep Limit uses 6 + R10 Scalar(v-Infatigible Level) + FOR DM, less the Degrees of Stress and Weariness. Both PC and NPC activity clocks receive the resolved level at initialization. Runtime Trait changes are not introduced.
- Reject actual Skill/Trait Levels above 9 in the new property selection's resolved proficiency maps. Do not cap attributes, equipment ratings, capacities, or combined DMs. Existing lower individual Trait Limits still require source review.

## Boundaries

The runtime still supports a bounded curated humanoid character record, not full Denizen, equipment or character creation. Gasp is the ordinary untrained reference; contextual breath-holding training and nonhuman respiratory physiology remain adjudicated under the source rules. Explicit Regeneration and v-Regenerate recovery cases require native capability/recovery review, not an automatic shared Concern-rate bonus. Amorphous, Poison, Blast, Frag and other newly clarified effects remain source-reviewed adjudication unless a supported operation exists. Do not use the compatibility work as evidence of a complete native combat, poison, or regeneration simulator.

Tests added for gait ordering, offsets, Sprint, Level 9, Gasp values, Infatigible and existing activity initialization. Full integrated execution and replay qualification are pending CI; historical checkpoint preservation is an intended property, not independently certified by this patch. No changes to the Narrative or Strategic development sequence.

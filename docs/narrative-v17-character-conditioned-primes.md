# Character-conditioned Semantic Primes and Hooks & Cues — SP-D/SP-DH

Author direction: use existing DXD character values as expression-cluster sources and combine priming with earned Hooks & Cues rewards. Do not add a second psychology system, reward multiplier, compulsory conflict or automatic Hook assignment. The prior generic SP1 deck and frozen packets remain unchanged.

## Source alignment

Core Book III Assign Desires (blob dc376bea57fa82faf60352fc0584848924157b9d, anchor DXD_ASSIGN_DESIRES) defines eight optional motivational categories. A recorded Desire is a Hook/Cue, not a Trait or Resource; it may be fulfilled, abandoned or changed. Book IV Demeanor Effects (6c330ae92e46e2bf6b9ceb0d2ebddf1afd8bfd64, SL_4730_demeanor_effects) defines thirteen directional values; effective Demeanor can differ from baseline because of actual Emotional Commitment. Book VIII Secrets & Lures (bbdc4869ff68abd035d1c62cfa40df99d05d60d8, DXD_SECRETS_AND_LURES) defines six optional circumstance categories, known actors, existing resolution and Emphasis awards. Book II (e394978d1d488586fce99707b78c9c3b3a3b9356, DXD_DESIRE_HOOKS, SL_918_emotional_commitment, SL_978_leverage_kompromat) distinguishes ordinary Cue benefit, adverse Emphasis, Commitment and Leverage. Do not make every character possess every optional property. Do not turn a Desire or Demeanor into a compulsory act.

## Pilot deck and boundary

character_primes.py supplies 54 clusters (two per value: 13 Demeanor, 8 Desire, 6 Secret/Lure), plus two clusters for the actual reviewed PC professional_accountability Hook. This is a small reviewable tranche, not the previously proposed 270-cluster expansion. Preserve generic semantic-v1 deck and draw addresses.

Trusted facilitator selects one address prospectively, using a verified checkpoint and current scene/actor eligibility. Use actual effective native NPC-to-PC Demeanor only where the scenario explicitly enables Demeanor. Unknown/disabled Demeanor is not Neutral. No reciprocal or arbitrary NPC-to-NPC inference. Local available NPC only. Existing Seal economic profile has no enabled native Demeanor; Boothbay profile exercises it. Reviewed PC Hook requires actual registered character fact, existing ad hoc scope and required flags; only professional_accountability has an expression cluster in this pilot. That is a prompt stimulus, not proof of consent or applicability to a particular Test.

Optional Desire and Secret/Lure values require a facilitator-reviewed existing character record reference. The reference is not a native ledger lookup or proof of the asserted value; facilitator must confirm actual assignment, relevance, actor knowledge and unresolved status. No guessed categories based on prose, automatic assignments or invented Secret. Native authoritative structured assignment/fulfillment ledger for all these axes is not established by this work. For missing or unverified records skip the conditioned draw, use predeclared ordinary/generic fallback, not a fictitious assignment. Record review and selection privately; do not forward source_ref, other clusters, ordinal, seed, private control metadata or actual hidden facts to the model. This is a trusted GM-only creative contribution; do not deliver it to player/independent NPC prompts indiscriminately. GM must maintain each actor's knowledge and avoid literal disclosure. This is an application boundary, not a security sandbox.

Deterministic per seed/axis/actor/target/value permutation, zero-based ordinal 0 or 1, explicit exhaustion. Host retains exact verified checkpoint, address and prompt digest before transport/retry; selection can change if the character's effective value changes, so a retry must use the same snapshot and address. No additional mutable checkpoint state, automatic cadence or separate inference. Existing event delivery can be combined in a later labeled treatment. Default path is unchanged; generic and conditioned draw cannot both be supplied in one exchange.

```python
result = creative_exchange.dispatch(
    checkpoint, baseline_messages, send,
    character_prime={"seed": 42, "axis": "hook", "actor": "pc",
                     "value": "professional_accountability", "ordinal": 0},
    hook_review=True,
)
```

For native directional Demeanor provide axis="demeanor", actor="vane", target="pc" and no caller-supplied value. For a verified existing Desire or Secret/Lure provide axis="desire" or "secret_lure", canonical value and private source_ref, no target. Optional hook_review=True adds a concise review instruction; SP-D alone has no extra review instruction. Player agency remains explicit: offer a relevant opportunity, never choose or narrate a PC's voluntary action. NPC independent actions may create situations that afford PC Hooks but do not award PC XP by themselves.

## Reward connection

No new award path. Prime delivery mutates no state and grants nothing. Existing reviewed Hook/Cue must be applicable and player-selected; execute native adjudication with actual evidence and choice. Ordinary favorable Cue DM +1 is not Emphasis XP. Voluntary adverse Emphasis uses existing adjusted TN +1/+2/+3 or greater tiers 5/10/20 XP and same-Scene occurrence restrictions. Separate qualifying Drama review after actual resolution, respecting capacity, existing award and expenditure, actual Spotlight and Scene. Existing rules for resolution of Secrets & Lures and other earned XP remain; do not invent native support where it is absent. A private semantic reference is not the ID of an eligible native Hook, not a Test receipt and not sufficient authority to award. Do not stack equivalent Cue, Leverage, persistent circumstance or native Trait effects. No payment or XP target.

## Next experiment

Retain frozen SP-C/SP-P as separate controls. Add a new matched prospective SP-D/SP-DH suite where each case has the same established actor records, baseline prompt, player policy and relevant Hook opportunities in all arms. SP-D = character-conditioned cluster; SP-DH = same cluster plus Hook review. Compare also Hook review alone (same instruction in the common transport with no prime) when isolating review versus priming; the current dispatch API only adds hook_review to a character prime, so implement the review-only comparison at the trusted host prompt boundary. Do not silently edit existing SP1 baseline or treat a new character record as a priming effect. Begin with one native Demeanor case and one reviewed PC Hook case; add explicitly assigned optional Desire/Secret fixtures only with proper provenance and knowledge access. Then matched short play before extending to 36/100. Preserve raw prompts, accepted actual operations, NPC decisions, offered/declined/accepted player choices, Test provenance, XP/Drama receipts, recurring scene restrictions, persistence and rejected invalid proposals. Evaluate credible differentiated behavior, forthrightness, positive and adverse consequences, legitimate character expression and voluntary cost-taking; do not reward sheer hostility or higher XP. Track repeat expressions/caricature, unauthorized revelation, coercive choices, unsupported assignment, duplicate rewards and mechanical errors. Report independent inference separately from same-context illustrations or callbacks.

## Verification

Sandbox /tmp/age-v17 recovered #721 archive with previously hash-verified #722/#723 runtime changes and exact #725 source. Current main before pilot f1a3db15b16da600d9243911b5d88db4a7c468a1. Existing creative_exchange, semantic_primes, hooks, drama_awards, npc_agency and projections matched fetched Git blobs. New tested/uploaded blobs:
- character_primes.py 8cfe42f91696b2206cf1e2229e67bd8523d9b617
- creative_exchange.py 5423a21af7c430d4a1cdaaa72daec934d8544f75
- test_character_primes.py 1bbdfd4f9ddada1a70d18316f4dff4eb91fb78f6

32 tests passed in 1.274s: python -m unittest -v tests.test_character_primes tests.test_semantic_primes tests.test_creative_exchange tests.test_dramatic_delivery tests.test_ram_island_fertility_native tests.test_ad_hoc_hooks tests.test_adventure_xp. Existing nonfatal SQLite ResourceWarnings observed. New real checkpoint tests exercise native Demeanor, reject wrong direction/absent/disabled/override/exhausted; reviewed value selection and private reference omission; actual dispatch captures baseline, prime, combined prompt with unchanged state; actual separately selected Hook cue (0 Emphasis XP), Emphasis (+5 XP) and reviewed Drama (+1 die), verified replay. These are deterministic mechanical tests with caller-supplied actual choices and capture callbacks, not autonomous choice recognition or behavioral efficacy. No full latest-main regression, CI or author's machine. Independent inference still unavailable. No automatic selection or broad native character schema change.

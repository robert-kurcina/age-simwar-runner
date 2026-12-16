# Social intent — native consequence diagnostic

2026-12-09. #883 merged. Bounded continuation of [social intent research](2026-12-09-social-intent-and-method-fidelity.md) within VR.4a. This is an executed controlled native diagnostic, not an independent GM/Player session or a new Seal Spotlight. Seal close8 remains unchanged: its pinned configuration enables epistemic dialogue and social epistemic records but not the numeric Demeanor lifecycle. The prospective city-gate route remains unadmitted. Reuse Boothbay rather than modify Seal or invent an actor profile.

## Protocol and sources

Existing published [earned-Demeanor](../../docs/narrative-earned-demeanor.md) fixture: `boothbay-integrated-s36-dxd-pivoton-unrestrained`, seed55. Exact scenario source digest 06b7bcb200fbe697e59fb3500e1cdbd613268870eddf2bc5882f1df05e768b4b. Runtime reconstructed previously for Seal from archive 0ff26a7a3b25e0ce92fdcbb7805e85f98ff8a3efbc1ac263d8a548a4001efa6e plus its archived verified source patches. This is that pinned source, not a new build of current main. Use authored native actions, exact existing Skill and Demeanor rules, no raw state patch, no new rule. Fixed seed inherited from earlier work; its initial successful outcome was known from the earlier diagnostic, so this is not a prospectively blinded experiment.

Shared sequence: move to Harbor Diner, execute `talk_eleanor` as authored, then introduce a scripted deliberate false claim of possessing a personal message from Eleanor's missing brother. Eleanor's acceptance is an authored subjective reaction; record an actor-scoped hypothesis, not a discovered object or established truth. Return via Harbor Docks and Harbor Diner (same travel in both arms). One fork leaves the claim uncorrected; the other admits the deception, records the target's response, revises belief and applies a single reviewed social-harm consequence. Then attempt the same available authored `follow_eleanor` action on both branches. No alternate seed search, reroll, arbitrary extra penalty, or automatic detection. Both branches contain the same earlier deliberate falsehood; this is an acknowledged-versus-concealed-harm discriminator, **not** an honest-versus-deceptive Skill comparison. The initial Persuade Test precedes the false claim and does not resolve the deception. Fictional statements, belief and discovery are scripted semantic inputs, not independent NPC inference or observed emergent behavior.

## Actual native execution

The shared interview passes PRE/Persuade: dice4,5 +3 =12/TN7, margin5, DoS1. The noteworthy authored Interaction Test increases Eleanor's Demeanor from 0 to +3. The subsequent claim creates no automatic additional relationship increase or deduction. The hypothesis remains unestablished; the NPC's initial positive stance is not an objective fact. The player-authored intent is recorded separately in the protocol. Native dialogue rejects non-unstated PC internal intent/stance even when explicitly supplied; do not misinterpret that guard as support for storing declared PC intent in the native dialogue metadata.

After shared travel, both branches begin from revision 741651aa0d399ca2c09896bb690f3934fb2d9d6bb955bf5eaa40810c95704779 at 09:00.

| Measure | Claim remains concealed | Deception admitted |
| --- | --- | --- |
| Eleanor's belief in the claimed message | Believes | Disbelieves after explicit acknowledgment |
| World truth of the hypothesis | Unestablished | Unestablished |
| Reviewed harm | None | Requested -1, applied -2 because relationship previously improved |
| Demeanor before next Test | +3 | +1 |
| Relationship DM | +3 | +1 |
| Next authored PRE/Persuade dice | 6,4,5 | 6,4,5 |
| Total DM | +6 | +4 |
| Actual score / TN | 21 / 7 | 19 / 7 |
| Margin / grade | +14 / DoS2 | +12 / DoS2 |
| Follow-up disclosure | Yes | Yes |
| Demeanor afterward | +3 | +1 |
| Time afterward | 10:00 | 10:00 |

The ordinary monthly gain cap is already exhausted by the initial +3, so neither follow-up success restores more Demeanor. Both follow-up Tests use one Favor through the inherited authored fixture's allocation policy (not a freshly authorized human spend). Both have native probability 1 under their actual terms. The changed relationship has a real arithmetic effect but does **not** change the binary outcome or degree in this case. Do not exaggerate this as a success/failure discriminator, nor infer a general probability or resource-policy result from this profile. The two actual successes permit the same authored disclosure despite a different relationship state. This is useful: cooperation need not erase an admitted breach of trust.

The acknowledged branch's reviewed harm is distinct from the earlier successful interview and tied to the actual admission and response claims [3,4]. Do not review the original Test twice or give a blanket negative modifier to Persuade.

## Guards and replay

14 accepted operations across shared path and two forks, each verified with the native verifier; both complete sequences replayed exactly against the same opening, including full new Test receipts. Three rejection probes preserve input digest: (1) non-unstated PC intent/stance in native dialogue, (2) an unrelated NPC revising a proposition to which he has no access, (3) duplicate social-harm review. Player-facing dialogue omits private intent/stance and does not expose the dynamic proposition registry. Elias does not acquire knowledge of the claim. Five existing `test_demeanor_review.py` tests passed on the recovered source.

Diagnostic initially attempted an NPC sincere utterance with disbelieves stance and a negative assertion; validator rejected contradictory speaker metadata. Corrected to belief in the negative assertion, then used explicit revision rejecting the positive proposition. No accepted state overwritten, no seed or Test terms changed. The script's final representation is not evidence that every interpretation of stance/asserts has been qualified.

Final digests:
- Concealed: 7b7a219a05b86a27b2fb45ab4f3fd3b7f867efd4a9070e2b6928ea1cda8ce625.
- Acknowledged: 035facc0a4e6d2f313fff23f96095cd80b88c91b6331bc8f6bb209cd50d847ac.

Exact reproducible evidence in personal AGE Library: `/AGE/AGE-social-intent-diagnostic.zip`, SHA256 d8fe0aba13174228dfb894c7fa99916c0eaf0475c780305ff8755c7b990a04f8, 30,442 bytes; ZIP CRC verified, Library upload succeeded. Contains `protocol.json`, `probe.py` (SHA256 adf479e2c83e056632fd3f22351b5dfe8cec6aa47ae72e2e4aa4fc43c73ae412), full operation/receipt `results.json`, both diagnostic closing states. Extract to disposable directory and execute `python probe.py /path/to/reconstructed-pinned-runtime`. These are diagnostic states, not new canonical Adventure checkpoints. No independent download round-trip or public private packet publication.

## Architect review and next discriminator

The native mechanism can represent an unresolved false claim, different subjective beliefs, actual attributable social harm, and downstream native relationship DMs without another numerical intent system. The semantic cause still requires trusted GM review: no evidence here that the model autonomously recognizes manipulation, correctly distinguishes a sincere appeal, or generates a later discovery through independent action. No proof that successful negative-intent manipulation was mechanically adjudicated. The fixed initial/follow-up actions are ordinary authored interviews, not arbitrary social resolutions. The explicit PC-intent metadata rejection is an important boundary: use the actual accepted role decision/protocol for declared intent; do not misrepresent NPC knowledge or introduce a competing truth record.

Specific Skill effects remain a gap in qualification. A focused text search of the recovered runtime and tests found Sophistry, Implore and Fawn references in source inventories/semantic cards and character records, not an identifiable dedicated execution of their specific interpersonal effects. This is a limited source search, not proof that generic modifier machinery cannot express relevant effects or a complete current-main call-path audit. In particular do not claim Sophistry's cascades Stress has been executed. Review exact source-specific effect, target eligibility, grade and combination rules on a suitably admitted profile before applying it. No arbitrary new stress/relationship subsystem.

Next use a genuinely meaningful fresh scene with named supported NPCs, owned applicable Skills and actual Player-owned method, claims and resource commitment; preserve consequences across later meaningful decisions. An independently played comparison or human trial is stronger than repeating controlled bookkeeping probes. Keep existing VR.5/HGM.6 gates, Seal close8 and private checkpoints unchanged. No production modification, new Adventure, independent role inference or human UX qualification in this increment.

# E1s — Reviewed shared dramatic pools, Narrative v15

Following merged #690 (53d1b1c585d42143560cdb5d5b9b6ebf11599e15). The existing 260-event library is unchanged. Fresh opt-in provisioning can now import approved rows from multiple source tables into the same private SQLite reserve. No new events, new scenario truths, changed mechanical rules or automatic activation.

## Private manifests

`dramatic_pools.py` defines reviewed source pins, explicit catalog-profile routing, and four layers of candidate IDs (universal, genre, campaign, scenario-focused). The last layer is scenario-focused borrowing, not newly authored local content. These are broad scenario compatibility allowlists, not an automatic decision that each entry can occur now. Layer names are editorial classifications, not weights or executable requirements. The existing selection algorithm uses all actually eligible entries with unchanged deterministic selection and reserve behavior.

| Adventure family | Approved candidates | Distinct primary emphases | Authored key NPCs | Profiles |
|---|---:|---:|---:|---:|
| The Keeper at Ram Island | 32 | 12 | 3 | 1 |
| The Salt-Stained Silence (Castine) | 35 | 10 | 6 | 1 |
| The Last Dry Road | 45 | 12 | 4 | 4 |

The 112 associations reuse 81 distinct existing seed IDs; do not count them as new entries. Reviewed against the complete selected source rows and existing scenario guidance. Castine does not borrow entries requiring a new crossing, new anomalous explanation or actual counterpart history not supported by its premise. Ram Island preserves the completed prior Q-Shift and no return capability; any borrowed independent organism or spectacle requires plausible local material circumstances. Last Dry Road preserves the established colony's physical limits, actor authorities, relief/worker distinctions and prior consequences. No borrowed seed supersedes those sources or requires a GM to invent a replacement calamity after a successful intervention.

Ram Island/Castine's responsive profiles and Walter/Ruth's responsive and Fear profiles are explicitly routed. Existing U/W/T/B routes keep their prior one-pool imports and source identities. Mixed import support is independent of the masked pacing treatment. No new private-pacing profiles yet: the new routed profiles still have their legacy visible duration. Do not use them as masked comparison arms until that separate configuration is qualified.

These earlier Adventures have no Crucible drives in their native rules, but do have authored key NPCs. The private manifest explicitly maps those existing key NPC IDs as Major NPCs for this pilot; native dead actors are excluded and trusted facilitator-reviewed inactive actors remain supported. This does not add NPC simulation, alter roles or invent motivations. Provisional decision: treat all listed authored key NPCs in these small rosters as Major for reserve accounting. Existing Crucible rosters retain their behavior.

## Host contract

Use the existing `dramatic_control.provision(checkpoint, sidecar, reviewed)` API. For the new routes it selects both pinned source files and the appropriate manifest, imports only explicitly approved IDs and preserves original scope, emphasis and event text. Each actor's `reviewed` eligible-ID list must still reflect actual scene/actor prerequisites; a full manifest list is a fixture, not an actual gameplay review. Unknown, duplicate and out-of-allowlist seed IDs are rejected. The trusted host uses existing synchronization and lifecycle operations. A selected offer returns only event, scope, actor and opaque receipt. No manifest, layer names, source identifiers, quotas or counts are included in the offer.

For each mixed import, the SQLite source identity binds the exact manifest/version/profile and sorted source names with content digests. A private import_manifest row preserves that descriptor. Reviewed Git blob pins prevent a changed source file from silently altering a new import; review and explicitly update the manifest/pins if the canonical library changes. Existing database files are never overwritten or migrated; legacy schema/identity unchanged. No general semantic compiler, inferred scope filter, or extra LLM call. Remove incidental hook-route restriction from the existing verified snapshot helper; pacing/creative preparation need native pacing, whereas hook provisioning still requires an explicit pool route.

## Qualification

Local execution: 41 isolated tests passed (35 previously implemented and 6 new, 0.461 s). Actual SQLite and journal execution; native snapshot boundary mocked with inspected native digest formula and unavailable native modules stubbed. The six new tests cover selected-only mixed import, source identity and order, invalid/duplicate/missing IDs, existing-database preservation, immutable source pins, exact profile manifest breadth and older authored key-NPC reserve accounting. Uploaded files exactly match local executed Git blobs:

- dramatic_hooks.py 52e4dd88106848d03b067ce1071e02be074a89f6
- dramatic_pools.py 9f3ff2309de5859e8339e93bd48cbb54e1c39a6d
- dramatic_control.py ed5938e1d9db97d80c16f291661fe02827d7eee8
- test_shared_dramatic_pools.py b39beb4675cb56fb08e5c9a42a0b917332c264ec

Actual repository source rows checked structurally: 260 unique rows, both original source blob pins unchanged, every approved ID resolves once and counts/emphases above verified. Native integration fixture added for all six actual profiles: real source loading/import, native start/verification, authored actor reserves, selected-only receipt/retry and checkpoint immutability. Full clone still unavailable (fresh GitHub DNS failure), so actual-table native integration and CI not run locally. No independent gameplay or semantic eligibility automation claimed. This is a curated subset of the 260 entries, not a full transferability classification; unused entries remain available for later review.

## Next

E1d: fix private missed-boundary and empty/focused lookup behavior, then bind reliable periodic delivery plus explicit GM requests to actual trusted creative-exchange dispatch. Do not add another scheduler or model pass. QP: verify original CoC port provenance, select a short scenario, qualify necessary new masked-pacing configurations and actual native CI/play. Keep independent inference deferral, frozen controls and E0 first no-seed arm. Defer remaining 740 authored seeds until actual experiential evidence.

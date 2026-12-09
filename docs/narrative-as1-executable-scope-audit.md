# AS.1 — Executable Adventure scope audit

After merged #855 (cf34add58436c58972a01922e0f09c088d6cacd5). This is an offline diagnostic of the concrete [MA.1 close3](narrative-ma1-seal43-close3.md) blocker, not an additional Spotlight, new Magnitude test, or admission of new Sarna Len canon.

## Verified starting point

Exact original archive AGE-MA1-Seal43-close3-private.zip SHA256 80ddb7b1a9cf81764f921757f1ff14261a922ff3af180e3f4e5614f92ad33780. Closing revision a3616c596e1b4c8f9f7694003ab8de9631520528e47642076156852c8c1c1fd0, source 8112a6fdea1cd854ed1c65732c950eb0059963bf196ecdf4f2915c1341dc0061, 09:23:33 turn12 Approach. Reexecuted archived verifier: all 10 S3 operations, nine new role packets, 19 inherited rows, exact prior nested history and fresh paired restoration pass. Pinned source revision 304a5c1513b3526ff447642e0fff51be92a197c5, original tree 5939fb6efd1ec55792e32dc4baff26a64cc89c61 vs merged tree b927f1782681e344620592dfa93052d4cd8ddd8c; scoped age_runtime, campaigns/sarna-len and four test modules differ only by separately imported role_history.py b49258360aa0b8a009b4bda7102ab438b9572590. No other changed or removed scoped source. Current active player objective is to find safe passage to the revealed hall and meet its inhabitants. Bars remain fixed, visible drop lacks accessible stairs or bridge; no actual route, identity or settlement status established.

## Existing authority

| Mechanism | Scope and relevant source |
| --- | --- |
| GM Fiat | [gm_facts.py](../age_runtime/mythos/gm_facts.py) records descriptive facts with explicit actor knowledge, location and supersession. Location must already be in rules, or null. Local descriptions can mention other places without admitting them. |
| Spatial travel | [spatial.py](../age_runtime/mythos/spatial.py) validates complete node/location coverage, directed edges, time/flag constraints and terrain. [mythos.py](../age_runtime/mythos/mythos.py) spatial_options uses the reviewed graph for actual routes and elapsed activity; no text-to-edge inference. Current five nodes (Entrance, Approach, Chamber, Gallery, Maintenance Passage), eight directed edges. |
| Scene | [pacing.py](../age_runtime/mythos/pacing.py) uses authored eligible frames and allows new occurrences of an existing frame after intervening play. No relocation from pacing alone. |
| Person | [incidental_people.py](../age_runtime/mythos/incidental_people.py) supports identity continuity when profile enables it; Seal economic qualification does not. No new native sheet by introduction or promotion, and no implicit remote actor access. |
| Magick | [native_float.py](../age_runtime/mythos/native_float.py) permits reviewed self-only SIZ12 route with clearance/landing prerequisites. Seal only has Chamber→Gallery. Full Mana is not generic descent authority. |
| New Adventure | [admission.py](../age_runtime/mythos/admission.py) admits trusted bounded candidate (version/base/opening, optional generation) with content-derived identity and immutable source. Existing candidate cannot supply arbitrary location additions; a fresh session starts with the admitted source. [pattern_admission.py](../age_runtime/mythos/pattern_admission.py) compiles a reviewed Fear! base, existing locations and participants, requires catastrophe/rescue/betrayal. Not in-play mutation or Sarna Len generation. |
| Replay | mythos.verify checks original story/rules digest, reconstructs initial state and replays the complete history. _commit verifies old state, revision, new state and projection before atomic save. |

The author-approved [Spatial GM Fiat guidance](../00_Meta/NARRATIVE_OPERATIONS.md#spatial-gm-fiat-and-fictional-continuity-universal-author-approved) already permits plausible spatial facts and contextual rulings. It explicitly requires actual committed movement and consequences. The missing part is prospective executable scope, not more general permission to imagine. Fear!'s mandatory rescue pattern is a separate generated-premise limitation worth retaining for later review; S1 was an existing authored Seal profile, not the output of that compiler, so do not attribute its rescue to this restriction.

## Sixteen disposable probes

All use the exact verified source and close3 or explicitly isolated fresh test state. Rejected file-backed commits leave the copied checkpoint byte-identical. Original checkpoint never edited.

| Probe | Actual result |
| --- | --- |
| 1. Unknown destination, normal commit | action unavailable |
| 2. Unknown-location GM fact | unknown GM fact location |
| 3. Unreviewed Float route | Float crossing unavailable |
| 4. Invented Scene frame | Scene unavailable at current location |
| 5. Unrecognized location establishment | invalid establishment request |
| 6. Incidental identity in Seal | incidental people unavailable |
| 7. Known Entrance route | Accepted, 60 seconds, exact replay |
| 8. Hypothetical local descriptive route fact | Accepted, current Approach and four reachable destinations unchanged |
| 9. Walk to named destination after descriptive fact | action unavailable |
| 10. New same-frame Scene occurrence | Accepted occurrence4; time, position and graph unchanged |
| 11. Admission with extra locations field | invalid bounded admission candidate |
| 12. Sarna Len generated-pattern candidate | generated slice requires reviewed Fear activity base |
| 13. Opening-only v2 admission | Accepted in temporary store; original five locations, fresh Entrance, empty history, different source |
| 14. Old checkpoint rebound to admitted opening | session source revision mismatch |
| 15. Old checkpoint verified under synthetic additive static source | session source revision mismatch |
| 16. Fresh synthetic static source with one node, two ordinary directed edges and eligible Scene | Accepted: synthetic move Entrance→Approach→Audit Hall, 180 seconds, correct Scene, exact replay |

Probe16 changes only disposable input data via a scoped loader substitution. It is neither admission of a new source nor live replay across source versions. Audit Hall is a synthetic label, not the actual revealed hall. It demonstrates existing native travel capability, not proof of a safe approach or that adding any location is sufficient for all future mechanics. 18 existing tests passed: test_scenario_admission, test_native_admission_baseline, test_seal_candidate, test_seal_dxd_qualification. No runtime changes or CI claim.

## Design disposition: proposed AS.2, author review before implementation/live play

Reject three tempting shortcuts. (1) Redefining the distant hall as a sublocation of Approach would preserve an incorrect mechanical location, route access and participant scope. Ordinary descriptive sublocations remain fine where local equivalence is real. (2) Editing the source and replacing the stored digest would erase provenance and change the historical verification basis, including earlier legal choices, actor context and packet projections. Even an additive change cannot be presumed invisible to past play. (3) Creating a fresh admitted scenario would lose the active Story, its actual resources/commitments and role history; useful for future starts, not a continuation.

Consider a bounded prospective spatial declaration within the existing trusted GM establishment/commit contract. One new destination and an ordinary physically justified route from the current authorized origin, descriptive facts/knowledge, compatible Scene membership; return only when actual geometry warrants it. A declaration is not travel and creates no time, resource, RNG, rewards, actors or automatic new spell effects. Keep original source digest and history. Effective scope should derive deterministically from the original source plus validated declarations committed up to the current revision. During replay materialize the scope at each historical operation, never apply a later destination to earlier turns. Prefer a small typed record over arbitrary rules patches, prose parsing or an unrestricted scenario compiler.

This is not yet an implementation specification or proof of low cost. Audit all state-dependent source loads: mythos step/narrative/dialogue/establish/batch/routine/time skip/view/GM context/verify, plus Memory Book, Dramatic Control and Crucible consumers. Use one effective-source contract, preserving legacy outputs with no additions. Account for batches, source validation, cached/bound source, Scene definition and story location projection, sequential route interruption, actual knowledge/flag gates, pending morale and terminal state. Public routes must not expose an undisclosed destination; an offered edge requires actual PC knowledge and availability, not merely a private declaration. Do not confer access or knowledge on NPCs by a PC discovery. Do not change native actor/Denizen/spell scope, map geometry service, UI or scheduler. Replay and scoped role packets must still match at old revisions; new scope and normal travel must pass revision checks and portable fresh restore. Rejection cannot partially commit a node or edge. Do not add a dummy location or a Test just to advance a Scene.

Proposed gates: (a) offline compatible one-node/edge/frame fixture, old history verified unchanged, private knowledge hidden, rejected duplicate/bad endpoints/duration/terrain/stale/terminal/pending/unsupported route, no implicit motion; (b) actual accepted travel and interruption using existing resolver, native time and correct frame/visibility, return only if justified; (c) replay before and after declaration, fork/restore, representative existing tests and no historical changes, legacy state shape/source retained; (d) author review of specific prospective continuation. If the first slice cannot support a real experience, identify concrete actor/route dependency instead of adding a general generator. Later actor capability qualification is separate and requires evidence. The actual S3 bars and drop are still a blocker: establish a credible subsequent discoverable ordinary approach, not a retroactive assertion of safe access, before any real travel. No new live inference or alteration to HGM.6/HA.3; preserve both priorities and the last reported transport blocker.

## Evidence disposition

RF-18 records only verified scope limitations and the fresh static positive control. No new GM response or claim about the efficacy of MA.1. Original checkpoint, all history, resources and active goal unchanged. Private diagnostic archive AGE-MA1-scope-audit-private.zip, 5,854 bytes, SHA256 3161decba32abb03318e5d62e657652909669b6c67ec855a19a452aa45117c7a; four manifest hashes verified; Library libfile_8e50c83c634881918655d20e2db62440. Contains probe.py, results.json, prior close3 reverification output and usage README, not duplicated historical checkpoint or source. Original source and close3 archives retained separately. No Library re-download or additional provider call.

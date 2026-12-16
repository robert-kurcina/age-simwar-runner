# R4d7 — Narrative Crucible, Pivoton and scenario integration regression ownership

Baseline `ad25cf0206a2eec9d6e3b519dbc8736753afc747` (#938 merged), tree `f86a080ab6c31211befad4ac561f4b1dcc5a6852`. #938 migration audit 49868325715, full Tests 49868325761 and Chat runtime bundle 49868325700 were still running at initial inspection; all must pass before merging this tranche. The #935–#937 gates were already qualified.

## Scope

Relocate 24 Narrative modules: seven Crucible suites, Pivoton experience, Boothbay integration and trajectories, Second Whistle, The Unflooded, Those We Trust, Seal DXD qualification, Unflooded character records, Mythos trial/catalog, admitted Narrative, Narrative consolidation and memory, Adventure XP, character affordances and property fidelity, spotlight battery and epistemic shock. These exercise Mythos-specific runtime or authored scenario integration. Keep standalone shared DXD rule tests in the root pending disposition.

Reuse 22 original implementation blobs exactly. Only the Unflooded character records and admitted Narrative modules require a single repository-root expression each rebased from parents[1] to parents[2]. Existing candidate helper import relief_candidate remains at its legacy adapter path. No assertions, fixtures, runtime, scenario authority or experimental changes. Preserve single-implementation root discovery/invocation adapters.

The [cumulative map](r4d7-test-module-map.tsv) contains 130 track-owned modules plus Actualizer: 90 Narrative, 40 Strategic, one Actualizer and 109 original root modules remaining for ownership review. The 270 declared test methods in this batch are a static count, not execution evidence.

## Verification

Connector-only preparation; no local executable checkout or runtime execution. CI verifies all 24 implementation byte comparisons, both discovery modes against pinned #938, canonical and legacy focused commands, both source-contract hashes, existing Strategic Agent Pilot repair, full Tests and extracted offline bundle. Prior pending gates remain prerequisites. SQLite resource warnings remain a separate issue.

Next R4d8: remaining Narrative and Strategic ownership, especially mixed and cross-test dependencies, then R4d9 shared-engine disposition and R4 closure. R5 requires actual runtime dependency analysis; R6 retains responsibility for adapter consolidation.

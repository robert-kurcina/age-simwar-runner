# R4d9 — final test ownership disposition and R4 closure candidate

Baseline `4127a376dd0584bed51d623692ce0c6c4a06431f` (#940 merged), tree `503c3e0d57c9d486264daaebe3e07c28e3f51c60`. At initial inspection #938 all three gates passed; #939 audit and Tests passed, bundle outstanding; #940 gates in progress. Require outstanding predecessor and candidate gates before declaring R4 qualified.

## Residual relocation

Inspect all 64 unclassified suites. Relocate 23 track-specific modules (16 Narrative and seven Strategic), including Mythos actor-local authority, native capability projections, clock/response windows, DXD audit (Mythos implementation), contextual event library, generated composition, masked Direction selector, metaphysical sources, pattern compiler/validation, role history, scenario admission, session resources, settlement activity and timed clock/travel/observation. Strategic suites cover causal compiler, draft compilation, opportunity-latitude integration, phase memory, scenario authoring/preparation and transition previews.

Thirteen original implementation blobs are unchanged. Ten modules receive exactly one reviewed root-depth rebase from parents[1] to parents[2]. No runtime, assertion, fixture, source or experimental changes. Preserve all helper imports and existing legacy invocation adapters. Masked Direction migration test stays at root as compatibility guard. Opportunity-latitude policy itself is shared; the moved suite tests Strategic integration, not exclusive runtime ownership.

## Final disposition

[Complete 240-module disposition](r4d9-test-disposition.tsv) and [cumulative map](r4d9-test-module-map.tsv) enumerate every original root module, with exactly one owner/disposition and canonical implementation. 144 Narrative, 54 Strategic, one Actualizer, 41 intentionally retained at root. Retained: ten standalone shared DXD rules; seven mixed DXD foundation/integration suites; thirteen shared engine contracts; nine shared/session/interface integrations; two migration/legacy guards. Classification is a test placement decision, not proof of runtime ownership. Do not split mixed DXD assertions or move shared runner tests simply because they exercise one track today.

## Qualification

Connector-only preparation; no local execution. CI compares all 23 implementation byte comparisons, actual discovery in both modes against pinned #940, canonical/legacy focused suites, source contracts, Agent Pilot path repair, full Tests and offline bundle. Additionally validate complete unique disposition and canonical file existence for all 240 modules. R4 physical work is complete in this candidate; R4 qualification is conditional on all gates and merge. Compatibility adapters are temporary until R6; SQLite warnings remain separate.

## Remaining master migration phases

R1 broader consumer review and R2b script/legacy entry-point disposition remain open; integrate those into R5/R6 rather than repeat completed scans. R3 homes established; historical documentation retained intentionally. R5a inspect actual runtime imports, external consumers, dependency cycles, public bundle/export paths, and shared authority. R5b/c/d are provisional: move coherent packages only when dependency evidence justifies it; retain genuinely shared implementation and existing import/CLI compatibility. R6 consolidate adapters, retire verified obsolete aliases and empty directories, verify frozen evidence and external consumers, final clean-tree/replay/export gates. Do not declare overall migration complete at R4.

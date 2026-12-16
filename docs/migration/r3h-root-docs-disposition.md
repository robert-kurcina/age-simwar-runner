# R3h — root documentation disposition and R4 transition

Baseline `0381c5551e9628986060506924984eb1ddbb7358` (#921 merged), tree `1a1b99cb4fd3762d791c8268e4921d75885cf554`. [R3g Tests](https://github.com/robert-kurcina/age-simwar-runner/actions/runs/49746448789), [Chat runtime bundle](https://github.com/robert-kurcina/age-simwar-runner/actions/runs/49746448740) and [migration audit](https://github.com/robert-kurcina/age-simwar-runner/actions/runs/49746449019) all passed. R3f candidate Tests/bundle/audit also passed. R3g artifact 16974523087 SHA-256 independently verified (`8d95add26689d683779b96f8492508de12f175b41aa16dd387b2ddc2b5076c0e`); actual checkout `04bbc6a544b051fba78bf78ae93a6c3aa2449f09`: 1,143 entries, four excluded, 48 nontext/nonregular, 1,091 scanned, zero AST errors; no relocated Narrative or Strategic document filename references in scanned executable files except scanner self-references. Actualizer reference counts reproduced. Main push CI still in progress at review; do not equate candidate and every later push's status.

## Complete path-level inventory, not semantic closure

The [pinned root docs disposition manifest](r3h-root-docs-disposition.tsv) enumerates all 461 eligible root docs blobs at the baseline, with ownership, material class, basis, disposition and candidate/current destination when meaningful. No retired or private content was retrieved. This is a triage manifest: path-derived ownership and material labels are explicitly provisional. Only inspected documents and earlier verified moves have content-review or verified-move status. No entry grants new execution, canon, retirement or research authority.

| Material class | Files |
| --- | ---: |
| mixed design and evidence | 210 |
| experiment artifact | 129 |
| handoff and execution record | 50 |
| candidate admission or configuration | 21 |
| migration provenance | 14 |
| shared document or contract | 13 |
| legacy index | 12 |
| current research reference | 3 |
| bounded research record | 3 |
| mixed scope | 2 |
| operative design or qualification | 2 |
| architecture record | 1 |
| experimental configuration | 1 |

The 129 experiment artifacts and 50 handoff/planning artifacts remain at their original locations until their source pins, exact references, executable dependencies and intended active/historical status can be reviewed as whole groups. The 21 candidate/admission files belong with the R4 input-consumer audit, not a generic Markdown migration. Root legacy indexes are not duplicate authoritative document bodies. Shared contracts stay shared, even where a specific track was the first consumer.

## Deliberate sequence correction

The main goal of R3 was distinct, discoverable authoritative track homes. This has been accomplished for the plans, research collection and selected operative documents. Completing the physical relocation of every mixed historical/design document is not a prerequisite for R4. Continue the broader R1/R3 ownership review in parallel with demonstrated dependency gates, rather than spend many consecutive PRs on speculative document moves. Do not treat the remaining 461 files as all active guidance, all frozen evidence, or all authorized moves. Nothing is retired by age or by filename.

The content-reviewed Narrative findings ledger, v65 method and HGM protocol are current research references, not a second execution queue. Keep their linked context intact until a coherent research-reference batch. The inspected Strategic hypothesis qualification and generation contract are further active design/qualification candidates; move them with scoped link checks when useful. All other mixed track-prefixed documents require actual review before disposition. A root document index now explains navigation and context boundaries without rewriting historical content.

## Next concrete R4 increment

Start with Actualizer test ownership, not a bulk configuration move. `tests/test_actualizer.py` imports only Actualizer engine/analysis plus standard library and uses `Path(__file__).resolve().parents[1] / "actualizer" / "fixtures"`. This is a real location-sensitive fixture path, so test migration must update that expression and preserve the same test cases, fixtures, test identities or an explicit mapping, root discovery and the documented legacy command. Read both CI workflows and discovery callers; compare exact suite membership before/after, with no duplicate execution and no dropped tests. Retain the old direct invocation if practical without adding a second discovered test suite; otherwise obtain explicit acceptance before breaking it. Verify both Python versions, extracted archive, Actualizer report and focused suite. Then inventory framework and campaign registry loading, scenario path resolution, candidate admission and path-based tests before any R4 content migration. R2b E2 and R5 runtime separation remain deferred pending demonstrated dependencies.

No docs or runtime files are moved in R3h. No change to experimental behavior, track sequencing or historical evidence. The manifest is pinned to the pre-PR tree and is not a live catalog; regenerate only with a new baseline and record changes, not by silently editing old evidence.

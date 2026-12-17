# R6c — final architectural qualification and handoff

Date: 2026-12-17. Structural reorganization of AGE SimWar Runner, not experiential acceptance or AGE Enterprise implementation.

## Revision and independent evidence

Merged baseline: `238babfdb0b7f558fd9ffe2a68fa95588dd70c40` (#952, head `c73d6bea7a657ddea1e62e16282160d2209fb5bd`). GitHub compare with the head has no changed files. PR Tests 50002782626, offline Chat runtime bundle 50002782625 and migration audit 50002782632 each completed successfully. The bundle and audit identify CI merge-test revision `3dec793c8f86ce728b70db3d5fa4467158716581`; bidirectional comparison with merged main reports no changed files.

Downloaded both actual CI artifacts and verified SHA-256 against GitHub's listed digests:

| Artifact | ID | SHA-256 |
|---|---:|---|
| Chat runtime | 17091024645 | `2fe828bbf12fdf1895ea447393450bbd3d8f07aaad3d67055bdf579173785091` |
| Migration audit | 17091574253 | `9a59dae7719461a0e0d1347548012828a9cfc2da9312d374c4ee2ea87bf42ce4` |

The bundle's internal SHA256SUMS passed; all 1,586 public file paths and SHA-256 digests exactly matched the independently assembled public checkout. No retired/private path components or tools/simwar payload in the public archive. The CI workflow verified full tests in source and offline extraction, source export/exclusion, public handoff, restoration, linked campaign progression and representative play. Local work here uses public exported source, not a full clone or a census of excluded historical content. CI audit evidence reports zero parse errors, zero legacy Strategic scenario path references, zero dependency errors. The two frozen source/scenario reports reproduce their R4 hashes exactly:

- Source: `c2d4fe92fe215876a2fcdc752e192ee4f746c299c80798219d1124744cd3767b`
- Scenario: `c8f82f5ac0a73177c8643d7815b8f1d0f7802a297170fda988436083eb27601c`

## Qualified ownership

| Owner | Canonical Python modules |
|---|---:|
| Narrative | 104 |
| Strategic | 66 |
| Shared runtime | 40 |
| Actualizer | 5 |
| Total | 215 |

Revalidated the downloaded dependency report with the permanent boundary guard and the [R5d ownership ledger](r5d-runtime-ownership.tsv). All 215 source blobs match that ledger exactly. No direct Narrative/Strategic cross-track runtime edges, canonical legacy/root import edges, or Actualizer cross-runtime edges according to the static scanner. The three reviewed shared dispatch sites and eight internal static cycle groups remain. Static analysis does not prove arbitrary dynamic behavior, or complete execution-path isolation.

Narrative and Strategic each have canonical runtime, regression, configuration and research/navigation homes; Actualizer keeps its existing independent package. Shared mechanisms remain shared, root scripts are compatibility entry points. R3h mixed/historical docs remain in place by disposition. Grand is deferred, not a missing implementation required for closure.

## Independent replay and discovery

Executed the existing R5 representative replay with PYTHONHASHSEED=0 in the recovered R6a1 public baseline (`f37098ef5719fcfff10c33b98b21de5df85429ea`, artifact 17076107486) and the freshly extracted R6b CI bundle. Strategic demo initialization/advance/verify and Narrative Boothbay seed 42 inspect_docks/verify produced byte-identical saved checkpoints. Catalog/profile commands produced byte-identical outputs. Recorded SHA-256 for each output (both sides):

| Output | SHA-256 |
|---|---|
| Narrative checkpoint | `a7097605736f7f0b27c27520da7b4bcb19b219aabb27553986f5ab2aa54d2463` |
| Strategic checkpoint | `a1b379fe7cd5d52dadd03e69a0d1c1db56a9c60af5e326928ecdb0912ce2711a` |
| Narrative catalog | `0c3dd4b011cbe363144c59148d7ad5777a074a52d921aaea5ecc6d7efe072399` |
| Boothbay profile | `858b6a8c10b532aaf3a27f4edb64af0e7a113d52fab4061b35275c725205b359` |
| Great War profile | `3e20b2f578a12aa42293e1349af738ac4aca02c8c3c7c65fef9d3a86b8590694` |
| Strategic bundled catalog | `a3d10aa178b2d39b68ae44ab6cecf5173f477509610ca6180f333241f60ff6dc` |

Exact test IDs match R6a1 in both root and tests-only discovery: 1,274 unique cases in each, no additions, losses or duplicates. All 198 mapped track adapters expose canonical test class identity; Actualizer's adapter exposes the identical canonical class. All 185 files in the [compatibility disposition](r6b-compatibility-disposition.tsv) match the R6a1 baseline bytes. All 14 root Python import interfaces resolve to their canonical module objects. The extracted package contains 245 root test files, including the 199 discovery adapters, and 14 root Python files (all compatibility interfaces). Full test outcomes are from #952 CI; R6c local execution is the independent targeted replay, discovery, identity and artifact checks, not another claimed full local run.

## Closure boundary and subsequent development

The original organization objective is qualified at the merged R6b baseline. This R6c candidate changes documentation only; close R0–R6 after its own required CI passes and it is merged. The permanent migration audit, Tests and offline bundle remain active; retained compatibility imports/commands, discovery adapters and frozen evidence remain supported. New code uses canonical paths; new compatibility obligations require explicit review. The old branch-only audit checks remain excluded in Tombstone, not live workflow dependencies.

Do not equate structural qualification with proof of creative quality, long-horizon consistency, independent model qualification, human UAT, arbitrary-seed byte identity or universal external-consumer compatibility. Earlier evidence of SQLite resource warnings and unordered serialization is not resolved by relocation; address only when materially relevant. There is no need for another speculative architecture pass, forced alias deletion, or runtime expansion.

Return to the existing independent [Narrative plan](../../narrative/PLAN.md), [Strategic plan](../../strategic/PLAN.md), and [Actualizer plan](../../actualizer/PLAN.md). The master [PLAN](../../PLAN.md) retains research sequencing, source/authority boundaries, author UAT and scope. No new experimental prerequisites or priorities are introduced here.

# R5a2 — runtime ownership and boundary decision

Baseline `c26b3dfec464ffe6fa52a4fcb87e1dd6ce640fb5` (#942 merged), Git tree `e03ff6b5fee3344a0d3fe318c181768285609b6e`. #942 audit [49875550518](https://github.com/robert-kurcina/age-simwar-runner/actions/runs/49875550518), Tests 49875550510 and offline bundle 49875550485 all passed.

## Verified evidence

Downloaded audit artifact 17036600784 and public Chat runtime artifact 17035887259. SHA-256 verified both outer archives (audit 2c0a6d32bb25f285a53d694655b22bfa26a9348f238925755d4495ade015ac74; bundle dbdebfedd66cbd7875784018b13568224c6087953d79080f45484581e5d50371), and the bundle's inner runner-source.zip against SHA256SUMS. The audit report revision is the PR merge test commit `7a8409fa15a3066c4d91e63e8f180259306631b0`, whose tree equals merged main. Report JSON SHA-256: 65c0e4ba9741e227c6d9d0957e97b5f1e44b31a1c64bdb805b9eaf95ecb55435. Source sample and module headers inspected in the verified extracted bundle. Independent NetworkX strongly connected component calculation reproduced all eight reported groups; no runtime dependency on NetworkX is added.

| Evidence | Observed |
| --- | ---: |
| Tracked Python files scanned | 689 |
| Runtime modules | 210 |
| Scan errors | 0 |
| Unresolved internal import records | 0 |
| Narrative seed only | 121 |
| Strategic seed only | 3 |
| Both Narrative and Strategic seeds | 51 |
| Actualizer seed only | 5 |
| Not reached by current seed set | 30 |
| Static dependency cycle groups | 8 |
| Modules in largest cycle group | 31 |
| Runtime modules with __file__ markers | 21 |
| Python review markers (all scopes) | 582 |

The runtime cycles have sizes 31, 17, 16, 3, 2, 2, 2, 2. These include deferred imports and are not proof of import-time failure. The 31-module group spans Core and interfaces. The scan is static, includes package-initializer edges and uses a limited seed set; neither seed overlap nor lack of reachability proves ownership. No inference about external consumers is warranted.

## Complete baseline disposition

[Runtime ownership ledger](r5a2-runtime-ownership.tsv) classifies every one of the 210 modules with its current path, disposition and rationale. These are placement proposals or explicit retention decisions, not authorization to move. The totals are:

- actualizer_keep: 5
- shared_keep: 29
- strategic_candidate: 58
- mixed_hold: 11
- shared_demo_keep: 4
- narrative_candidate: 103

Shared foundation and mixed contracts stay at their current locations until the required boundary is qualified. All Narrative Mythos modules except the game/catalog facade are candidate members of one coherent package. Strategic-specific implementations currently in Core and interfaces are identified by behavior rather than the existing directory or name (interfaces/narrative.py is Strategic commentary, not Mythos). Existing shared DXD and repository/demo contracts retain their placement even when their current primary consumer is one track. Actualizer retains its independent package. Common policy, catalog and source-compiler contracts remain shared or mixed holds.

## R5b — first justified seam

Extract only the existing `save(path, state)` and Strategic/canonical `digest(value)` from `age_runtime.core.runner` into a shared standard-library persistence module, preserving exact implementation semantics. Retain runner re-exports for callers, and initially migrate primitive-only runtime imports that currently pull runner into shared or Narrative modules. Inspect mixed imports and monkeypatch targets before any broader rewire. In the pinned report 45 distinct runtime files directly import runner; this is not 45 primitive-only callers.

**Do not unify the two digest algorithms.** Runner uses sorted JSON keys, default separators and allow_nan=False. Mythos uses sorted keys, compact separators and its existing default NaN behavior. Different serialized bytes imply different checkpoint/source identities. Preserve Mythos digest verbatim; no schema, source hash or checkpoint migration. Do not introduce a universal persistence authority or alter atomic write behavior (mkdir, mkstemp, JSON formatting, flush/fsync, replace, cleanup). Compare exact baseline outputs, invalid-value behavior, overwrite/cleanup behavior, existing checkpoint replay, and legacy import identity. Check that isolated import of the new primitives does not load Strategic runner.

Even after extracting these helpers, Narrative indirectly imports runner through participants/source_compiler and catalog/profile. R5b must review these seams separately; don't claim that extracting save/digest eliminates the cross-track dependency. Source compilation has both generic pin/JSON/reference utilities and Strategic validate/compile operations; local_model has generic endpoint/complete_json and Strategic orchestration. Keep their public contracts, including current mock/patch behavior, until reviewed.

## Qualification and next decisions

This tranche changes only documentation, ownership ledger and a workflow verification step. No runtime, tests, scenario or source data moved. The workflow compares the 210 unique ledger rows with the executable scan; verify CI and offline bundle. The published audit and bundle were verified locally, but this PR's full regression suite has not been run locally. Static evidence cannot establish dynamic/alias call coverage or external consumer absence. R5b starts with the primitive seam, then reviews source/catalog/model transport boundaries before coherent package relocation. R6 reviews old import/CLI compatibility and external consumers. Existing SQLite lifecycle warnings remain separate.

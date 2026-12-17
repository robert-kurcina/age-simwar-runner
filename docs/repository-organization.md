# Repository organization — staged migration

Status: R0–R4 qualified; R5 qualified (#949 merged and all gates passed); R6a1 qualified (#950 merged and all gates passed); R6a2 qualified (#951 merged and all gates passed); R6b qualified (#952 merged and all gates passed); R6c closure candidate (final qualification of merged baseline passed; documentation-only close requires candidate CI and merge). Structural maintenance only; no gameplay or research-priority changes.

## Original problem (R0 baseline)

The originally inspected main tree contains 1,097 tracked blobs and 24 root files. Narrative/Mythos implementation, Strategic implementation and common mechanisms are interleaved in age_runtime/core, age_runtime/mythos and age_runtime/interfaces. Actualizer is already an identifiable package. Campaigns, scenarios, framework definitions, research, historical evidence, documentation, tests and command entry points are spread across several directories. Most root Python entry points are compatibility aliases, not independent implementations. Existing workflows, frozen evidence and external users rely on some of those paths.

## Target ownership and layout

Use top-level sibling subprojects rather than add a projects/ wrapper and change Actualizer's established Python module name.

```text
age-simwar-runner/
  README.md
  AGENTS.md
  PLAN.md                    # master scope and sequencing links
  .github/
  00_Meta/                   # shared governance, provenance, policies
  _tombstone/                # retired material; excluded from active context and exports
  narrative/
    README.md
    PLAN.md
    GOALS.md
    runtime/                 # only after dependency/namespace review
    frameworks/
    campaigns/
    scenarios/
    scripts/
    tests/
    docs/
    _research/
  strategic/
    README.md
    PLAN.md
    runtime/
    frameworks/
    campaigns/
    scenarios/
    scripts/
    tests/
    docs/
    _research/
  actualizer/
    README.md
    PLAN.md
    engine.py                # keep current module imports initially
    analysis.py
    __main__.py
    fixtures/
    scripts/                 # only standalone track-specific commands
    tests/
    evidence/
  age_runtime/               # shared state/rules/transport/authority
    core/
    interfaces/
    examples/
  scripts/                   # cross-track commands and repository automation
  tests/                     # shared and integration tests
  docs/                      # cross-track architecture, migration, contracts
  _research/                  # cross-track research only
```

The tree is a target ownership model, not a commitment to create empty directories or to move every package. Keep Python implementations at their current import paths until an explicit dependency audit proves safe relocation. Shared DXD rules, actor/state authority, source compilation, transport, interface and persistence mechanisms must not be copied into each track. Some modules now named core are Strategic-specific, and some interfaces are track-specific; classify by actual consumers, not directory name. Preserve Mythos as a source/framework identifier where required; Narrative is the research track, not a reason to rename canon IDs. Grand remains deferred; retain its existing plan and explicit scope without inventing a fourth implemented subproject.

## Script policy

- scripts/ contains repository-wide operator commands, validation, build/export and maintenance scripts.
- A subproject's scripts/ contains commands used only by that track. Prefer python -m package for real package entry points. No duplicated wrapper implementation.
- Runtime modules remain importable libraries, not arbitrary script directories.
- tools/ is transitional: audit masked_direction.py and run_e2.py, including exported bundle placement and paths relative to __file__, before relocation. Do not break private-bundle exclusion rules.
- Root compatibility modules are transitional public entry points. Inventory their callers, update CI, README and instructions, then remove only after compatibility is qualified or an explicit breaking-change decision. Avoid permanent duplicate command surfaces.

## Migration sequence and gates

| Phase | Change | Gate |
| --- | --- | --- |
| R0 | Document layout, ownership rules and baseline | Author review; no file moves |
| R1 | Inventory tracked paths and their consumers; assign owner and disposition | Machine-readable move manifest, shared/track/legacy classifications, unresolved items explicit |
| R2 | Consolidate script entry points; update callers, workflows and docs | Existing root compatibility, module imports, CLI smoke tests and chat bundle replay/export |
| R3 | Establish Narrative and Strategic project homes, move track-owned plans/docs/research in bounded batches | Single authoritative plan per track, link checks, unchanged historical evidence |
| R4 | Move track-owned frameworks/campaigns/scenarios and tests as appropriate | Relative-path and discovery checks, same test set and scenario receipts |
| R5 | Relocate proven track-specific runtime modules only if beneficial | Import dependency analysis, exact replay, cross-track tests, no circular dependency or duplicated authority |
| R6 | Remove retired shims/empty directories after review | Clean root, documented migration map, verified compatibility or accepted break |

Do not move all 1,097 files in one PR. Begin with the lowest-risk script batch after R1; no behavior changes in structural PRs. Existing Narrative, Strategic and Actualizer queues remain independent; avoid concurrent refactors of files under active experimental development. Do not change test or experiment semantics just to make a move pass.

## Dependency and verification requirements

Inventory imports, explicit path strings, Path(__file__) computations, glob/discovery routines, JSON relative references, workflow commands, documentation links, handoff/export scripts and external command examples. Distinguish immutable evidence (leave original references intact, provide a mapping) from current executable configuration (update paths and qualify). Preserve identities, versioned source authority, file bytes and recorded receipts when moving historical artifacts; never rewrite a frozen trial to fit the new layout. A move-only diff should be demonstrably move-only except for required references.

Capture baseline git revision, test discovery list, full test outcomes and existing CI smoke commands before each move. Compare after: Python 3.10/3.12 unittest discovery, existing runner/demo/library/campaign smoke checks, public chat-bundle workflow including private-data exclusion and exact restored session, Actualizer report and any affected track-specific tests. Record test skips/failures rather than claim parity from unexecuted code. Check links and JSON path resolution; provide a reversible old-to-new path map. No merge until required verification passes.

## Non-goals

No new package ecosystem, monorepo framework, services, Enterprise architecture, new source mechanics or change to experimental priorities. The purpose is discoverable ownership and clean command surfaces, not maximal directory nesting. R0 records the desired target; subsequent PRs implement only verified increments.

## Retirement during migration

Follow [Tombstone policy](../00_Meta/TOMBSTONE.md). Use a tracked root `_tombstone/` preserving original paths; classify legacy separately from active/shared files, preserve byte-identical historical snapshots, record successor and provenance, and validate all active consumers before retirement. Do not include archived content in the ownership inventory's semantic analysis, LLM packets, discovery or runtime exports. Path metadata may be recorded for exclusion verification without reading contents. Existing frozen active evidence is not automatically retired.

## R1 checkpoint — 2026-12-15

See [R1a ownership review](migration/r1-ownership-review.md) and [pinned path manifest](migration/r1-baseline-paths.tsv). All 1,104 baseline blobs are enumerated with provisional disposition; all 14 root wrappers were inspected and current CI command dependencies recorded. The first R2 candidate is the Narrative masked-direction tool, subject to R1b consumer and baseline gates. Retain the frozen E2 runner and root compatibility commands pending their audits. No runtime or evidence moves authorized by R1a. No tests executed in the remote-only session; R1 remains open.

### R1b executable audit checkpoint — 2026-12-15

PR #912 merged at `12ed940fe2647dea0eb245306b3c9e029156fce3`. A complete local checkout was unavailable (GitHub DNS resolution failed); the connector returned no matches for the two tool names, which is not evidence of no callers. Added a read-only committed-blob scanner and a narrowly triggered/manual CI workflow. The scanner excludes retired directory aliases at any depth and private directory paths before content access, skips nonregular/binary/unsupported files, records reference locations and import names without matched source lines, and reports parse/decode gaps. The audit artifact also contains the Actualizer report. Run locally from the root with `python scripts/audit_migration_consumers.py --self-test` and `python scripts/audit_migration_consumers.py --output /tmp/r1b-consumers.json`. Existing Tests and Chat runtime bundle workflows remain the behavioral baseline. CI uses the checked-out revision (a PR merge revision when applicable); compare it to the recorded baseline and retain actual outcomes.

R1b is **not complete** merely because the audit runs: review the artifact's tool/compatibility callers, distinguish live from historical references, examine dynamic paths and external consumers, and confirm test/bundle and Actualizer results before relocating anything. The scanner is deliberately a candidate locator, not a complete import graph or Markdown/JSON link validator. Its own script, workflow, migration records and frozen evidence may generate legitimate self/historical matches. No source or experiment was moved. Remove the temporary workflow/scanner only after they cease to be useful and their evidence is retained.

### R2a candidate — 2026-12-15

[Scoped audit evidence and masked Direction relocation](migration/r2a-masked-direction.md). R1b scanner and Actualizer report passed; broader R1 review remains open. First isolated relocation is a draft candidate pending baseline and candidate behavioral CI, with exact selector blob preservation and old-path compatibility. E2 and all root compatibility wrappers remain in place.

### R2a completed; R3a plan relocation — 2026-12-15

PR #914 merged at `cebcd05ec3944dc24502d32053c82b59fac92388`, tree `22ffebf6645d179aeb30dd83dc6abb6ea83f4b97`, identical to its reviewed candidate. Baseline [Tests](https://github.com/robert-kurcina/age-simwar-runner/actions/runs/49742335637) and [bundle](https://github.com/robert-kurcina/age-simwar-runner/actions/runs/49742335751) passed; candidate [Tests](https://github.com/robert-kurcina/age-simwar-runner/actions/runs/49742546059), [bundle](https://github.com/robert-kurcina/age-simwar-runner/actions/runs/49742546121) and [migration audit](https://github.com/robert-kurcina/age-simwar-runner/actions/runs/49742546083) passed. R2a is qualified for its tested scope. Remaining E2 relocation and root compatibility cleanup are explicitly deferred pending exact-path/export and external-consumer qualification; do not block independent documentation-only batches on these. Broader R1 review remains open.

R3a moves the Actualizer plan to [actualizer/PLAN.md](../actualizer/PLAN.md), with only relative link rebasing. The old root path is a navigation-only index retaining section headings and forwarding links; it is not operative plan content. Master plan and READMEs point directly to the authoritative track plan. No research sequencing, code, fixtures or frozen evidence changes. See [R3a migration record](migration/r3a-actualizer-plan.md). Narrative and Strategic plans stay in place until their larger reference surfaces are audited. R3a qualification pending candidate CI and link verification.

### R3b Narrative project home — 2026-12-15

PR #915 merged at `b59ee26e3f8d69ed112a02ff1caa641328f3f8d3`. Its migration audit passed; full Tests and Chat runtime bundle were still running at R3b review. Move the sole Narrative queue and goals assessment to [narrative/PLAN.md](../narrative/PLAN.md) and [narrative/GOALS.md](../narrative/GOALS.md), preserving the body except Markdown destination rebasing, and retain root navigation indexes with all original headings. Update master, README and active governance references; no research or runtime relocation. See [migration record](migration/r3b-narrative-plans.md). Full CI and consumer review remain gates; unknown machine readers of old root plan paths must switch. Strategic plan remains at root pending R3c.

### R3c Strategic project home — 2026-12-15

PR #916 merged at `2db628a5c1788763eaf366950fefb417a9210a9b`. The [R3b migration audit](https://github.com/robert-kurcina/age-simwar-runner/actions/runs/49743916936) passed; downloaded artifact 16972588950 was SHA-256 verified. It scanned 1,066 files with zero AST parse errors and identified plan references in documents and the scanner, not executable runtime/test files in its supported scan scope. R3a Tests passed; R3a bundle and R3b behavioral CI were still running at review. Move the sole Strategic plan to [strategic/PLAN.md](../strategic/PLAN.md), preserving text except relative Markdown link destinations. Retain old root heading index and update active cross-track and Strategic procedure links. See [R3c record](migration/r3c-strategic-plan.md). All three project homes now exist in the candidate. No runtime moves or change to the deferred Grand Tactical gate. Next: qualify R3c, review track research/document relocations and R4 candidate consumers in bounded batches; do not presume broader R1/R2/R3 completion.

### R3d research relocation preflight — 2026-12-15

PR #917 merged at `05f4eacc63b6c5868d1c244d86910e41201c69f0`; migration audit succeeded, full behavioral checks pending at review. [R3d preflight](migration/r3d-research-preflight.md) and [exact proposed map](migration/r3d-narrative-research-map.tsv) enumerate all 63 Narrative research blobs and extend the existing audit to preview incoming and internal Markdown link dependencies. No research moved in this preflight. No Strategic research subtree exists at the root. Next apply the map in one bounded evidence-preserving batch only after reviewing actual reference output and required regressions.

### R3e Narrative research relocation — 2026-12-15

PR #918 merged at `6062f15143308f5e456f03af1519c3ad06dc1e72`. Preflight artifact verified: 197 candidate links, 40 required rebases, no baseline missing targets, zero Python parse errors. All 63 research blobs retain exact identities and modes under [Narrative research](../narrative/_research/README.md); former README preserved as historical-index.md, with a new navigation README. [Executed map](migration/r3e-narrative-research-moves.tsv) and [evidence record](migration/r3e-narrative-research-relocation.md) distinguish current and historical paths. Shared research root remains for cross-track material; no Strategic research scaffold. No changes to research conclusions, priority, runtime or historical receipts. Candidate and outstanding baseline CI remain gates. Next review track-owned docs and R4 configuration/test dependencies; broader R1 and R2b still open.

### R3f Strategic operative documentation — 2026-12-15

PR #919 merged at `cf59b24cd65278e9f3cceb8f0ec7841ffd6dcc01`, with candidate migration audit passed and behavioral checks outstanding at review. [R3f record](migration/r3f-strategic-docs.md) and [path map](migration/r3f-strategic-docs.tsv) move four operative documents to `strategic/docs/` while retaining old heading/anchor indexes and rebasing active consumers. No frozen evidence or runtime changes. Candidate CI and executable-reference review remain required. Next bounded batch: Narrative operative documentation; broader root docs classification, R4 and R2b remain open.

### R3g Narrative operative documentation — 2026-12-15

PR #920 merged at `a8eff2f33444f8c2b10efa6a5abfeeac6c8fa707`; its migration audit passed, behavioral CI outstanding at inspection. [R3g record](migration/r3g-narrative-docs.md) and [path map](migration/r3g-narrative-docs.tsv) move eight operative documents into `narrative/docs/`, preserving old heading indexes and updating active consumers. Shared governance stays in 00_Meta. No experimental behavior or historical research changes. Next R3h remaining documentation classification, then R4 path/discovery/replay qualification. Broader R1 and R2b remain open.

### R3h root documentation disposition and R4 transition — 2026-12-16

PR #921 merged at `0381c5551e9628986060506924984eb1ddbb7358`; candidate Tests, Chat runtime bundle and migration audit all passed. [R3h disposition record](migration/r3h-root-docs-disposition.md) and [pinned manifest](migration/r3h-root-docs-disposition.tsv) classify all 461 eligible baseline root documentation files at path level, with explicit confidence and handling; see the [documentation index](README.md). Distinct authoritative track homes are established. Physical relocation of mixed historical material is not a prerequisite for R4; preserve existing paths until scoped source-pin, authority and consumer review. Proceed with Actualizer test ownership first, with fixture-path, exact discovery and compatibility verification; then review framework/campaign/scenario/candidate dependencies. R1 broader review and R2b remain open; no source or historical evidence moved in R3h.

### R4a Actualizer test ownership — 2026-12-16

PR #922 merged at `60e14580cd60f38dee1762e12ce6449dff4c0f60`; its migration audit passed and full CI remained outstanding at inspection. [R4a record](migration/r4a-actualizer-tests.md) relocates the single Actualizer suite to `actualizer/tests/cases.py`; `tests/test_actualizer.py` is a thin discovery and explicit-invocation adapter, not a duplicate implementation. The fixture path is rebased. Canonical module is deliberately outside the default `test*.py` pattern while the legacy adapter exists, retaining both root and tests-only discovery. Scoped CI compares actual baseline and candidate test IDs with explicit mapping, verifies nine Actualizer tests exactly once, and runs canonical/legacy commands. Existing Tests and Chat runtime bundle gates remain unchanged. No runtime, fixture or experimental changes. Next R4b: framework and campaign registry dependency inventory.

### R4b framework/campaign preflight — 2026-12-16

PR #923 merged at `75b275feb612b326e66baddd0458f115ec9cf4d8`; R4a discovery audit passed with 1,251 tests and nine Actualizer cases once under each discovery mode. Full behavioral CI still pending at review. [R4b preflight](migration/r4b-framework-campaign-preflight.md) and [proposed map](migration/r4b-framework-campaign-map.tsv) identify 46 candidate source blobs and actual catalog/loader/source-identity constraints. Add an executable public source/opening contract snapshot to the existing audit. No framework, campaign or runtime relocation until its artifact is reviewed; preserve logical source identifiers and exact replay rather than mechanically rewrite path strings. R4c remains separate.

### R4b1 Strategic framework relocation — 2026-12-16

PR #924 merged at `dc9edfa0bca59d362a4d9607fdb27a2bf466953d`; source contract audit and Tests passed, bundle outstanding at inspection. [R4b1 record](migration/r4b1-strategic-frameworks.md) and [executed map](migration/r4b1-strategic-framework-moves.tsv) move only the two Strategic framework JSON blobs byte-identically. Active presentation consumers now point to the canonical location. Candidate audit requires exact prior public source-contract report hash; full behavioral CI remains a gate. No source identities or adjudication changed. Direct old external file paths are not preserved; no executable readers were identified. Next inspect and relocate Mythos frameworks without changing logical library identifiers; remaining campaign/source compatibility qualification remains open.

### R4b2 Mythos framework relocation — 2026-12-16

PR #925 merged at `37db76280156b269bec9674b59e985128c0baeef`; candidate Tests, Chat runtime bundle and source-contract audit all passed, exact R4b report SHA-256 reproduced. [R4b2 record](migration/r4b2-mythos-frameworks.md) and [executed map](migration/r4b2-mythos-framework-moves.tsv) move seven Mythos framework blobs byte-identically. Two runtime library reads and one test fixture path are rebased; the existing logical library validation and historical provenance remain unchanged. Installed engine fingerprint changes as expected from the loader edit; do not rewrite historical pins. Candidate exact source-contract, full Tests and bundle gates remain required. All nine framework files are now colocated in the candidate. Campaign paths and source identity compatibility remain to be qualified.

### R4b3 Narrative campaign relocation — 2026-12-16

PR #926 merged at `0610e17ef54b50a83dea30d71460aef1f07e3da4`; source-contract audit reproduced the original SHA-256, full behavioral checks pending at inspection. [R4b3 record](migration/r4b3-narrative-campaigns.md) and [executed map](migration/r4b3-narrative-campaign-moves.tsv) move 32 Narrative campaign blobs without changes. Shared catalog discovery retains historical ordering and explicit relocated roots; stale legacy Narrative manifests fail closed. Two structural regression cases added. Source-contract parity, full Tests and offline bundle remain gates. Civic Recovery remains at its original shared path pending ownership decision. Next R4b completion and R4c input dependency review.

### R4b4/R4c shared campaign disposition and scenario preflight — 2026-12-16

PR #927 merged at `4c6e588dc0254bdafbe0fda7dc3f7ac2cfdd4dbf`; Tests and exact source-contract audit passed, bundle outstanding at inspection. [R4c record](migration/r4c-scenario-candidate-preflight.md) closes the physical R4b disposition by retaining Civic Recovery as a shared public example: 41 relocated track-owned files and five intentionally retained. The [scenario/candidate map](migration/r4c-scenario-candidate-map.tsv) inventories 56 files and adds a public per-perspective opening contract audit while preserving the prior R4b report. No source inputs moved in this preflight. Next inspect artifact and consumers before applying coherent R4c group moves; no change to experiment sequencing or source authority.

### R4c1 Strategic qualification relocation — 2026-12-16

PR #928 merged at `24b99cda04a7dd5f7e526b96b00d3433d1c77b8a`; preflight Tests and audit passed. [R4c1 record](migration/r4c1-strategic-qualification.md) and [move map](migration/r4c1-strategic-qualification-moves.tsv) relocate the 12 qualification JSON blobs unchanged. Locally verified public archive, ran 58 affected tests successfully, and reproduced both R4b and R4c report hashes exactly. Candidate CI enforces both prior hashes, Tests and bundle gates. Next SH44SER and Great War groups, with explicit review of public path metadata and direct consumers; candidate/admission records remain separate.

### R4c1 repair — 2026-12-16

PR #929 merged at `6dbe3288782155b23212ef1c5c1a0b1d6389966e` with source-contract audit passed but Tests and offline bundle failed: three Strategic Agent Pilot tests referenced the removed qualification path through a split-component runtime expression. [Repair record](migration/r4c1-qualification-pilot-repair.md) rebases that expression only, adds a targeted obsolete-path audit gate, retains both exact report hashes, and requires full regression and offline bundle qualification. Local focused repair tests passed; candidate checks outstanding. Do not proceed to SH44SER/Great War relocation until full repair qualification passes.

### R4c2 bundled Strategic scenarios — 2026-12-16

PR #930 merged at `baf95efe4c236b15b4f4a23875a3f1913fac9158`; repair audit and Tests passed and local full suite passed 1,253/1,253, repair bundle still running at review. [R4c2 record](migration/r4c2-bundled-strategic-scenarios.md) and [move map](migration/r4c2-bundled-strategic-moves.tsv) relocate 16 files (14 exact blobs, two README command-path edits). Local 61 focused tests passed; R4c hash unchanged, R4b only strategic catalog digest changed due to three verified navigation strings. CI checks new explained R4b checksum, original R4c checksum, obsolete path guard, full Tests and both public bundles. No new admission or experiment changes. Next standalone fixtures and Narrative candidate inputs.

### R4c3 remaining candidate and fixture disposition — 2026-12-16

PR #931 merged at `30a1df150c8331bbd21ba178baa006a4ea1c74f2`; Tests and audit passed; bundle outstanding at inspection. [R4c3 record](migration/r4c3-candidate-fixtures.md) and [move map](migration/r4c3-candidate-fixture-moves.tsv) relocate 23 exact blobs (21 Narrative candidate files, two Strategic fixtures), rebase 27 test modules, and retain five shared examples. Local 37 focused tests passed and both source-contract checksums reproduced; larger focused run timed out. Candidate full Tests and bundle plus both hash gates remain required. R4c physical disposition complete in candidate (51 relocated, five shared retained); R4d test ownership next. No changes to native logic or source authority.

### R4d1 test ownership pilot — 2026-12-16

PR #932 merged at `cbda227f653d55f4d168ca1ce70edc00f77545c6`; all candidate Tests, bundle and audit gates passed. [R4d1 record](migration/r4d1-test-ownership.md) and [module map](migration/r4d1-test-module-map.tsv) establish the 240-module inventory and a six-module, 42-case Narrative/Strategic relocation pilot. Local discovery parity 1,253/1,253 under both discovery modes, canonical plus admission 46/46 and legacy 42/42 passed; both source hashes unchanged. Root adapters preserve explicit commands and helpers without duplicate discovery. Full candidate CI remains required. Review 233 remaining root modules for ownership/dependency clusters before further moves; shared tests remain shared.

### R4d2 dramatic and Strategic test ownership — 2026-12-16

PR #933 merged at `b8f11b7029b7cd10f1bd38a0a3c90dcbeecc16c2`; its audit confirms exact 1,253-case discovery parity. [R4d2 record](migration/r4d2-dramatic-strategic-tests.md) and [cumulative module map](migration/r4d2-test-module-map.tsv) relocate 16 more modules (83 cases). Local canonical/legacy tests 83/83 each; both discovery modes retain 1,253 cases and both source hashes remain exact. Cumulative mapped 22 modules, 125 cases, plus nine Actualizer cases. Record Python 3.13 SQLite resource warnings separately; no runtime change. Full regression and bundle gates remain required. Review remaining 217 root modules for track ownership or shared retention; R6 adapter disposition remains open.

### R4d3 native gameplay and Prime test ownership — 2026-12-16

PR #934 merged at `ee72e38ad3cd485142734c53a9b0dac1df2db7f9`; Tests and migration audit passed, offline bundle still running at inspection. [R4d3 record](migration/r4d3-native-prime-tests.md) and [cumulative map](migration/r4d3-test-module-map.tsv) relocate 28 Narrative modules; 27 implementation blobs unchanged, one fixture-root rebase. Preserve root adapters and existing cross-test helper imports. CI must verify implementation byte parity, exact discovery, canonical/legacy execution, source-contract hashes, full Tests and offline bundle. Cumulative 50 mapped track-owned modules plus Actualizer, 189 remaining ownership reviews. No runtime change. Next Strategic rehearsal and decision-cycle suites and remaining Narrative Prime/helper review.

### R4d4 Strategic rehearsal and decision-cycle test ownership — 2026-12-16

PR #935 merged at `9043449406c12d1575a94d89a508c0cb164832be`; migration audit passed, Tests and bundle still running at inspection. [R4d4 record](migration/r4d4-strategic-cycle-tests.md) and [cumulative map](migration/r4d4-test-module-map.tsv) relocate 16 Strategic modules, one unchanged blob and 16 fixture-root rebases across 15 modules. Preserve helper imports, legacy adapters, source and assertions. Candidate CI checks exact implementation parity except reviewed roots, discovery, focused canonical/legacy suites, both source hashes, full Tests and bundle. Cumulative 66 mapped track modules plus Actualizer, 173 remaining ownership reviews. Next remaining Narrative Prime and physical groups, Strategic rehearsal helpers and shared disposition.

### R4d5 Narrative Prime, physical and Fear regression ownership — 2026-12-16

PR #936 merged at `29ff39dbbbb72ae21dbf047809b8dc1fa42bf69a`; #935 audit passed, other #935 and #936 checks outstanding at initial inspection. [R4d5 record](migration/r4d5-narrative-prime-physical-tests.md) and [cumulative map](migration/r4d5-test-module-map.tsv) relocate 24 Narrative modules (23 exact blobs, one fixture-root rebase). Preserve helper imports and frozen qualification script paths. CI verifies exact implementation parity except reviewed root, discovery, both focused invocations, source hashes, full Tests and bundle. 90 mapped track modules plus Actualizer; 149 remaining ownership reviews. No runtime or assertion changes. Next Strategic rehearsal helpers and remaining Narrative/shared-engine disposition.

### R4d6 Strategic rehearsal and institutional regression ownership — 2026-12-16

PR #937 merged at `504f2cf1fe7f2d6cea54832ae1119c202ceafe1b`; all nine #935–#937 Tests, migration audit and bundle gates passed. [R4d6 record](migration/r4d6-strategic-rehearsal-tests.md) and [cumulative map](migration/r4d6-test-module-map.tsv) relocate 16 Strategic modules (four exact blobs, thirteen fixture-root rebases across twelve modules). Preserve Conflagration helpers, Agent Pilot gate and root adapters. CI verifies bytes, discovery, focused invocations, source hashes, full Tests and bundle. Cumulative 106 mapped track modules plus Actualizer, 133 remaining ownership reviews. Next Narrative Crucible, Pivoton and scenario integrations, then shared-engine disposition.

### R4d7 Narrative Crucible, Pivoton and scenario integration regression ownership — 2026-12-16

PR #938 merged at `ad25cf0206a2eec9d6e3b519dbc8736753afc747`; its three verification gates were still running at initial inspection. [R4d7 record](migration/r4d7-narrative-integration-tests.md) and [cumulative map](migration/r4d7-test-module-map.tsv) relocate 24 Narrative modules (22 exact blobs, two fixture-root rebases). Preserve assertions, runtime, source data, helpers and legacy adapters. CI checks exact implementation parity except reviewed roots, discovery, focused invocations, both source hashes, full Tests and bundle. Cumulative 130 mapped track modules plus Actualizer; 109 remaining ownership reviews. Next remaining Narrative/Strategic ownership and shared-engine disposition, then R5 runtime dependency analysis.

### R4d8 remaining track-owned regression clusters — 2026-12-16

PR #939 merged at `972aa0ac7f3a15fca8786a983e0de327b8545619`; previous outstanding behavioral gates remain prerequisites. [R4d8 record](migration/r4d8-track-test-ownership.md) and [cumulative map](migration/r4d8-test-module-map.tsv) relocate 45 modules (38 Narrative, seven Strategic; 38 exact blobs, seven root rebases). Preserve runtime, assertions, helper imports and root adapters. CI checks bytes, discovery, both focused invocations, source hashes, full Tests and bundle. Cumulative 175 track modules plus Actualizer; 64 remaining explicit ownership reviews. Next R4d9 shared/mixed/track and migration-guard disposition; R5 runtime dependency analysis thereafter.

### R4d9 final test ownership disposition — 2026-12-16

PR #940 merged at `4127a376dd0584bed51d623692ce0c6c4a06431f`; outstanding predecessor and candidate verification remain prerequisites. [R4d9 record](migration/r4d9-test-ownership-closure.md), [cumulative map](migration/r4d9-test-module-map.tsv) and [complete disposition](migration/r4d9-test-disposition.tsv) relocate 23 remaining track-owned modules (16 Narrative, seven Strategic; 13 exact blobs, ten root rebases), and explicitly retain 41 root suites. All 240 original modules have one disposition: 144 Narrative, 54 Strategic, one Actualizer, 41 retained. No runtime or assertion changes. CI checks bytes, discovery, focused invocations, source hashes, complete disposition, full Tests and bundle. R4 physical work complete in candidate; qualification contingent on merge and all gates. Next R5a runtime dependency and export inventory; R1 broader review and R2b entry-point disposition integrated with R5/R6. R6 compatibility retirement and final gates remain open.

### R5a runtime dependency inventory — 2026-12-16

PR #941 merged at `4cb52dc11de996314c50e8417a3547eefff4422c`; all #940 and #941 verification gates passed. R4 qualified. [R5a record](migration/r5a-runtime-dependencies.md) establishes an executable static runtime/import and consumer inventory; [target architecture](assets/age-target-architecture.svg) is linked from the root README. No runtime moved. Review the generated audit artifact, cross-track dependencies, dynamic paths, package cycles and source/export contracts before choosing R5b. R1 residual consumer review and R2b entry-point disposition remain integrated with R5/R6.

### R5a2 runtime ownership and boundary review — 2026-12-16

PR #942 merged at `c26b3dfec464ffe6fa52a4fcb87e1dd6ce640fb5`; all three gates passed. Verified audit artifact 17036600784 and source bundle 17035887259; audit tree equals merged main. [R5a2 record](migration/r5a2-runtime-ownership.md) and [210-module baseline ownership ledger](migration/r5a2-runtime-ownership.tsv) record all candidate/retention dispositions. Eight static cycle groups, 51 cross-track seed-reached modules and 30 outside current seeds; reachability is not ownership. No runtime changes. First R5b seam: extract exact existing runner save and canonical digest primitives, preserve the distinct Mythos digest and legacy imports; review source/catalog/model transport boundaries separately. R5b/c remain conditional on replay, dependency and bundle qualification.

### R5b1 shared persistence extraction — 2026-12-16

PR #943 merged at `c938b1b4531cda07711305bebaeb6016190791ac`; all gates passed. [R5b1 record](migration/r5b1-shared-persistence.md): extract exact runner digest/save into shared persistence, retain legacy exports and the distinct Mythos digest, rewire three reviewed primitive-only callers. Five new shared tests; 180 targeted tests passed in extracted local candidate and both representative saved replay checkpoints matched baseline bytes. CI repeats exact bodies, baseline replay, targeted tests, dependency audit, full Tests and bundle. Other indirect runner dependencies remain; next R5b2 source/compiler and participant boundaries.

### R5b2 shared pinned-source inputs — 2026-12-16

PR #944 merged at `bb191e31e993a468e9bdb7c028d045dfdcbdb725`; all three gates passed. [R5b2 record](migration/r5b2-shared-source-inputs.md): extract six exact pin/JSON/reference helpers into shared source_inputs, retain compiler and root compatibility, redirect seven reviewed callers. 200 targeted local tests passed; both representative checkpoints match baseline under fixed Python hash seed. Pre-existing unordered Narrative dictionary serialization noted separately; no persistence changes. CI repeats exact bodies, seeded parity, full Tests and offline bundle. Next catalog/profile and model transport seam review.

### R5b3 shared catalog and model transport — 2026-12-16

PR #945 merged at `25342add154e3c8590a58aae77ab01ca3f9d215d`; audit passed and behavioral gates were outstanding at initial inspection. [R5b3 record](migration/r5b3-shared-catalog-transport.md): extract exact manifest discovery and loopback transport definitions, preserve legacy exports, keep scenario-profile dispatch and Strategic orchestration. 221 targeted tests passed locally; five strengthened contract tests pass, exact definitions and seeded replay/catalog/profile bytes match baseline. Narrative game/Crucible fresh import no longer loads five previously reached Strategic modules. CI repeats checks, dependency scan, Tests and offline bundle. Next review graph and qualify coherent Narrative runtime relocation; no claim of complete execution-path independence.

### R5c1 coherent Narrative runtime relocation — 2026-12-16

PR #946 merged at `7ccb3a2ec30faf4f0035f297293da4cbd912e974`; all three gates passed. [R5c1 record](migration/r5c1-narrative-runtime.md) and [111-path move map](migration/r5c1-runtime-moves.tsv) relocate Mythos, seven Prime JSON assets and Crucible to narrative/runtime; 30 exact blobs, 80 namespace-only rewrites, one reviewed admission-fingerprint adjustment. Preserve canonical/legacy submodule identity, root and -m commands, historical admissions and all authored IDs. Dependency scanner seeds canonical package and classifies legacy aliases separately. Local targeted tests, seeded replay/catalog/profile and source/scenario contracts pass. Candidate full tests and offline bundle required. Next R5c2 Strategic runtime boundary and coherent relocation; R6 legacy retirement still open.

### R5c2 coherent Strategic runtime relocation — 2026-12-16

PR #947 merged at `360cc83265b82521f47fb5685a8203d12623550d`; all three gates passed. [R5c2 record](migration/r5c2-strategic-runtime.md) and [65-path move map](migration/r5c2-runtime-moves.tsv) relocate 58 Strategic candidates and seven reviewed former mixed holds after R5b. Ten exact blobs, 55 import-only rewrites, canonical package initializer; 65 legacy submodule aliases and 22 module CLI commands preserved. Shared primitives/facades stay in age_runtime. Admission fingerprint covers both installed track packages; historical identity retained. Local targeted and ownership tests, seeded replay/catalog/profile and frozen source hashes pass; no direct canonical cross-track or legacy import edges. Full local regression discovery passed: 1,274 tests in 201.972s. Candidate CI/full offline qualification remains required. Next R5d consolidated authority and export qualification, then R6 consumer/compatibility review.


### R5d consolidated runtime architecture — 2026-12-16

PR #948 merged at `ea5122593df662a997276d78971ac46725b8cd25`; all three gates passed. Verified audit and source bundle checksums and tree identity. [Consolidated record](migration/r5d-consolidated-architecture.md), [215-module canonical ownership ledger](migration/r5d-runtime-ownership.tsv), and [compatibility disposition](migration/r5d-compatibility-disposition.tsv) establish closure candidate and residual R6 consumers. Add permanent boundary guard; no runtime changes. R6a migrates live audit/test consumers while preserving explicit compatibility tests and frozen evidence; R6b/c retain supported public surfaces unless replacement or accepted break is qualified, then final replay/export/cleanup. No forced deletion of all aliases.

### R6a1 canonical audit consumers

PR #949 merged at `53c8e1e9abb37bcae1ba8b5eafe693b8274bef67`; all three gates passed. R5 qualified. [R6a1 record](migration/r6a1-canonical-audit-consumers.md): switch both active source/scenario auditors to canonical imports, preserve shared profile, add permanent audit-consumer and frozen report checks. No runtime/test changes. Candidate CI required. Next migrate ordinary regression consumers, preserving explicit compatibility witnesses.

### R6a2 regression consumer migration

PR #950 merged at `f37098ef5719fcfff10c33b98b21de5df85429ea`; all three gates passed. [R6a2 record](migration/r6a2-canonical-regression-consumers.md): migrate 223 ordinary regression consumers to canonical runtime imports, preserve explicit compatibility witnesses and complete discovery. No runtime or source changes. Candidate CI required; next R6b compatibility/guard disposition, then R6c closure.


### R6b compatibility and migration-gate disposition

PR #951 merged at `d6c4762b9fa7a8fbc48fdbfcd27818428017b933`; remote compare against its head reports no changed files. Local full regression 1,274/1,274 passed, Tests, migration audit and offline bundle all succeeded. [R6b compatibility review](migration/r6b-compatibility.md) and [185-path disposition](migration/r6b-compatibility-disposition.tsv) retain supported aliases, root interfaces, legacy discovery, Masked Direction and frozen E2. Retire 12 branch-only audit steps; preserve original workflow bytes in the Tombstone and all permanent gates. Remove the spurious fixed Narrative runtime module-count constraint while retaining its historical alias witness. Candidate qualification and final R6c replay/discovery/export remain required.


### R6c final structural qualification — 2026-12-17

PR #952 merged at `238babfdb0b7f558fd9ffe2a68fa95588dd70c40`; all three CI gates passed. [Final qualification and handoff](migration/r6c-final-qualification.md) records the actual CI artifact checksums, verified public source and ownership, exact seeded replay/catalog output, identical discovery and compatibility identities, and remaining limitations. No runtime, fixture, policy or research change in this closure candidate. After this documentation-only PR merges with all gates passed, R0–R6 structural maintenance is closed; subsequent development follows the existing independent track plans. Supported compatibility surfaces remain an ongoing obligation, not an unfinished retirement queue.

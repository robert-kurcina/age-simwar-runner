# R1a — pinned path inventory and command-surface review

Baseline: main commit `37beca0370085c584a340393fe1f1e7cef5182a6`, tree `58879ae3c3cf815193e40902b1e2bf2ceb2ed9a2`, inspected 2026-12-15. GitHub recursive tree returned `truncated: false`. [Path inventory](r1-baseline-paths.tsv) enumerates all 1,104 tracked blobs with their original Git blob identifiers, provisional ownership, disposition and (where evident) candidate destination. This is a pinned snapshot, not a live manifest; new migration records are deliberately absent.

## Scope and interpretation

R1a covers path inventory and the verified command surface below. R1 remains open until dependency/consumer review and baseline execution are complete. No path is approved for relocation by this inventory alone. Ownership based on path is provisional, and neither a candidate destination nor a shared-or-track review label constitutes a proven import or runtime boundary. Frozen evidence retains bytes and original reference semantics; relocation is contingent on evidence review. Only retired path metadata was enumerated; no Tombstone contents were read.

| Provisional classification | Blobs |
| --- | ---: |
| Repository / governance | 25 |
| Narrative | 106 |
| Narrative runtime candidate | 110 |
| Strategic | 3 |
| Actualizer | 12 |
| Grand deferred | 1 |
| Retired | 4 |
| Runtime shared-or-track review | 102 |
| Compatibility review | 14 |
| Scenario/campaign consumer review | 40 |
| Research owner review | 1 |
| Document/test owner review | 686 |
| Total | 1,104 |

There are 111 candidate destinations; uniqueness and absence of collisions against the pinned tree were checked. Many documents and tests are deliberately unresolved rather than assigned by keywords. Review them in bounded groups by actual consumer and purpose. Preserve shared mechanisms at their existing import paths until R5 evidence warrants otherwise. Do not treat the inventory as gameplay or GM guidance.

## Root compatibility surface (all 14 wrappers read from pinned revision)

| Existing entry point | Actual implementation | Verified CI caller |
| --- | --- | --- |
| browser_play.py | age_runtime.interfaces.browser_play | not established |
| campaign.py | age_runtime.core.campaign | Tests |
| chat_handoff.py | age_runtime.core.chat_handoff | Chat runtime bundle |
| comparison.py | age_runtime.core.comparison | not established |
| continuity.py | age_runtime.core.continuity | not established |
| demo.py | age_runtime.examples.demo | Tests |
| game.py | age_runtime.mythos.game | Chat runtime bundle |
| interpretation.py | age_runtime.interfaces.interpretation | not established |
| library_service.py | age_runtime.examples.library_service | Tests |
| play.py | age_runtime.core.play | Chat runtime bundle |
| private_play.py | age_runtime.core.private_play | not established |
| runner.py | age_runtime.core.runner | Tests |
| source_compiler.py | age_runtime.core.source_compiler | not established |
| visualization.py | age_runtime.interfaces.visualization | not established |

Most wrappers dispatch main on direct execution and alias the module for imports. demo uses runpy on direct execution; visualization is an alias only. Do not replace these indiscriminately with thin command scripts. Unknown CI caller means not established, not unused; external clients and tests may import these aliases.

## R2 candidates and blockers

- `tools/masked_direction.py` is Narrative-specific, confirmed by direct Mythos imports and its documented `python -m tools.masked_direction` invocation. Candidate: `narrative/scripts/masked_direction.py`. Review all imports, module invocations and evidence references before choosing compatibility strategy.
- `tools/run_e2.py` is a frozen private E2 runner. Its `ROOT = Path(__file__).resolve().parent` and job/host-manifest files require a specific layout audit. Its candidate location is not permission to move; defer until its export/copy behavior and private inputs are accounted for. Never inspect or export private job contents for this migration.
- Tests CI uses Python 3.10 and 3.12, unittest, runner/demo/library/campaign smoke commands. Bundle CI uses root play/chat_handoff/game and the great_war module, public catalog, exact handoff restoration and private/Tombstone exclusion checks. Existing workflows remain unchanged.
- Keep all 14 root compatibility entry points during initial R2. Do not create empty project directories, split runtime, or modify experimental instructions in R1.

## R1b — local dependency and baseline gate

Run against a clean local checkout of the pinned baseline (or an isolated worktree). Record the actual commit, outputs, exit status and discovered tests; no inference calls. These are starter commands, not a complete dependency analysis. All grep searches exclude Tombstone paths. No private scenario or job content should be collected. A grep exit code of 1 means no matches, not a passed migration gate.

```sh
git rev-parse HEAD
git status --short
git ls-tree -r HEAD > /tmp/age-r1-tree.txt
git grep -n -E 'tools[./](masked_direction|run_e2)|masked_direction\.py|run_e2\.py' HEAD -- . ':!_tombstone/**' ':!private/**' ':!tools/simwar/**'
git grep -n -E '(^|[[:space:]])(from|import)[[:space:]]+(browser_play|campaign|chat_handoff|comparison|continuity|demo|game|interpretation|library_service|play|private_play|runner|source_compiler|visualization)([[:space:].,]|$)' HEAD -- '*.py' ':!_tombstone/**' ':!private/**' ':!tools/simwar/**'
git grep -n -E '(browser_play|campaign|chat_handoff|comparison|continuity|demo|game|interpretation|library_service|play|private_play|runner|source_compiler|visualization)\.py|__file__|importlib|run_module|unittest discover' HEAD -- . ':!_tombstone/**' ':!private/**' ':!tools/simwar/**'
python -m unittest discover -v
python -m actualizer --help
```

Review matches for active vs frozen references, actual import resolution (including relative imports, dynamic imports, path-building and glob/discovery), CLI callers and packaging/export placement. Also inventory Markdown links and JSON relative paths for the specific batch. Use both existing workflow files as executable baseline specifications, including Python 3.10/3.12 and extracted-bundle checks; record unavailable environments. Preserve existing Actualizer report invocation from its README. These commands do not prove absence of dynamic or external consumers. Preserve aliases unless compatibility or explicit breaking-change approval is established.

The remote connector provides the complete tree and direct file reads, but this session cannot clone GitHub or execute the checked-out suite. No full consumer scan, baseline test run or CI parity claim is made. The next increment is R1b, focusing on the first small R2 batch, then completing inventory review before any later relocation. Reconcile any intervening changes to the baseline first.

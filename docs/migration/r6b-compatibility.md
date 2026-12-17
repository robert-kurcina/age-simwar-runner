# R6b — compatibility and migration-gate disposition

Baseline main `d6c4762b9fa7a8fbc48fdbfcd27818428017b933`; #951 head `66939216ab498114e63b4686e4ea11dd4ce52cbd` compares with zero changed files. Local full regression: 1,274 passed in 181.422 seconds. Tests 50001951863 and migration audit 50001951781 and offline bundle 50001951861 all succeeded. No change to runtime/source/gameplay or research scope.

## Retained compatibility

The [185-path disposition](r6b-compatibility-disposition.tsv) resolves the R5d pending consumer review. Retain 168 legacy runtime aliases and one legacy package namespace, 14 public root import surfaces (13 also executable commands), one Masked Direction alias, and one frozen E2 host runner. These are compatibility contracts, not canonical implementation owners. Static dependency inventory has no canonical legacy imports and zero errors. Four reviewed test suites and three historical evidence scripts still reference legacy namespaces; dynamic identity and CLI witnesses remain. External, dynamic, and historical consumers cannot be ruled out by static inspection; no breaking removal is authorized. Preserve original bytes for all 185 surfaces.

Prefer canonical imports for new implementation and ordinary regression work:

| Purpose | Canonical namespace or command from project root |
|---|---|
| Narrative gameplay | `python -m narrative.runtime.game` |
| Narrative admission | `python -m narrative.runtime.admission` |
| Narrative Crucible | `python -m narrative.runtime.crucible_local` |
| Masked Direction | `python -m narrative.scripts.masked_direction` |
| Strategic playback and runner | `python -m strategic.runtime.play`, `python -m strategic.runtime.runner` |
| Strategic private playback and campaigns | `python -m strategic.runtime.private_play`, `python -m strategic.runtime.campaign` |
| Strategic browser, handoff, comparison, continuity, source compilation | `strategic.runtime.browser_play`, `chat_handoff`, `comparison`, `continuity`, `source_compiler` (same prefix; use `python -m`) |
| Strategic visualization | `strategic.runtime.visualization` (import; root wrapper is also import-only) |
| Shared primitives and interfaces | `age_runtime.core` and `age_runtime.interfaces` canonical modules from R5d ledger; e.g. `age_runtime.core.persistence` and `age_runtime.core.source_inputs` |
| Examples and shared interpretation | `python -m age_runtime.examples.demo`, `python -m age_runtime.examples.library_service`, `python -m age_runtime.interfaces.interpretation` |
| Independent Actualizer | `python -m actualizer.report` |

Existing documented root commands, old module CLI invocations and imports remain supported. E2's frozen `tools/run_e2.py` placement is retained because host-relative job/manifest lookup has not been replaced. Both migration-labelled tests (E2 preflight and masked Direction) test live retained contracts; do not retire them merely for their names.

## Test discovery and guard disposition

Retain all 199 legacy root discovery adapters (198 mapped track modules plus Actualizer) and the 41 historically retained root suites, as well as the five newer shared/ownership suites. The established test commands are `python -m unittest` and `python -m unittest discover -s tests`; for direct track execution use canonical case modules (e.g. `python -m unittest narrative.tests.cases_actor_local_authority`). No test moves or runtime changes. Narrative alias identity tests now use the pinned R5c1 move map, not the set of all present/future Narrative files. The fixed count describes the historical compatibility set, not a cap on development.

Retire the 12 historical-branch-only gates in the migration audit workflow. Preserve its exact preceding bytes (SHA-256 `b1374583bbd093946bc1012fa90cf657d5bf7877be9fa2e430a269c293d5f69f`) at `_tombstone/.github/workflows/migration-audit.yml` and its original revision above; no active dependency points there. Keep the live workflow filename/name, path triggers, R1 consumer scan, R5 dependency scan and permanent boundary guard, frozen source/scenario reports, Actualizer report, and evidence upload. Keep the R6a2 test-import fence as an ongoing allowlist (not a mandatory exact number of legacy witnesses). Keep full Tests and offline runtime bundle workflows unchanged. Historical test-discovery and pinned-ownership audit scripts and ledgers remain available for R6c qualification; do not run extinct branch snapshots on every future development PR. Historical frozen source hashes remain deliberate review gates, not immutable bans on authorized source evolution.

The next R6c independently qualifies discovery, replay, public export, source/ownership evidence, clean tree and retained surfaces before closing structural migration. No claim of external-consumer absence or experiential qualification.


## Candidate local verification

Executed all five remaining audit workflow shell steps successfully: zero parse/dependency errors, 215 canonical runtime modules, permanent boundary and canonical consumer guards, both frozen report hashes identical, Actualizer report completed. All 29 focused compatibility/ownership tests passed. Both discovery modes retain the exact 1,274 unique test IDs from the R6a2 baseline. All 185 retained compatibility files match the baseline bytes; the archived workflow is excluded from the public Git archive. Full candidate regression and offline bundle are CI requirements.

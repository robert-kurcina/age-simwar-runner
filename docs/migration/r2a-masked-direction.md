# R2a — masked Direction relocation candidate

## R1b evidence reviewed (2026-12-15 local)

PR #913 merged at `4cea6fd80912a9744b1d10b8ecc475c886f62aea`.
[Audit run 49742208045](https://github.com/robert-kurcina/age-simwar-runner/actions/runs/49742208045) succeeded; artifact 16973331000 downloaded and its SHA-256 independently matched `4164afa64c0a27c916293461cde99a68616bda66f7dbf441300f77922c25bc11`. The actual PR merge checkout was `fe4f0e32502e3e5f1714e505d7a10d2473538ced`, not the final merged main revision. Scanner self-test passed; 1,108 tree entries, four excluded, 49 non-text/nonregular, 1,055 scanned, 190 matching files, zero AST parse errors. Actualizer original/revised Harrow reachable state counts reproduced at 813/3,932.

The artifact identifies a live `from tools import masked_direction` import in tests/test_masked_direction.py:9 and historical commands/links in docs/narrative-v55-masked-dramatic-direction.md:71,75,76. Other occurrences include historical research/plan references, migration records and the scanner itself. Existing historical references are preserved. E2 has an actual path dependency: tests/test_e2_preflight.py:11 loads tools/run_e2.py via importlib from its exact path; the runner also resolves inputs relative to its own file. Leave E2 in place.

Tests run 49741966495 passed at #912's merged revision. At review, #913 main Tests (49742335637) and Chat runtime bundle (49742335751), and earlier bundle 49741966438, were still in progress. The relocation is therefore a draft candidate, not merge-qualified. The broad R1 consumer/ownership audit is not complete; this narrow review cannot prove absence of external or dynamic callers.

## Proposed move

- Original selector blob `4b9447e04405651e548e219916ab0172c2995dd6` retained exactly at narrative/scripts/masked_direction.py; only its path changes.
- Keep tools/masked_direction.py as import alias and CLI forwarding shim. Preserve historical module and direct-file invocation from the checkout. Do not change the selection algorithm, cue text, seed, version, private record, native authority or input/output semantics.
- Establish only the necessary Python package markers. No empty Strategic or runtime directory scaffolding. No existing tests, evidence or historical docs rewritten.
- Add a focused test for alias identity, byte-identical stdout across both module commands and the old direct file command, default cue versus private record, and checkpoint immutability.

Canonical new invocation from repository root:

```sh
python -m narrative.scripts.masked_direction CHECKPOINT --seed 42
python -m unittest tests.test_masked_direction tests.test_masked_direction_migration -v
```

The old `python -m tools.masked_direction` remains supported. Private records remain facilitator-only.

## Required gate before merge

Verify baseline and candidate Tests and Chat runtime bundle success (both existing Python versions and extracted archive), focused tests, identical moved Git blob, and no unexpected path changes. Retain the CI evidence. The original implementation's help/docstring names the historical command intentionally to preserve bytes. External consumers using file hashes, unusual dynamic loading, or module __name__/__file__ introspection may observe the relocation; standard import and command compatibility is the tested contract. Frozen experimental source pins remain bound to their original revisions. No broader R1 closure or authorization for R2b/R3 implied.

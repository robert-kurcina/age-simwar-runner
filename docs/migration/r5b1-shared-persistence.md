# R5b1 — shared persistence extraction

Baseline `c938b1b4531cda07711305bebaeb6016190791ac` (#943 merged); tree `534f5041e8dcf912e5008d3d1eaed6a4ecb2cf63`. #943 migration audit 49877394804, Tests 49877394525 and offline bundle 49877394443 all passed.

## Change

Move the exact existing runner `digest(value)` and `save(path, state)` function bodies to `age_runtime/core/persistence.py`, a standard-library-only module. Runner imports and re-exports both (the root runner alias remains intact). Retain the previous standard-library imports in runner for compatibility; no runtime duplicate implementations. Rewire the three explicitly reviewed primitive-only import sites: Mythos, participants and configuration evidence. Other runner consumers keep their current imports until their own boundary review. Mythos's separate compact-JSON digest is byte-identical. Do not alter canonical JSON serialization, invalid-value behavior, file formatting, atomic replacement, fsync, or cleanup.

## Local qualification

Using the previously verified extracted #942 source bundle (runtime and regression blobs unchanged by #943), applied the candidate changes and five new shared persistence tests in an isolated copy. Python 3.13.5: 180 targeted tests passed (persistence, participants, configuration evidence, chat handoff, runner, Mythos). The new tests cover old import identity, distinct canonical and compact digests, NaN policy, exact write bytes and nested directories, overwrite, invalid JSON and injected replace-failure cleanup, and isolated primitive import without runner or Mythos. The R4d9 disposition remains a historical 240-module baseline; the new persistence suite is intentionally additional coverage.

Verified deterministic replay and byte-for-byte saved checkpoint comparison against the extracted baseline for Strategic demo (initialize/advance/verify) and Narrative Boothbay seed 42 (inspect_docks/verify).
- Strategic checkpoint file SHA-256: a1b379fe7cd5d52dadd03e69a0d1c1db56a9c60af5e326928ecdb0912ce2711a.
- Narrative checkpoint file SHA-256: 492ab7599f3ad64fdabb5df49dbf8d1ed343d0e35a4cbe384c94cf2fafb63fdc.

CI repeats exact function-body checks, both baseline/candidate replay comparisons and targeted tests using pinned #943, plus the runtime dependency audit, full Tests and offline bundle. The new suite adds five cases (expected 1,258, subject to discovery). No claim of full local regression execution.

## Boundary limitations

Narrative still reaches runner through other imports, including source compiler and catalog/profile; the isolated persistence module does not. Do not claim runtime independence. The next R5b2 task is to inspect the actual source-compiler functions/consumers and separate only justified low-level pin/JSON/reference helpers. Preserve all source identity, replay and compatibility paths. No behavior or experiment changes authorized; no generic database authority introduced. SQLite lifecycle issues remain separate.

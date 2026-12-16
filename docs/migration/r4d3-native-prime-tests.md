# R4d3 — Narrative native gameplay and Prime regression ownership

Baseline `ee72e38ad3cd485142734c53a9b0dac1df2db7f9` (#934 merged), tree `f8a873dae22e4b8b4cd9b88a6a274210fdb31971`. At inspection #934 Tests and migration audit passed; Chat runtime bundle 49823602751 was still running. Do not interpret pending checks as passed.

## Scope

Move 14 Narrative native gameplay/qualification modules (including Last Dry Road and Ram Island) and 14 `prime_*` modules. All directly exercise Mythos runtime functionality or its Native/Prime contracts. Reuse 27 original implementation blobs exactly; one native admission module requires its repository root expression to change from parents[1] to parents[2]. Its imports of crossing/local_fact and PROFILES stay unchanged: the former suite retains the legacy adapter, and the latter stays in the root pending portable-profile dependency review. No assertion, fixture data, runtime implementation or experiment changes. Preserve the original root modules as explicit adapters using the existing cases_* convention. Do not claim arbitrary legacy module identity or monkeypatch compatibility.

The [cumulative map](r4d3-test-module-map.tsv) adds 28 mappings to the prior 22; 50 track-owned modules and the separate Actualizer suite are mapped, leaving 189 of the original 240 root modules for review. Additional character/contextual/expressive/interaction/semantic/terse Prime suites and cross-test helpers require a separate dependency review rather than automatic movement.

## Verification gates

Connector-only candidate preparation: implementation blob identities and the single root expression inspected; no local full checkout or runtime execution performed in this session. CI must compare actual discovery of both root and tests-only modes against pinned #934, preserve all 1,253 tests with no missing/duplicate identities, validate all 28 implementation byte comparisons, run canonical and legacy focused suites, reproduce R4b/R4c hashes, pass the full Tests and extracted offline bundle. The declared method count is not a substitute for discovered tests. Review the resulting dependency inventory and discovery artifact before qualification. Preserve the prior SQLite resource-lifecycle observation separately; no repair attempted.

Next: Strategic rehearsal and decision-cycle ownership, and remaining Narrative Prime/physical helpers as appropriate. R5 runtime separation and R6 compatibility cleanup remain open.

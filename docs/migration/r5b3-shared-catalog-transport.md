# R5b3 — shared campaign discovery and model transport

Baseline `25342add154e3c8590a58aae77ab01ca3f9d215d` (#945 merged), tree `bb5098759946187fdcc9381913f8e5e9b184f723`. At initial inspection #945 migration audit 49882280958 passed, full Tests 49882281047 and offline bundle 49882281008 still running. Require all outstanding predecessor and candidate gates before merge.

## Boundary decisions

Extract exact bundled_manifest_paths into core/campaign_catalog.py. Keep campaign.load_campaign, its validation and root CLI unchanged; re-export the original manifest discovery name. Redirect only Mythos game and common scenario_profile to the lightweight read-only catalog. Retain the common scenario_profile facade, including its lazy Great War dispatch; do not split a descriptive contract just to eliminate a legitimate cross-track dispatch.

Extract exact NoRedirect, endpoint and complete_json into interfaces/model_transport.py. Preserve existing explicit model identity, loopback-only HTTP, redirect prohibition, proxy disabling, response limit, timeout/temperature/token request fields and strict JSON parsing. No new remote model access or execution authority. Re-export all three definitions through local_model; retain the existing Strategic proposal/referee/faction orchestration and its patchable complete_json binding. Redirect Narrative crucible_local only. Existing Strategic call and mock sites remain unchanged. Legacy function identity is preserved; arbitrary patching of old low-level globals (e.g. local_model.build_opener) is not guaranteed. No such patch was found in inspected active tests; external consumers are unresolved.

## Local verification

Local isolated candidate uses the verified #942 source bundle plus exact #944 and #945 runtime/test changes; #943 changes no runtime. Compared five touched baseline runtime files against merged #945 Git blob hashes before constructing the candidate. Python 3.13.5: 221 targeted tests passed in 20.311s, including existing loopback HTTP exchange, Strategic inference mocks, Narrative/Strategic regressions and five new shared-interface tests. Strengthened the new import-isolation test to import actual Mythos game and Crucible as well; reran all five new tests successfully. The local candidate's moved and retained function/class definitions match baseline verbatim. Under PYTHONHASHSEED=0 the Strategic and Narrative checkpoint files, public game catalog and Boothbay descriptive profile matched baseline bytes:

- Strategic checkpoint SHA-256 a1b379fe7cd5d52dadd03e69a0d1c1db56a9c60af5e326928ecdb0912ce2711a.
- Narrative checkpoint SHA-256 a7097605736f7f0b27c27520da7b4bcb19b219aabb27553986f5ab2aa54d2463.
- Catalog SHA-256 0c3dd4b011cbe363144c59148d7ad5777a074a52d921aaea5ecc6d7efe072399.
- Profile SHA-256 858b6a8c10b532aaf3a27f4edb64af0e7a113d52fab4061b35275c725205b359.

Fresh import of Mythos game + Crucible in baseline loaded runner, campaign, private_play, player_requests and local_model; candidate loaded none of those five. It also did not eagerly load Great War. This is import isolation for tested entry points, not proof of all execution-path independence. The earlier arbitrary-hash-seed raw serialization variation remains separate.

CI verifies exact definition parity, seeded replay/catalog/profile parity, targeted tests, runtime audit, full Tests and extracted offline bundle. Expected suite count 1,267 subject to discovery. No full suite run locally, no live external LLM inference performed.

## Next

R5b shared seam work has met its local objective. Review the new audit graph and verify CI before selecting R5c1 coherent Narrative package relocation. Preserve canonical Mythos scenario identifiers, source/path roots, legacy import module identities and CLI behavior. Do not introduce duplicated authority, new services or further abstractions without demonstrated need. R5c2 Strategic ownership and R5d cross-track qualification remain conditional; R6 external consumers, entry-point retirement and cleanup remain open.

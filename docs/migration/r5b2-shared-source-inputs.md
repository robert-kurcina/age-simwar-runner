# R5b2 — shared pinned-source inputs

Baseline `bb191e31e993a468e9bdb7c028d045dfdcbdb725` (#944 merged); tree `9aeafde84cc8a80be4d7ab8ca0f9c5ff74bbb8b9`. #944 migration audit 49879713270, Tests 49879713176 and offline bundle 49879713207 all passed.

## Boundary

Move six exact function bodies and CLASSIFICATIONS from source_compiler to shared core/source_inputs.py: unique_pairs, parse_json, git, read_pinned_source, resolve_reference, resolve_evidence. Preserve checked_date and original compiler exports, root alias and CLI. Compiler retains scenario compilation, variation, staleness and main functions; those bodies are unchanged. It imports digest/save from persistence and validate from runner. Preserve connector trust limitations, Git blob SHA verification, source and section SHA-256, duplicate-key rejection, date checks and existing error behavior. No new source authority. Retain the original participant compiler and mixed faction/institution functions rather than split by name.

Redirect seven reviewed primitive-only callers: participants, configuration_evidence, setting_intelligence, local_model, crucible_local, game_map and image_map. Other Strategic and mixed compiler consumers retain original imports. Shared source inputs, participants, configuration evidence and setting intelligence can now load without runner or source_compiler. Other indirect dependencies remain; do not claim independent Narrative runtime.

## Qualification

Local isolated candidate based on the verified #942 extracted source plus exact #944 runtime/test changes. #943 was documentation/workflow only. Python 3.13.5: 200 targeted cases passed in 14.850s; four new tests cover legacy identity, strict JSON, connector byte/provenance validation and tamper rejection, and isolated imports. Six extracted function bodies match baseline exactly. Both representative saved checkpoints matched baseline byte for byte with PYTHONHASHSEED=0. SHA-256: Strategic a1b379fe7cd5d52dadd03e69a0d1c1db56a9c60af5e326928ecdb0912ce2711a; Narrative a7097605736f7f0b27c27520da7b4bcb19b219aabb27553986f5ab2aa54d2463.

**Pre-existing raw serialization instability:** An initial unseeded comparison revealed different insertion order for Narrative inactive_major_attributes and inactive_major_bodies dictionaries. The checkpoint digests use sorted JSON keys; do not change persistence or state construction in this migration. Pin the hash seed for this exact-byte parity test; this does not prove raw byte reproducibility across arbitrary process seeds. Treat ordering as a separate investigation.

CI repeats exact extracted and retained bodies, seeded replay parity, targeted tests, runtime audit, full Tests and offline bundle. Expected test count 1,262, subject to actual discovery. No full local regression run. Old imports preserve function identity, not arbitrary monkeypatching of compiler globals. No existing patches of these helper bindings found in inspected active tests; external callers remain unverified.

Next R5b3: inspect catalog/profile and model transport seams; keep common dispatch interfaces where beneficial. No new abstractions or runtime relocation without qualified dependency evidence. SQLite resource lifecycle warnings remain separate.

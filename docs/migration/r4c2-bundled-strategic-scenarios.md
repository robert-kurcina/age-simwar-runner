# R4c2 — bundled Strategic scenario relocation

Baseline `baf95efe4c236b15b4f4a23875a3f1913fac9158` (#930 merged), tree `4261bbadcc6728ec43c3988fbf66d262b430b58b`. Repair [migration audit 49815632797](https://github.com/robert-kurcina/age-simwar-runner/actions/runs/49815632797) and [Tests 49815632678](https://github.com/robert-kurcina/age-simwar-runner/actions/runs/49815632678) passed. The repaired local public checkout also ran all 1,253 tests successfully (Python 3.13.5, 162.127 s). Repair bundle 49815632594 remained in progress at review. Do not treat that as passed.

## Relocation

Move all 16 files under scenarios/sh44ser and scenarios/great-war into strategic/scenarios, preserving internal inventory-relative paths. [Executed map](r4c2-bundled-strategic-moves.tsv): 14 identical blobs, two README files with current command paths rebased only. Every authored JSON and historical content-review record is unchanged. Rebase explicit bundled catalog and Great War SPEC/guide paths, nine test modules, scenario-contract audit, Conflagration offline instructions, source-compiler guidance and offline bundle workflow. Retain frozen provenance and historical plan references at their pinned revisions; explicit old CLI paths no longer resolve. No additional resolver, duplicate input or change to containment, source admission or game mechanics. Installed engine fingerprint changes; preserve old source pins.

## Exact and explained source parity

Local test on a copy of the repaired offline checkout: 61 tests across ten affected modules passed. Both audits executed. The complete R4c scenario report reproduces its original SHA-256 exactly: `c8f82f5ac0a73177c8643d7815b8f1d0f7802a297170fda988436083eb27601c`. This includes all 31 declared draft perspectives across the three inventories and Great War seed-42 opening plus two observations. No full candidate suite is claimed from this focused execution.

Compare full pre/post bundled_catalog() values: exactly three navigation strings change by prefixing strategic/ (both SH44SER inventory fields and Great War Manafount guide). Each emitted destination exists. No other catalog value changed. The full R4b report differs only at strategic_catalog_digest: old `3bac36b1075eb4dbfbb242b9f982b58fdd854116b542253beb2cba673549f7f4`, new `7908c54cfb83fc30a7a72216b4f420a98b9add6468e31c291b3a8b9cc0f8ba22`. All other R4b fields, including Narrative readiness, resolved sources/openings, profiles and Civic Recovery, match exactly. Old report SHA-256 `6eab0e1bc9e9c044ebfe27ec79ed40ed465935ce62332d38c523ac3bb634cba3`; new report SHA-256 `c2d4fe92fe215876a2fcdc752e192ee4f746c299c80798219d1124744cd3767b`. This is an intentional navigation-only rebaseline, not acceptance of unexplained source drift.

Broaden the existing obsolete-path check to all three relocated Strategic scenario directories, preserving the old flag as an alias. The scanner detects common literal and same-line split-component paths, not arbitrary dynamic code. The standalone great-war-quarterly-boundary.json is not part of this move and is explicitly excluded by the directory-pattern boundary. Existing retired/private exclusions remain.

## Gates

Require both exact report hashes (new R4b navigation-aware checksum; original R4c checksum), obsolete-path audit, full Tests on Python 3.10/3.12 and Chat runtime bundle including standalone Conflagration package. Repair bundle must pass as well. No candidate hosted success claimed at submission. Next: standalone Strategic fixtures vs shared examples, then coherent Narrative candidate/admission group and R4d test ownership.

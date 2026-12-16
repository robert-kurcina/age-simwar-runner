# R4c1 — Strategic qualification inventory relocation

Baseline `24b99cda04a7dd5f7e526b96b00d3433d1c77b8a` (#928 merged). R4c preflight Tests 49812010557 and migration audit 49812010541 passed; the bundle was in progress at the first inspection but its offline source artifact 17006962807 was available and verified. R4b3 candidate full Tests, bundle and audit passed.

## Baseline verification

R4c migration artifact 17005903448 SHA-256 verified: `683a5ba617d00968da5ff18ea381a389766f4a74f6f067fc2f3d2d836d32d12f`. Scanner: 1,163 entries, 4 excluded, 48 nontext/nonregular, 1,111 scanned, zero parse errors. The original R4b report checksum `6eab0e1bc9e9c044ebfe27ec79ed40ed465935ce62332d38c523ac3bb634cba3` is unchanged. R4c scenario report checksum `c8f82f5ac0a73177c8643d7815b8f1d0f7802a297170fda988436083eb27601c` covers 10 draft episodes (31 eligible perspectives) plus the two Great War perspectives. No private content is required.

## Move

Move all 12 JSON files from scenarios/qualification/ to strategic/scenarios/qualification/ unchanged, including the two draft inventory entries and state-only qualification materials. The [executed move map](r4c1-strategic-qualification-moves.tsv) records original blobs and modes. Rebase 13 test modules and the scenario audit's explicit inventory path, and update six direct user-facing documentation references. No runtime implementation, authored JSON, test assertions, historical source pins or admission status changes. Preserve pinned historical plans and research records at their original revisions, including historical source paths; direct old filesystem paths are no longer supported.

## Local qualification

Verified the downloaded #928 offline public archive (outer artifact SHA-256 `77a13ec66ad7406627d5222a2c8c501893da2b38cc9131fe76026ea9907dac0b`, inner source ZIP SHA-256 `28ce2c0963c8f6fd237f82df35efb8ce4ab7377f956531892588b288c5bbb832`, checkout `0d292bad60568bd19e4770fffddcdbed126e6d40`). Checked archive path names for retired/private exclusions before extracting. Scanned the public executable source for qualification paths and relevant file names. Applied the same twelve-file move and test/audit path substitutions locally. All 58 tests across the 13 affected modules passed. Both original source/scenario report hashes reproduced exactly. These are focused local checks, not a full candidate regression or offline bundle CI result.

## Acceptance

Candidate CI recomputes both reports and requires their exact baseline hashes, full Tests on both Python versions, and extracted bundle regression. Existing CLI ID and public bundled-catalog results remain unchanged; the qualification inventory's explicit physical path is now strategic/scenarios/qualification/inventory.json. No symlinks or duplicated scenario inputs.

Next: SH44SER bundled inventory and Great War scenario groups. Their public catalog metadata includes physical path strings, so distinguish intentional navigation changes from source/opening parity and update real CLI/documentation consumers without accepting an unexplained checksum change. Review standalone regression fixtures and Narrative candidate/admission records separately.

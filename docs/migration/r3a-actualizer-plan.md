# R3a — Actualizer plan relocation

Baseline `cebcd05ec3944dc24502d32053c82b59fac92388` (merged #914). R2a full candidate and baseline CI passed, and the merged tree equals the candidate tree. No runtime changes in this increment.

| Old | New | Compatibility |
| --- | --- | --- |
| `PLAN_ACTUALIZER.md` | `actualizer/PLAN.md` | Navigation-only root index; original section headings link to canonical headings |

Plan body equality checked by reversing exactly the local link rebasing (`actualizer/README.md` to `README.md`, `actualizer/evidence/` to `evidence/`); all other content unchanged, including historical checkpoint wording and current A3 sequencing. Existing historical evidence is untouched. Direct active links changed in root PLAN.md, root README.md and actualizer/README.md. Root legacy references and section links remain usable through the index, not a second authoritative plan. Unknown external consumers that read the old file as machine input need updating; no complete external-consumer inventory is available. No broad Narrative or Strategic moves; no E2 changes.

Required checks: verify every new local link and canonical heading; compare candidate Tests, Chat runtime bundle and migration audit/Actualizer report against baseline. No test execution from remote editing session. Do not interpret this move as new authorization for A3 or a change to any track gate. Next R3 batch: inventory Narrative/Strategic plan links and anchors, including active guidance and executable consumers, before relocation.

# PD6b — versioned native Spotlight activity receipts

#751 merged. Root cause: native_adjudication.execute resolved Test, Morale or certain exposure and recorded last_result, but never appended a Spotlight activity. Ordinary action path already records one. Extract a common append-only pacing helper; native adjudications opt in through activity_receipt="v1". New live mythos.narrative operations automatically stamp this field, without mutating caller input. Pure narrative_step applies the supplied request literally, so replay and historical in-memory callers preserve unmarked history; new in-memory callers opt in explicitly. Unsupported marker rejected. No implicit new Spotlight, interval change, narrative beat, roll, XP, Stress or other mechanical effect. Record actual success/failure using existing activity receipt schema, including interrupted native attempts if accepted; no receipt for rejected operations. No generalized instrumentation of other operation kinds.

Historical replay: all four actual v35 final checkpoints verify unchanged. Replayed copies of the same histories with only the new markers on native_adjudication operations. All four marked copies verified; stripping only newly appended native activities and markers yields exact original states. These are instrumentation counterfactuals, not new gameplay or restored production checkpoints. Do not replace historical checkpoints or their matching Prime sidecars.

| Arm | Spotlights with activity before / after | Total activities before / after |
|---|---:|---:|
| Control | 3/12 → 12/12 | 10 → 21 |
| Character | 3/12 → 12/12 | 10 → 21 |
| Dramatic | 3/12 → 12/12 | 10 → 21 |
| Combined | 3/12 → 12/12 | 10 → 21 |

17 focused tests passed on Python 3.13.5 in sandbox using previously checksum-verified v34 bundle (engine 472a1662bef12e066c199d17d44f816ad471f4b6); the three modified runtime files' original Git blob IDs matched main at 9c8278c065fd56d8b8da6896c1075ae08820cb14. Focused modules native_activity_receipts, native_adjudication, epistemic_shock, prime_exchange and prime_reconciliation. Tests cover marked/unmarked Test, Morale and certain resolution equivalence, mixed live history and no active Spotlight. Existing SQLite ResourceWarnings in test code remain. Full current-main CI pending. Activity coverage measures accepted recorded operations, not experiential quality or meaningfulness of each Spotlight.

NEXT PD6c: fresh less constrained narrative qualification; assess actual Epistemic Shock, Fear, voluntary Hooks and Cues only when warranted, not by quotas; let trajectory and player decisions diverge. Genuine independent inference and real-player evaluation remain distinct blockers. No new mechanics, default change, bulk expansion or historical archive rewrite.

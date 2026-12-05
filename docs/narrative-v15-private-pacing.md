# Private SQLite Adventure pacing — v15

Following merged #684 (cf248e9cb731f59cfd61ccbfcd60050a15e10285), E3 now has an opt-in implementation. Separate from native DXD and the hook-selection treatment: no event injection is automatically enabled. Existing catalog entries, source files, checkpoints, native pacing operations, scenario deadlines and frozen experiments retain their authority.

## Profiles and private authority

Two additional catalog variants are available:

- `the-unflooded-dxd-private-pacing` — derives from the selective temporal variant.
- `second-whistle-dxd-private-pacing` — derives from the Epistemic Shock variant.

Their resolved pacing rules are `{"private": true}`; initial checkpoint pacing contains the private marker and actual Spotlight history, not a numerical advisory target. Legacy profiles still resolve their original target, including the original 100/12 configurations. The masked Unflooded resolved narrative guidance removes the legacy explicit 100-Spotlight wording and the reference to the duration-bearing manuscript. The original source files and evidence remain unchanged. The scenario description and normal pacing projection of private profiles provide a completion-query instruction instead of target, completed and remaining Spotlight counts. Current Spotlight, scene and actual mechanical information are retained. Full and compact referee packets inherit this projection. Do not hide binding fictional time, deadlines, capabilities or consequences.

The trusted facilitator privately creates a SQLite duration database for the actual checkpoint. This pilot keeps it separate from the existing hook reserve database so either intervention can be tested independently. It has no duplicated mutable Spotlight counter. Its finite advisory allocation is SQLite-owned only; open-ended uses NULL, not a hidden numerical cap. The host retains paths and does not present the database or provisioning commands to the GM.

Trusted host example, not a GM prompt:

```python
from pathlib import Path
from age_runtime.mythos import mythos, private_pacing

checkpoint = Path("session.json")
duration = Path("duration.sqlite")
mythos.start("the-unflooded-dxd-private-pacing", checkpoint, 41)
private_pacing.provision(checkpoint, duration, target=24)
# Or target=None for open-ended play, at initial provisioning.
```

The selected target is an example, not a recommended or mandatory allocation. Provisioning refuses overwrite, a legacy visible-pacing profile, invalid allocation, terminal checkpoint or a path identical to the checkpoint. Preserve the database with the corresponding checkpoint. The binding uses native source, seed, settings, canonical path and replay-verified history/memory-edit prefixes. Relocation is not supported. A finite database remains valid on descendants of its provisioning checkpoint; this is an immutable launch configuration, not a per-turn cursor. An open-ended finale cue is branch-specific and requires its matching metadata on rollback/divergence. Trusted host serializes checkpoint/sidecar access, as with existing native operations. No cross-file atomicity claim.

## GM call

Host exposes only the scoped query (CLI: `python game.py pacing-status SESSION DATABASE` with both arguments bound by the host). The response is one of three strings:

| Response | Meaning |
|---|---|
| No. | Continue audacious play. |
| Almost. Prepare an amazing finale. | Dovetail existing threads; maintain audacity and allow new developments. |
| Yes. | Advisory horizon reached or a terminal/host closure cue. Seek earned closure or an agreed continuation. |

For a finite target, count native completed Spotlights, not active or abandoned Spotlights, Turns, or actions. Almost begins at target minus ceil(target / 4); at or beyond target, Yes. Final quarter is provisional. A genuine native terminal outcome overrides advisory duration. A finite session may legitimately continue beyond its horizon or end before it; no automatic termination, forced finale, NPC change or DXD result. Changing a provisioned finite allocation is not implemented; continued play remains possible with Yes. Open-ended returns No regardless of completed count until the host explicitly sets a finale cue (no/almost/yes) or native terminal outcome occurs. The host-only `set_finale_cue(checkpoint, database, cue)` changes that direction, not the fiction. Host decides cue on actual agreed dramatic circumstances, not a hidden count. No arbitrary requirement that the GM prolong play awaiting a cue.

The query verifies current native source/checkpoint, opens the database read-only, checks binding, and returns only the string. Missing/mismatched database fails rather than inventing a target. CLI converts supported failures into a general unavailable message; private errors remain host diagnostics. GM guidance now explicitly asks for the completion cue at meaningful boundaries, particularly after major predicaments or when considering closure. It is not a new mechanical operation and not required after every native action. No changes to native rules resolution.

## Qualification and limitations

Actual local isolated execution: **25 tests passed** (10 existing reserve, 8 existing bridge, 7 new private pacing). SQLite databases and private pacing code executed; native snapshot boundary mocked because full repository clone is unavailable (GitHub DNS failure). New tests cover finite threshold and abandoned Spotlights, continued play after the horizon, read-only database bytes, open-ended beyond 100, explicit cue changes, early terminal outcome, invalid target, exclusive provisioning, missing/mismatched metadata, divergent history and memory edits, and matching backup restoration. Exact uploaded blobs for private_pacing.py (7c7bc71a46e2fcec7e3428616a0aacb266d27c2b) and test_private_pacing.py (698c198cc123db5a991f3e4b0de220f6987c431f) match the locally executed copies. The existing bridge tests used the pre-E3 bridge with mocked snapshots; the two additional profile mappings are checked in repository source, not exercised as native integration locally.

Added `tests/test_private_pacing_native.py` for both actual masked profiles: source separation, no numeric target in checkpoint, no target/completed/remaining count or legacy explicit duration in public/full GM/compact GM/catalog profile, native completed Spotlight transitions through No/Almost/Yes, continuing play and replay. This test was added but **not executed locally**; full CI and native leakage qualification remain pending. Raw source/manuscript files and architect plans still include legacy allocations, and a GM with unrestricted tool/filesystem access could inspect private data. This is controlled exposure, not sandboxing or cryptographic secrecy. Host must restrict actual tool access and provide the resolved scenario brief (not raw legacy manuscripts or author plans). The model can infer progress from its own play history. No native five-second latency claim: each query currently uses full replay verification. No independent inference, gameplay or demonstrated dramatic improvement.

Next: qualify native integration/CI, then E2 Generate-before-Fit activation and selected event treatment at meaningful boundaries, E5a actual adherence journal/audit during gameplay; expand contextual seeds toward 1,000 with diversity review. E4 further incidental exposure reduction only as needed. Preserve separate controls and existing author deferrals; no new broad infrastructure.

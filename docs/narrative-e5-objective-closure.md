# E5 — Fact-backed player objective completion

After merged #859 (4de46555c9f2c707f5bb24d756fba645fc8bc40b). [AS.2 actual S4](narrative-as2-seal43-close4.md) recorded the completed arrival and meeting, the player's explicit confirmation, and a rejected disposable objective closure. This is the narrow E5 correction in the active plan, not a new objective-management subsystem or further spatial development.

## Contract

The existing `pc_objective` achieve operation requires exactly one of:

- Legacy `discovery`: exact earned string already present in native discoveries.
- New `fact`: current, nonsuperseded GM fact ID known to the PC.

Both retain the existing explicit confirmation, identity and status transition guards. The new path rejects unavailable/unaware PC, unknown or malformed evidence, private or superseded facts, and mixed evidence fields. The facilitator must review that the cited fact actually establishes completion of this goal and faithfully reflects the player's words. The runtime does not infer that semantic relationship or authenticate prose; a recorded plan, unrelated fact or successful method is insufficient. No new effect, access, award or automatic closure. The history-derived projection retains the relevant evidence key; legacy discovery projections are unchanged. Update current operational guidance in place; no additional schema or separate objective evaluator.

## Actual preserved confirmation

Original close4 8390c58b193bb55d369baaefef6e0945035ee4893f5535c674b8d07eae589674, source 8112a6fdea1cd854ed1c65732c950eb0059963bf196ecdf4f2915c1341dc0061. Original goal pcgoal:reach_buried_hall, active, "Find a safe way to enter the revealed hall and meet its inhabitants." Exact accepted prior player exchange s4-review:

> I found a safe way in and met the residents in person. My original objective has been achieved. I want to leave the next decision open until I know more about this place and the time I have available.

The existing fact:hall_result records voluntary participation at Lower Bridge Landing, direct arrival and resident greetings. The trusted facilitator reviewed that these actual completed circumstances satisfy the recorded goal. Fork the original pair using the candidate implementation, retain the accepted player response, stage and commit one new establishment request with operation achieve, same ID, exact confirmation and fact:hall_result. No role request, new GM response, re-performance of achievement, or alteration of rejected diagnostic. Original pair remains intact.

Corrected candidate checkpoint 195014bd34f08d9383747cdb5a7b3f2a428dd46539e06696c4169cb82c8f0a53. History only differs by the one new operation; achieved objective is a derived projection. Same source, time 286-06-01 09:29:33, turn15, Lower Bridge Landing, four completed Spotlights, XP30, all other state identical. No new Tests, elapsed time, native actor, award, resource, Scene or response. Original close4 and original S4 description remain valid historical records.

## Verification and limitations

Implementation/guidance commit 32741ab3ce916c87eac43337c3e46b734bd7f92d. Compare merged #859 tree 6001bd86550d9d96c273a6d600b76cbf50927862 with prior AS.2 tree 9d7c2a98f63c6429ca678d9db55917d75db7044e: no scoped runtime, Sarna Len, test or Narrative operations guidance changes in that merge. Reconstruct the exact archived runtime using original nested S1–S4 source and the eight pinned AS.2 overlays, then apply the candidate runtime and test blobs. Current repository guidance is patched at the relevant paragraph rather than replaced with the older bundled guidance. Tested code/test blobs match Git exactly: establishment.py 504805ff7464de31e07b7613b613e34abc0229a1, test_pc_objective_fact.py b153041f8a4e51a8551311caba91695f74dddee5. Current guidance blob 72d5a2d2355aa9cf40b38063e07ef26b1f9cfb0e.

27 selected tests passed (3 new/24 existing), including GM facts, narrative memory, actor-local authority, spatial extension and two existing objective consolidation tests. Initial legacy-discovery fixture omitted the authored commission prerequisite and failed action admission; corrected the fixture to accept the survey before inspecting the seal, and revised its goal to recording the seal pattern. No runtime bypass. Existing SQLite ResourceWarning, no final test failure. New tests cover nonmechanical closure, legacy earned discovery, actor-known evidence, hidden and superseded facts, rejection atomicity, repeated completion, recap and memory projection. This is local selected regression coverage, not a full suite or CI qualification.

The original close4 archive SHA256 a5c860ed802553c50d54fcf2baba06476b3aee97ca5835016fdd1b7c907f5db6 and its pristine nested verifier pass. Under the candidate runtime, all 45 historical operations replay exactly, all 36 archived role projections and exchange rows match. One new history entry, no new role rows, exact before/after state and receipt verification. Fresh restored pair passes. Final extracted archive verifier passed.

Private portable evidence AGE-Seal43-close4-goal-complete-private.zip, 10,403,510 bytes, SHA256 95ba12b40dad4dfda5bffb31f95ed10a09ad570dfac1de41d545e20568136566, 16 manifest hashes verified. Library libfile_a708bebb73908191ad6183f3a19da8e0; upload succeeded, no separate Library round-trip. Contains nested original close4 archive, candidate runtime/test overlays, actual operation and confirmation review, corrected pair, test log and standalone verifier. No private binary committed.

## Disposition

The correction is complete in the candidate branch. Verify merged source before using corrected pair in further gameplay. Stop objective and spatial development. This is evidence of bounded faithful representation of actual completed player intent, not a new experiential result, human acceptance or independent efficacy claim. Current container has neither codex nor tmux executable; current Mac allowance and actual independent role transport cannot be verified here. HGM.6 retains fixed priority when qualified. Otherwise move directly to a materially contrasting Character or consequential Story experience in E3–E4; do not force another investigation or repeat the achieved goal. No new catalog or architecture prerequisite.
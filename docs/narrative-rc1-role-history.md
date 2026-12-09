# RC.1 — bounded host-private role history

## Scope and evidence

Merged #840, base main b55553e17bead263ee512bb5be3efc974b8d6913. Source-compatible published runtime 304a5c1513b3526ff447642e0fff51be92a197c5 used for local probes. Current main blob identities for mythos.py, dramatic_control.py and prime_host.py match the tested runtime. New role_history.py and test_role_history.py published blobs eaadcf43561d2e432a9bd570164a2a18d1bad998 and 7da52e52952a0d19647ce97ad962b99c0b13c798 match local files byte-for-byte.

Reuse verified native snapshots, native session identity/history prefix, existing player/GM projections and existing SQLite backup helper. Separate host-private DB because ordinary sessions do not require Prime-deck admission. One role journal for the actual native checkpoint path. Not a second canonical world, new scheduler, ranking engine, UI or provider adapter.

## Trusted-host interface

Use RoleHistory(checkpoint, database) only inside the trusted serial facilitator. Create once; instantiate again to resume. prepare(role, exchange, visible) produces a revision-bound current projection, that role's prior accepted observable input/output history and explicitly authorized new material. Roles are gm and player (Pivoton). The caller, not worker-supplied data, selects role and scopes visible material. Never pass raw database, filesystem, canonical checkpoint, other-role prompts, private reasoning, or tool credentials. No automatic transfer of private response text. Persist only observable accepted responses, not hidden reasoning. GM receives authorized intent, not arbitrary Pivoton deliberation.

accept(role, exchange, packet_digest, response) records the accepted response. Identical retry is idempotent; changed or stale response fails. prepare can recover the exact prior packet, but the host must not resend an already accepted response or automatically make a new provider call. Only one unresolved request across both roles. Current projections are rebuilt on a new request; prior packet copies preserve exact retry and are not current world truth. Full retained role histories are acceptable for this bounded trial; no production scalability or retention policy claim.

For each single native history-appending operation without memory edits, stage_native(exact history entry) before the existing native commit. On restart reconcile() returns pending if native unchanged, committed if exact expected entry appended with unchanged historical prefix and verified replay, settled if already reconciled; explicit abort only on unchanged native revision. No operation re-execution in reconciliation. Unexpected changes fail closed. This does not support memory-edit-only or multi-operation atomic commits; do not silently bypass a mismatch. Existing native authority and player consent remain in the trusted facilitator.

backup/fork preserve a quiescent native/role pair and rebind future role requests to a fresh native path. Caller serializes all writes and separately preserves any existing Prime pair at the same boundary. No joint three-store atomicity, arbitrary backup authentication or OS/provider access control claim. Worker access must be confined and tested independently.

## Actual probes

- Three new regression tests passed: reset and exact retry, GM/player canary exclusion, pending exchange and changed/stale response rejection, native interrupted-commit recovery and abort, unexpected native transition rejection, native pair fork and cross-branch separation. Seven existing Narrative Memory tests passed.
- Disposable exact ordinary close22 copy, original revision 1b13e7f3eda3094b296c8f7a8f897b7be336399776d29119d1ba30575a5c95a2. Synthetic GM/player-private observable canaries, pending player terms and response, reopened journal, known scope and fork separation passed; staged single private fact establishment reconciled at 642b6420ba1e617513742c0170982d8b9aa0635b28a71cde9f24ea7f4d587989; fork native replay verified; original checkpoint bytes unchanged.
- Disposable historical S22 pre-Test replay: player terms and rehearsed authorized KNO/Engineer choice, staged exact native_adjudication history entry, existing native execution and reopen after commit. Historical result and revision 121839dd121408b5481898d2cb82df9f8a1aa0f55b2ffee572ca1c8ad164941f matched exactly; reconcile committed then settled. No new gameplay outcome, not a new roll experiment.

## Limits and next gate

This is an offline host-side prototype, not the integrated CO transport. Existing scenario source binds replay; actual CO HA.3 source-compatible fork, Prime/role joint boundary and its operation mix still need narrow integration checks. No provider calls, no actual inference isolation, no actual independent Pivoton decision. The container does not have codex or tmux on PATH. Run existing Mac no-inference preflight; record installed version, model, access confinement and allowance. Do not add an optimizer, broader database service, new worker team or new trial merely to qualify the prototype. Existing authorized three-iteration CO/HA.3 trial remains the first live discriminator. No change to RF findings.

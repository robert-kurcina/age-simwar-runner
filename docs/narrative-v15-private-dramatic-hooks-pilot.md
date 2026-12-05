# Narrative v15 — Private dramatic hook reserve, executable pilot

2026-12-04. Implements the first narrow E1/E5b component after merged #682 (a4cea442c42eb33d6b74bead2278bd18084c8f96). It is an opt-in trusted facilitator API, not an enabled narrative runtime feature. Existing DXD Encounter Tension, scenario authority, pacing, checkpoints, GM/player projections, historical controls and ordinary gameplay remain unchanged.

## Implementation

`age_runtime/mythos/dramatic_hooks.py` imports one contextual Fear! pool directly from the reviewed Markdown table. The private SQLite sidecar contains the pinned imported seed content, source digest, session identity, last synchronized checkpoint revision, completed-Spotlight snapshot, active actors, eligibility, reservations and delivery receipts. It never commits fictional events, changes a Concern, grants XP or resolves a Test.

The trusted host uses:

| Call | Responsibility |
|---|---|
| initialize(path, session, seed, markdown, pool) | Create a private sidecar, import U or W pool; refuse overwrite. |
| sync(path, session, revision, completed, actors, ended=False) | Supply verified current snapshot and actor-specific eligible seed IDs. Replenish the reserve; return private deficits. |
| offer(path, session, revision, trigger, actor=None) | Select at most one eligible provocation for the GM-facing adapter, or return None. |
| settle(path, session, revision, offer_id, outcome, basis) | Host acknowledges actual realization, defer or retirement with evidence/reason. |
| resolve(path, session, revision, offer_id, evidence) | Host closes a realized thread after committed resolution; refill. |

`actors` is a mapping of active actor IDs to dictionaries containing role (pivoton or major) and eligible (list of reviewed seed IDs). The prototype provides scenario-pool separation and exact host-supplied eligibility; it does **not** interpret scope prose or infer active actors from native state. The host must filter based on actual context and validate checkpoint revisions, source versions and evidence references before calling. A current revision string is not proof of a valid checkpoint. Do not expose host calls, raw SQL, database path, seed content lists or deficit diagnostics to the GM. The GM-facing adapter should retain the opaque offer receipt internally where possible and present only the selected event, relevant actor and necessary scope.

Minimum available reserves: three distinct seeds/active threads per active Pivoton and one per active Major NPC, when eligible inventory permits. The pilot uses exclusive seed reservations, one owner per hook; it does not yet credit shared threads or pre-existing unresolved world threads. Unoffered reservations may be reassigned through bounded matching to meet scarce actor eligibility without consuming new seeds or changing a delivered hook. Delivered seeds are not independently redrawn within the session. Deferred hooks can be re-offered as the same opportunity with a distinct delivery token. Offered and realized hooks remain fixed until a host records their disposition. Missing eligible inventory is reported privately rather than silently repeating seeds or forcing incompatible events.

Delivery supports periodic (every four completed meaningful Spotlights, if still playing), predicament-resolved, actor-relevant, transition and request triggers. A conservative initial cap allows one offer slot per completed-Spotlight boundary, not one per native operation. Nonperiodic triggers are host-supplied opportunities, not autonomous event detection. Pending offers must be settled before another draw; retries at the same eligible boundary return the same pending event. No future draws are exposed. Closure stops replenishment and offers. Actual outcomes and resolved threads remain in the authoritative checkpoint/operation history; sidecar evidence references are not native receipts.

## Focused qualification

Local isolated Python unittest run: **10 tests passed**, including minimum 3+8 reservations, deterministic ordering, periodic/request delivery and idempotence, realization/resolve/refill, deferred receipt identity, actor departure, insufficient eligibility and closure, scarce-eligibility reassignment, stale/malformed input rejection, and SQLite backup/restore. Tested files were uploaded and Git blob hashes verified against the local copies:

- dramatic_hooks.py: 347f0e2479384f66ca0367ef3275e87d85f2c45e
- test_dramatic_hooks.py: ff16b5a2af84908310477fae372a38f62875e18e

Reviewed actual source table blob 3c370374b0144cf3fabe0d06f0527c72c4dfd621: 60 unique rows, U30/W30, all five columns per row. Unit tests use synthetic rows; the real table was structurally inspected, not executed with a native session. No full checkout or CI verification in this session (GitHub DNS unavailable in the execution container; repository updates via connector). No independent GM inference, gameplay, or latency qualification.

## Next increment

Integrate this component behind the actual trusted facilitator boundary: derive verified revision/completed Spotlights/active actors from native history, supply reviewed contextual eligibility without exposing full tables, and validate realization/resolution against actual committed evidence. Qualify the actual scenario table in that adapter, backup/restore correspondence to checkpoint branches, unavailable/stale sidecar behavior, and selected-only GM delivery with no access to private metadata. Keep private snapshots synchronized with checkpoint identity; host must manage consistent save/restore, not use sync to roll back. Then implement the separate opt-in SQLite-owned finite pacing target and coarse no/almost/yes query; no exact allocation in GM packet. Do not modify frozen controls or introduce a mandatory extra inference. Expand scenario seeds toward the 1,000 target only with content diversity and actual-play qualification.

Design choices made for this pilot: exclusive ownership, one offer per completed boundary, four-Spotlight periodic cadence, manual host eligibility and lifecycle acknowledgement, private deficit reporting. These remain provisional. No general guarantee of secrecy against a GM with unrestricted filesystem/API access; the actual privilege boundary and prompt leakage checks are still required. No DXD rule-adherence score or successful drama outcome claimed.

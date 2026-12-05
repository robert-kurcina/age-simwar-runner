# E2 — Creative exchange preparation, Narrative v15

Following merged #685 (19f8fe1c175f1a885fd872bf8ef1903a658985ea), implement Generate-before-Fit as a single refreshed private prompt contribution, not a new LLM stage. No changes to native DXD, default creative direction, historical configurations, actor packets, or the existing manual G2 directive.

## Host contract

At a meaningful creative exchange (not each internal operation), the trusted facilitator invokes `creative_exchange.prepare(checkpoint, policy=..., sidecar=..., trigger=..., actor=...)` or the equivalent CLI. Replace the previous active contribution before GM generation; the host controls treatment selection, authorized paths and actor focus. Ordinary baseline must not enable any experimental intervention. Separate the selected provocation as data from instruction text; keep the opaque receipt for lifecycle acknowledgement. Only the returned contribution is supplied to the creative GM; never expose the configuration arguments, unused event table, private reserve, deficits, pacing target or author assessment.

| Policy | Active preface |
|---|---|
| ordinary | None |
| audacity | Exact existing G2-B directive body |
| generate-before-fit | New concise creative ordering instruction |
| combined | Audacity + Generate-before-Fit |

Selected event delivery is independently enabled by supplying the existing synchronized hook sidecar. It adds the event-use instruction only when a provocation is actually selected. This allows ordinary+seed, Generate-before-Fit alone, Audacity alone, and labeled combined treatments without making the test arms indistinguishable. A terminal session returns null; no new seed or preface. The default call with no interventions returns a null preface and null provocation. Do not select a new treatment on the basis of a prior trial's outcome mid-run.

Example (host only):

```sh
python game.py creative-exchange SESSION --policy generate-before-fit
python game.py creative-exchange SESSION --policy combined --hook-sidecar PRIVATE_DB
```

Default trigger is periodic, with the previously implemented four-completed-Spotlight cadence. Other triggers (predicament-resolved, actor-relevant, transition, request) are still explicitly supplied by the trusted host. Pending offer retry and native receipt lifecycle are unchanged. Prepare uses one replay-verified snapshot for preface and offer selection instead of replaying twice; host serialization still required. Actual runtime context can be obtained separately through existing authority. Private pacing remains a separate query and treatment. The API prepares the contribution; the caller must actually insert it in the model prompt and replace prior copies. It does not send model requests or automatically decide that a creative exchange has occurred.

The intended behavior is to imagine the compelling development before deciding how to realize it faithfully. Avoid merely inventing additional clues; put the people and consequences into the scene. The GM still commits material facts and applies actual DXD consequences. This does not reorder mechanical resolution or permit invented dice results. No new permanent creative mandate before qualification.

## Verification

Local isolated unittest run with real SQLite, exact inspected digest formula and mocked native snapshot boundary: **30 tests passed**, 0.340 s (25 previous, 5 new). The new cases cover isolated policy selection, exact G2-B body, combined instruction order, periodic delivery and single snapshot lookup, idempotent retry after advancing a boundary, event-only and retirement behavior, stale and terminal snapshots, invalid input and failure before drawing. Exact locally tested/uploaded blobs:

- creative_exchange.py: 2d95a9ca3cec9bccd5a9e15ab18bd34780961595
- test_creative_exchange.py: 88abcb49705db83d152387a03f008e2e2ab552af
- dramatic_control.py: fae4eec32017d146569e138ae97e22a424c5a0dc
- unchanged G2 directive: 21c13678d086361202d8113d04ecda702f7a1148

Extended the existing native two-scenario integration test to exercise the composed contribution. Full checkout unavailable (GitHub DNS failure), so native test and full CI not executed here. No actual prompt dispatch, independent inference, gameplay, or behavioral improvement measured. Isolated timing is test suite time, not user response latency.

## Next

Prioritize actual play readiness: E5a lightweight prospective DXD journal and post-episode opportunity audit, then expand the contextual table's diversity and qualify the event/creative treatments when inference is available. Avoid another prompt framework, automatic per-NPC inference or broad storage refactor. Native CI, real prompt insertion, privileged tool boundary, contextual eligibility and semantic lifecycle remain qualification gates. Existing frozen G2 and open-ended E0 plans retain their specified treatments; E0 first variant has no seeded events. E4 further incidental exposure reduction only when supported by a concrete finding. Keep the author's independent-inference deferral.

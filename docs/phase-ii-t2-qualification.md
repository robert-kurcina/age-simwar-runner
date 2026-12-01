# Phase II.T2 — bounded Time-Skip qualification evidence

Status: **in progress; not accepted**. This package adds a reproducible long-window test of the merged #448 operation, not a change to the time-skip algorithm or evidence of player-led UAT.

## Verified in code; automated checks to run in CI

- The request is accepted only as explicit voluntary waiting; the observed report agrees with the authoritative resulting clock.
- The elapsed interval cannot exceed 720 minutes; no more than 48 existing constituent actions may commit.
- Every committed action has the native wait identity; replaying those actions from the original checkpoint produces identical state.
- The original in-memory source is unchanged; the report does not introduce an event ledger or expose private event identifiers.
- All reported stopping categories are confined to the existing bounded contract.

Run `python -m unittest tests.test_time_skip tests.test_time_skip_qualification` and the repository's existing full Tests and Chat runtime bundle workflows. A passing CI run is necessary but not sufficient for completing II.T2.

## Still unqualified

1. A **real accepted sleep** timeline: verify existing sleep action eligibility, actual milestone crossing, waking, interruption, and player-observable resumption.
2. A **real pending choice / event boundary**: verify that the existing operation granularity does not silently skip a meaningful decision. The current implementation stops only after a constituent action; exact in-action event splitting is unsupported. If a scenario needs finer precision, use ordinary individual actions rather than suggesting that the skip is exact.
3. A **real horizon and terminal trajectory**, including no further progress after death/catastrophic failure, with replay and source-version integrity.
4. **Involuntary perception**: GM reviews actual perception, physical constraints, offscreen NPC action and possible consequential events. Do not auto-award sleep recovery, medical care, nutrition, or unobserved knowledge.
5. **Actual Chat GM integration**: this is a trusted CLI operation, not an exposed player action or proven adapter. Review literary time compression against real output; do not infer qualitative success from these tests.

Phase II.T3 nutrition remains separate; do not imply Thirst/Weariness native effects are integrated with long skips. Phase II.F scenario admission and Phase III independent author-led play remain separate gates. No expansion of native rules or additional scheduler is authorized by this evidence.

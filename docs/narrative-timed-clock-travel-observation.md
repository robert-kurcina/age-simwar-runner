# Timed-clock travel observation correction

Author direction: #888, Pivoton centrality. Scope: the actual departure-location Knowledge leak isolated in #887. No new spatial simulation, NPC lifecycle, clock scheduler or perception model.

## Mechanism and scope

During the elapsed-time phase of travel, the engine retains the origin as its current anchor. Dated events already distinguish in-transit observation; elapsed-time Event Clocks did not. Forward the existing travel mode to the clock advancement path and suppress location-scoped clock observations for the reviewed prospective policy. Keep the clock eligibility, elapsed time, marks, resolutions, flags and unscoped observation behavior unchanged. Local anchored activity retains its ordinary observations and reviewed response windows. An event resolving during the travel interval, including its completion boundary, does not imply local witnessing; arrival is not retroactive perception. This is a deliberately conservative abstraction, not a line-of-sight or route-perception model. Other timed-detail paths, including separately resolved NPC crisis responses, are outside this reproduced defect and are not claimed qualified.

Use the existing trusted v2 admission operation for prospective activation. Include the following field alongside the existing reviewed base and opening:

```json
"timed_clock_observation_policy": "anchored_v1"
```

This is an optional source-bound policy, admitted only with v2 and validated against chronological spatial clock support. Invalid policies are rejected. The resolved policy participates in the admitted identity and source digest. Existing catalog profiles, v1/v2 admissions without this field, and archived checkpoints are unchanged; their historical replay still uses original semantics. Do not migrate or resume the quarantined #887 closing state, erase observations, substitute the segmented fork, or silently rebind a source. A fresh admitted Adventure may use the correction where applicable. No global catalog activation in this increment.

## Actual regression

Recovered the pinned runtime from verified archive source and checked the relevant original blobs against main 4f625da0253ef50f6cc94d664da7520f00bb44f4. Submitted modified code and test blobs match the locally executed versions.

The new executable regression uses the real Crucible catalog base and the existing trusted admission interface, seed 20261209, initial catch inspection and two wait actions to reach Harbor Docks at 09:30. Direct lighthouse movement and three explicit route segments both reach 10:15. Legacy direct movement appends six departure-location clock observations; the corrected direct and segmented movements append none. World flags, entire narrative_events record, arrival time and Test receipts match. A separate stationary wait stops at the actual 09:40 local collapse, retains the observation and ordinary interruption. An isolated clock fixture confirms unscoped observations remain available in transit and clock consequences are identical to local resolution. Admission identity, invalid activation and replay checks pass.

Focused test command:

```sh
python -m unittest tests.test_timed_clock_travel_observation tests.test_clock_response_windows tests.test_native_admission_baseline tests.test_scenario_admission -q
```

Actual result: 17 tests, OK, 4.431 seconds. Run on the recovered runtime with relevant source blobs matched to main, not a full current-main checkout or complete CI run.

All three existing private Boothbay replay verifiers were rerun against the modified runtime, with exact original outcomes and digests: social influence (18 operations), rescue (7), lighthouse diagnostic (9). In particular, legacy lighthouse replay still reproduces its six-observation defect, as intended for historical evidence. No historical artifact was changed or repaired. No fresh gameplay or human evaluation in this increment.

## Disposition

The local authority correction is sufficient for the demonstrated travel defect when activated in a reviewed new source. It does not warrant finer simulation of off-scene actors, edges, incidental identity or authored clocks. Preserve the original diagnostic and do not pursue a broader matrix. Continue the existing Pivoton-centered experimental plan, subject to independent-host and author gates. A later specific reproduced authority defect warrants its own bounded correction.

# Actualizer A1/A2 — author local verification, 2026-12-11

Provenance: author-supplied terminal output following merge of PR #908, with git pull --ff-only reporting "Already up to date". Exact local commit SHA was not included. This is a retained summary of supplied execution evidence, not an independently rerun CI report.

Commands: python3 -m unittest tests.test_actualizer -v; python3 -m actualizer.report; python3 -m actualizer actualizer/fixtures/harrow_point.json.

All nine Actualizer tests passed (0.173s). Both analyses reported complete.

| Metric | Original | Revised (wait + abort) |
| --- | ---: | ---: |
| Reachable states | 813 | 3932 |
| Goal states | 54 | 54 |
| Preferred goal states (no scheduled losses) | 18 | 18 |
| Terminal failure states | 32 | 2075 |
| Dead ends | 0 | 0 |
| Earliest goal time | 10 | 10 |
| Lock methods on preferred routes | 27 | 27 |

Both BFS witnesses were goal at 15T, with researcher_lost true, archive_lost false, major_incident false, energy 0. Ordered actions: L01A, L02A, L03A, L04B, L06B, L07B, receiver_off, L05B, L08B, L09C. The witness minimizes Action count, not loss or elapsed time; it is not a preferred-outcome witness. The standalone CLI reproduced the original witness. The 813-state count reproduces earlier discussion; 3932 is a different fixture from the historical delays-only claim of 2129 and must not be presented as its reproduction.

Assessment: A1/A2 bounded deterministic reference qualification supported by author execution and prior independent enumeration. No evidence here of full suite parity, stochastic/DXD, spatial or epistemic validity, generation, GM benefit or literary quality. Adopt the reference for subsequent small experiments; preserve limitations. No private terminal identifiers retained.

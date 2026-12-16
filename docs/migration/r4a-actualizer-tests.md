# R4a — Actualizer test ownership

Baseline `60e14580cd60f38dee1762e12ce6449dff4c0f60` (#922 merged), tree `7bfa11734bf7e4ed7082ef4c48bd45d00cceec35`. R3h migration audit run 49804733238 succeeded; its Tests 49804733343 and bundle 49804733393 were still running at inspection. R3g candidate Tests/bundle/audit passed. Do not claim pending checks succeeded.

## Implementation

Single test implementation: `actualizer/tests/cases.py`, originally `tests/test_actualizer.py` (blob `f1122484dc463804261823f4342afeb025af97fc`). The only implementation edit changes the fixture location expression from the repository-root-based path to the Actualizer-local fixtures directory. All nine test methods and assertions are unchanged. New package marker and legacy root adapter preserve root `unittest discover`, `discover -s tests`, direct legacy module selection and direct legacy file execution. Canonical focused command is `python -m unittest actualizer.tests.cases -v`. The implementation name intentionally does not match default test discovery; a second discoverable module would duplicate the suite. Explicitly requesting both modules together would of course request the suite twice.

Test ID mapping: replace `tests.test_actualizer.ActualizerTests.` (or `test_actualizer.ActualizerTests.` for tests-only discovery) with `actualizer.tests.cases.ActualizerTests.`; method names remain identical. Do not interpret relocated test IDs as changed coverage. Exact module identity and introspection are not preserved. Existing historical verification receipts stay unchanged.

## Verification gate

Scoped migration workflow fetches the pinned public baseline, extracts it with git archive (existing retirement export exclusions), compares actual discovered test ID multisets using a fresh Python subprocess per discovery, rejects loader errors/duplicate IDs or missing/extra tests, and checks nine Actualizer cases exactly once in both root and tests-only discovery. The three focused commands verify canonical, legacy module and direct legacy file execution; the reference report and existing full Python 3.10/3.12 and extracted-bundle CI remain required. The discovery comparison script is reusable, the temporary workflow step is scoped to this branch and should be retired after evidence is retained. No local checkout available; candidate CI not yet executed.

Next: inspect framework/campaign registry and scenario/admission consumers before relocation. No new gameplay, tests, fixture data, runtime behavior or historical evidence changes.

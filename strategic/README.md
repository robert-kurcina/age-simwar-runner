# Strategic — AGE research track

The sole active Strategic development queue is [PLAN.md](PLAN.md), including its links to the controlling [Strategic v4 amendment](docs/strategic-experience-first.md#controlling-strategic-v4--contextual-direction-and-competing-faction-agency-2026-12-02). Follow the [master plan](../PLAN.md), [repository guidance](../AGENTS.md), [Strategic gameplay guidance](../00_Meta/STRATEGIC_GAMEPLAY.md) and [qualification procedure](docs/strategic-chat-play-qualification.md). This is an experimental testbed, not AGE Enterprise.

The controlling roadmap, qualification run card, scenario authoring procedure and Great War design now live in [docs/](docs/). The [staff-briefing presentation profile](frameworks/presentation.json) and [design preset suggestions](frameworks/settings.json) reside in this project; neither changes native adjudication. Canonical Strategic implementations now reside in [runtime/](runtime/); the public CLI and legacy Core/interface imports remain supported. Shared institutional fixtures and historical evidence retain their existing paths. See [repository migration](../docs/repository-organization.md). Grand Tactical remains deferred under the existing dual author-led UAT gate. No changes to Strategic experimental priorities or adjudication behavior are implied.

The [Strategic qualification scenarios](scenarios/qualification/) are colocated here. This inventory and its state-only fixtures retain their existing draft and research status; relocation does not admit or qualify a scenario.

The bundled [Conflagration](scenarios/sh44ser/conflagration/README.md), [Production Accord](scenarios/sh44ser/production-accord/README.md), and [Great War Manafount](scenarios/great-war/manafount/README.md) rehearsal groups are colocated here. Their public discovery paths follow these physical locations; scenario IDs, draft qualification and source identities are unchanged.

The standalone quarterly matrix rehearsal and Great War quarterly boundary fixtures also reside in [scenarios/](scenarios/); the boundary is non-playable. Shared institutional and demo examples remain at the repository root.

The Disputed Succession and River Basin Relief regression implementations live in [tests/](tests/). For focused execution use, for example, `python -m unittest strategic.tests.cases_disputed_succession -v`; repository and root tests-only discovery still use the legacy adapters. See the [test migration map](../docs/migration/r4d1-test-module-map.tsv).

Great War, historical-boundary, Strait Compact opening, attention, direction and revelation trial regression modules are now also project-owned. The [cumulative test migration map](../docs/migration/r4d2-test-module-map.tsv) records canonical and legacy invocation names.

Rehearsal, decision-cycle, continuity, planning, trial, interaction and settlement regressions now also live under the Strategic test directory. See the [R4d4 cumulative map](../docs/migration/r4d4-test-module-map.tsv) for current module names; shared fixtures retain their established root paths.

Conflagration, Production Accord, institutional rehearsal, matrix permission/effect, staff and faction regression modules now also reside in the Strategic test directory. The [R4d6 cumulative map](../docs/migration/r4d6-test-module-map.tsv) records current module names. Existing helper imports and Agent Pilot legacy invocation remain supported.

Indirect agency, compound order, concern exchange, dynamic development, model faction, novel intervention and private matrix suites are colocated here. See the [R4d8 cumulative map](../docs/migration/r4d8-test-module-map.tsv).

The [final R4d9 test disposition](../docs/migration/r4d9-test-disposition.tsv) records 54 Strategic-owned implementations, their legacy adapters and all retained shared tests. R4 is qualified; runtime relocation is qualified separately.

The [R5c2 runtime move map](../docs/migration/r5c2-runtime-moves.tsv) records 65 relocated implementations, exact/import-only changes and old public module commands. Use `strategic.runtime` for new code. Root commands and old module invocation remain supported; canonical module commands are also available (for example, `python -m strategic.runtime.great_war --help`). Shared DXD, source inputs, persistence, catalog discovery, profile dispatch and transport remain in `age_runtime`.

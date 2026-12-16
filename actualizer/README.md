# Actualizer — experimental research charter

Author-endorsed research direction, 2026-12-11. Documentation only; no implementation or qualification claim.

Actualizer is an independent AGE SimWar Runner research track alongside Narrative and Strategic. The conceptual architecture is owned by [vault-age White Paper 13](https://github.com/robert-kurcina/vault-age/blob/main/10_White_Papers/13_Actualizer_and_Procedural_Actualization.md) and proposed ADR-00008. [PLAN.md](PLAN.md) owns this track's experimental sequence. Existing Narrative and Strategic active queues, acceptance gates and scope are unchanged.

## Mission

Determine whether a bounded, procedurally generated and analytically qualified causal possibility space improves experiential gameplay and literary production. The MEST Lattice is an analogy for possibilities and lived traversal, not an implementation of canonical cosmology. Generate independent interests, constraints, opportunities and conflicts, not predetermined plots. The GM directs interesting circumstances; the Pivoton and relevant Major NPCs decide; the runtime adjudicates and commits. Solver predictions are advisory, not history. Valid defeat is allowed.

## Scope

- AICCM-derived Lock, Key and Anti-Key patterns as contextual predicates, transitions and compositions, not separate runtime classes.
- Standardized configurations, seeded generation, deterministic reference semantics, bounded search, counterfactual analysis, explicit failure and solution witnesses.
- Scoped solver-aware Dramatic Direction: clues, foreshadowing, compression, alternative affordances and authorized interventions.
- Interlocking independent Actor objectives, persistent meaningful divergence, shared resources and cross-scale causal contracts.
- Adaptive fidelity around Pivoton relevance, not exhaustive universe simulation.
- Later controlled experiments with AGE Strategic/Narrative, Choices Matter and AIGen Stories, including Editor and Cold Critic.

## Boundaries

AICCM remains an independent game and source of research fixtures; do not alter source semantics to fit a generalized grammar. Reuse supported AGE state and rules semantics, do not build a second production runtime or port entire catalogs. No compulsory integration with existing Narrative/Strategic, no AGE Enterprise requirement, no new standalone repository, no implementation in this documentation increment. Use small representative fixtures; add directories only as needed.

Full-state search, LLM planning and limited-Knowledge experiential play are separate evaluation modes. Protect private Actor Knowledge and branch isolation. A bounded search returning unknown is not proof of unsolvability. A valid solution trace is not proof of discoverability or enjoyable play. Prune analysis, never legitimate agency. Narrative compression preserves costs and consequences; bypass needs authorized causal change.

AIGen Stories retains its own branch-local state, Fit, Scan, Cold Critic, Select and Editor authority. Editorial changes to experiential history require new candidate lineage and downstream qualification. Cold Critic reads realized material without backstage explanations.

## Evidence and provenance

- [AICCM lock-and-key analysis](https://github.com/robert-kurcina/aiccm/blob/main/_research/2026-12-10-lock-and-key-analysis.md)
- [Procedural Interaction Grammar discussion](https://github.com/robert-kurcina/aiccm/blob/main/_research/idea-procedural-interaction-grammar.md)
- [Harrow Point worked Fear! example](https://github.com/robert-kurcina/aiccm/blob/main/_research/idea-example-generated-fear.md)
- [Narrative research assessment](../narrative/GOALS.md)
- [Master plan](../PLAN.md)

Historical chat-reported Harrow Point enumeration is not an executable evidence artifact. Reproduce using a checked-in configuration and script; label differences and limits. Do not claim DXD, spatial, NPC or experiential qualification from an abstract success-only model.

Retain configuration and content versions, seeds, state transitions, solution/rejection witnesses, counterexamples, budgets, transcripts and assessments as applicable. Each experiment concludes adopt/refine/reject/investigate; no automatic upstream adoption.

## A1/A2 reference implementation

From repository root, using Python 3.10+ and only the standard library:

```sh
python -m unittest actualizer.tests.cases -v
python -m actualizer actualizer/fixtures/bird.json
python -m actualizer actualizer/fixtures/harrow_point.json --max-states 100000
python -m actualizer actualizer/fixtures/bird.json --replay take_cage drop_rod capture go_snake release
python -m actualizer.report
```

The version-1 schema is enforced by `Model` in `engine.py`. It deliberately models finite scalar Property domains rather than a new entity database. Property names are stable references; initial values must exactly match the declared domains. Use JSON booleans, strings or integers (homogeneous domains), explicit goal/failure predicates, positive integer action durations, resource costs and scheduled events. Predicates: all, any, not, eq, ge, le. Effects: set, add. Empty all is true; empty any is false. Unknown fields, invalid references, malformed operators and out-of-domain values are rejected; dynamic domain errors are configuration errors, not pruned transitions. Clue text is GM-facing metadata, not a Knowledge projection. No stochastic outcomes, actor scheduling, full source parser, generative semantics or DXD are implemented.

Time starts at zero; costs and guard evaluation occur at action start. Effects apply at completion, before events at that same tick. Intermediate events occur in declaration order at their scheduled tick and may terminate an action before completion. Failure predicate wins a same-tick goal conflict; goal at horizon is accepted, otherwise horizon is terminal failure. An action must fit within the horizon. No implicit wait: declare wait explicitly. Irreversibility is represented by the absence of a restoring transition, not a universal immutability mechanism. Callers must use model-produced states; complete finite state including time is the search key.

The Solver uses breadth-first search (minimum action count, not minimum elapsed time) and replays its witness through the same transition function. `witness`, `infeasible` (finite frontier exhausted) and `unknown` (expansion budget exhausted) are distinct. The separate exhaustive analyzer caps discovered states and returns unknown if truncated; its reverse reachability counts method participation even where different Actions converge. The report emits abstract state counts, not probabilities, and a replayable witness. The revised Harrow fixture adds explicit wait and abort; abort is a valid non-goal terminal outcome, not a full-objective victory. It must not be conflated with the original fixture or the historical delays-only count.

A1/A2 implementation submitted for review; executable tests and report must be run before qualification. No claim of canonical AICCM parity, Fear! canon, actual DXD, epistemic solvability, generation or experiential superiority.

The test implementation lives in `actualizer/tests/cases.py`. The legacy `python -m unittest tests.test_actualizer -v` and root discovery remain supported through a thin discovery adapter; do not rename `cases.py` to `test_*.py` while that adapter exists, or the default discovery pattern may execute the same suite twice.

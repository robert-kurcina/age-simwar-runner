# E5a — Private DXD adherence evidence, Narrative v15

Following merged #686 (086efa4154a49b90750063b24d7cfa099547e879). Implements the lightweight evidence and reviewer arithmetic specified in [DXD adherence instrumentation](narrative-v15-dxd-adherence-and-hook-reserves.md). No new rule engine, native checkpoint mutation, prompt injection, live compliance score or model stage.

## Manual DXD evidence

The trusted facilitator uses `age_runtime.mythos.dxd_audit` outside the GM creative context. For E0, initialize a new private JSONL journal before play with session identity, exact immutable source pins (Core, Fear!, scenario and character sources) and the approved optional rules/approximations. The module validates the pin format and case source membership, not actual semantic source applicability or remote availability.

```python
from age_runtime.mythos import dxd_audit as audit

# Example fixture: substitute all actual source revisions and options.
audit.initialize(path, session=session_id, sources=pinned_sources, options=approved_options)
audit.append(path, {
    "kind": "plan", "case_id": "t1", "exchange": "S1",
    "actors": ["pc"], "source": "core", "anchor": "Book II: Tests",
    "family": "test", "procedure": "Engineer Test", "mode": "test",
    "inputs": {"base_dice": 2, "attribute_dm": 2, "skill_dm": 2,
               "tn": 13, "effective_tn": 13},
    "stakes": "Reach shelter",
})
# Resolve using actual external dice and the pinned source, not this example.
audit.append(path, {
    "kind": "result", "case_id": "t1", "status": "resolved",
    "dice": [2, 3], "result": {"score": 9, "margin": -4},
    "state_delta": {}, "evidence": "dice:1",
})
```

Example values are test fixtures, not actual gameplay receipts. Record all applicable inputs in real cases, including other DMs, condition penalties, favorable dice/resources, opposition or mode-specific details, and actual consequences as warranted. The dictionary intentionally accommodates different DXD procedures instead of forcing every Test into one formula. Record the plan before resolution and append the result afterwards. Never regenerate rolls. Certain and other procedures do not receive fictitious Test dice. Interrupted and unsupported procedures retain actual reasons and any completed state changes. Pending records remain visible through `journal_status`. Unique case IDs, order, required fields and dice-receipt presence are validated; the evidence producer must establish actual pre-roll timing, rolls, calculations and source correctness. The append-only API is single-writer, not tamper-proof, and rejects an incomplete tail rather than silently repairing evidence. Preserve the transcript and original external dice receipt with the journal. Do not log routine non-opportunities or manufacture mechanical procedures.

## Native AGE evidence

`native_references(checkpoint)` calls existing admission-bound replay verification, then returns checkpoint revision/source and zero-based paths with content digests for committed history, PC Test receipts and memory edits. A reviewer can retrieve the original receipt from that pinned checkpoint; no copied mechanical ledger or fabricated operation-to-Test mapping. Other actor/condition records and semantic consequences must be inspected in the original verified state and transcript when relevant. This indexing is retrospective, not an extra full replay after every action.

## Opportunity audit

The reviewer supplies `report(sources=pinned_sources, opportunities=review_rows)` after inspecting the actual transcript, including untested situations. Each row has an ID, rule family, time stratum, source and anchor, evidence references, and basis explaining applicability and permitted alternatives. Explicit classifications:

- applicability: required, discretionary, not_applicable, unknown
- invocation: correct, wrong, omitted, unknown, unsupported, not_applicable
- execution and continuity: correct, error, unknown, not_applicable

Optional fields correction, failure, severity and cascade_of retain reviewer rationale. Use the actual final assessment for caught/corrected cases; do not mark a correction as success if the consequence still escaped. Cascades link to earlier opportunities; report counts opportunities, not independent root causes. Preserve the full reviewed rows, source/evidence archive, selection protocol and reviewer identity, not only aggregate results. An unknown applicability is excluded from the required denominator and listed; a determinate required case with unknown evidence or unsupported capability remains in that denominator as unverified, not automatically a confirmed GM error. Discretionary errors are separately visible. Review source correctness, actual rule selection, execution and continuity independently. A wrong invocation can have correct arithmetic without end-to-end compliance.

Output contains numerator/denominator pairs, not a scalar score: invocation coverage, assessable invoked execution fidelity, fully verified required end-to-end fidelity and assessed consequence continuity. A zero denominator means unavailable, not 100%. Stratification by family and time plus explicit corrected, escaped error, unsupported, unresolved and unknown-applicability IDs makes omissions and evidence gaps visible. The report is arithmetic over reviewed judgments; it cannot itself infer missed mandatory procedures, validate free-text citations or judge dramatic quality. Keep it private and do not provide live metric targets to the GM. Use the same pinned review rubric in both arms. Pure Vanilla without DXD is not applicable.

## Qualification

Five new isolated unit tests passed in the local Python 3.13.5 environment. Actual JSONL append/read, ordering, pending cases, pin validation, required dice evidence, incomplete-tail rejection, omission/error/unknown/unsupported separation, subgroup aggregation and zero-denominator behavior exercised. The exact tested Git blobs match uploaded files:

- dxd_audit.py f1454638ff97e50e9819e0b8c1d03a301239c281
- test_dxd_audit.py 632f6cd24e615215bda1098510c5bcbe6a1bb745

Native reference function uses the inspected existing verification and ledger contract but was not executed against a real checkpoint in this environment (full clone DNS unavailable). Full CI, actual manual adjudication evidence and independent review remain outstanding. No actual adherence score, native gameplay or drama result claimed. This increment deliberately does not add an automatic per-operation logger, source compiler, semantic rule detector, extra inference or new database.

Next: expand contextual event content, emphasizing diverse mechanisms and immediate dramatic experience rather than repeated rescue/confrontation patterns. Use the audit during actual play qualification rather than expanding the evidence infrastructure. The earlier independent-inference deferral, open-ended E0 no-seeding first arm and frozen comparisons remain unchanged.

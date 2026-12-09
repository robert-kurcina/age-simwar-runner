# AS.2 — Minimal progressive node-map qualification

After merged #857 (3914f69cc013baa94776869bbc0f7f916c70e24e). Author explicitly reduced the scope to one prospective node and ordinary route, then return to experiential research. This implements a small qualification slice of [vault-age ADR-00002](https://github.com/robert-kurcina/vault-age/blob/HEAD/15_ADRs/AGE-ADR-00002-progressive-world-realization.md) and [White Paper 4](https://github.com/robert-kurcina/vault-age/blob/HEAD/10_White_Papers/04_Time_Location_and_Causal_Cohesion.md), not a new generator or complete PACE. See [AS.1](narrative-as1-executable-scope-audit.md) for the original constraint and [MA.1 close3](narrative-ma1-seal43-close3.md) for the actual blocked goal.

## Contract and authority

The existing `establish` operation accepts one standalone `spatial_extension` in `seal-beneath-city-dxd-economic-qualification`, at a quiescent, nonterminal, attentive, capable PC boundary. The operation is rejected in other profiles or when NPC travel/incidental-person facilities are enabled. One addition per session. No general scenario editing. Illustrative **synthetic** request, not an approved actual route:

```json
{
  "spatial_extension": {
    "destination": "Audit Landing",
    "description": "Synthetic landing.",
    "route_fact": "fact:as2_fixture",
    "seconds": 120,
    "terrain": "Clear",
    "return_route": true
  }
}
```

Existing GM fact must be local, current, known to the PC, not superseded; the GM/operator warrants that it establishes physical access and compatible cost. The runtime validates scope, identity and typed values, not the semantics or physical truth of prose. Destination is a distinct new label; 1–3600 positive integer base seconds, existing ordinary terrain multiplier, optional symmetric return, current origin zone and eligible Scene frame inherited. The horizon is checked. This pilot admits no hidden route, gates, geometry, new magical effect, new actor, cost asymmetry, cross-zone travel or additional node. It does not infer an accessible route from a visible place. A later topology change or superseding route fact is not an automatic native edge-closure mechanism; stop on such a concrete dependency rather than narrate incompatible travel. Do not use the pilot for an unverified route.

The declaration appends one native establishment history entry and one lazily initialized `spatial_extension` field. No change to time, turn, location, dice, resources, NPCs, flags, awards or base source. Effective story/rules are derived on read from the immutable base plus that one committed leaf, not stored as a replacement source. Ordinary movement and time, action availability, Scene eligibility, source-dependent projection, Memory Book, Crucible and Dramatic Control consume the effective scope. Replay starts from the original base and derives the effective scope from reconstructed state at each operation; later geography is absent from earlier states. Batches do not admit spatial extensions (reject standalone-only operation); this Seal profile already has no batch support. Existing no-addition output/state shape unchanged. No new code path in the existing movement resolver itself.

## Verification

Implementation commit ded7a99bd3199764b7b92d99c08b651a55c44bb3, based on merge 3914f69. Seven code/test blobs verified byte-identical to locally tested versions. Compared archived source tree 5939fb6efd1ec55792e32dc4baff26a64cc89c61 with main tree dc1154bd97c8146a9d1cd1ba08f951e5ab839452: relevant age_runtime, Sarna Len and test paths differ only by role_history.py and its test module; no removals. Used artifact 16211901259 source 304a5c1513b3526ff447642e0fff51be92a197c5 plus exact archived role_history.py b49258360aa0b8a009b4bda7102ab438b9572590, then patched seven files. The separately added test_role_history.py was not part of the local selected run; no full-suite or CI claim. Python 3.13 local.

| Check | Actual result |
| --- | --- |
| New focused tests | 5 passed: prospective leaf/replay, malformed and unknown scope rejection, quiescent/standalone restriction, one-way route/interruption branch, atomic commit and role restoration. |
| Existing selected regressions | 66 passed; scenario/native admission, Seal, Float, Memory Book, Crucible, Dramatic Control and Last Dry Road candidate modules. Existing tests emitted SQLite ResourceWarnings; no test failure. |
| Pristine archive re-verification | Original close3 nested verifier passed on original pinned source plus exact archived role_history. Its nested S1 byte-source pin correctly rejects the patched runtime; a separate compatibility verifier checks historical content rather than weakening that pin. |
| Historical compatibility | All 34 actual S1–S3 operations, exact before/after revisions and Test receipts; all 28 recorded role projections match; original opening/closing public projections equal. |
| Rejection atomicity | Invalid cost and stale revision leave copied checkpoint bytes unchanged; private/remote/superseded fact, invalid fields, duplicate, unrelated profile, terminal/pending/open Spotlight, batch and tampered extension rejected. |
| Travel and interruption | Synthetic admitted leaf uses native travel; 120 seconds each way, actual Scene occurrence. One-way leaf lacks invented return. Mocked compulsory-interruption result exercises existing no-relocation branch; not a naturally occurring interrupted extended route or replayable new event. |
| Persistence and scope | Exact source digest retained, historical prefix preserved, public memory retrieves known route fact without private basis, examiner has no fact knowledge or new location authority; fresh paired checkpoint/role restore passes. |

Actual close3 a3616c596e1b4c8f9f7694003ab8de9631520528e47642076156852c8c1c1fd0 remains unmodified, including confirmed active goal pcgoal:reach_buried_hall. On a disposable exact role-pair fork, the facilitator recorded a **synthetic** local access fact, declared Audit Landing, moved there, opened a new same-frame Scene occurrence, then moved back. Five committed native operations, no new actual GM or player responses. Approach departure 09:23:33, arrival 09:25:33, return 09:27:33, synthetic endpoint 1e3aaed44ac31a77ff645bd2b9ef2043384504c1497c84ea374619c04964ac06. Fresh paired restoration and original 12 player history rows verified. This is an offline positive control, not a new route to the revealed hall, evidence of player enjoyment or completion of Graen's exploration objective.

## Disposition

The specific fixed-map limitation is corrected in this bounded profile; full progressive world realization remains deferred. Do not broaden the profile, add nodes, render maps, introduce actors or dynamic geometry merely to exercise the implementation. Merge/review exact code and verify the resulting source; if CO/HGM.6 qualifies, it retains priority. Last reported hosted allowance reset time has elapsed; this environment cannot verify current Mac transport or current allowance. No independent calls made. Otherwise return to exact actual close3 and have the GM prospectively establish a credible local ordinary approach consistent with observed bars/drop and the known complex. Review actual route fact and cost before extension. Player may refuse; no retroactive safe route, no invented magical descent, no presumption of inhabitants' identities or native sheets. Evaluate a meaningful actual experience and stop spatial work once sufficient, or disclose any concrete remaining actor/source/route dependency. No new causal or experiential RF finding beyond RF-18 follow-through.

Private diagnostic evidence AGE-AS2-offline-evidence.zip, 4606 bytes, SHA256 7826a67b444d7bceb6eb5bc509de47916b3b2e47756d327717a26eb441391247, five manifest hashes checked, Library libfile_f5e4473c83308191b965af778aa7fef5. Contains compatibility verifier, actual results, pristine archive reverification, local test log and usage README; prior close3/source archives retained separately. No separate Library round-trip. No new actual gameplay, source promotion or migration.

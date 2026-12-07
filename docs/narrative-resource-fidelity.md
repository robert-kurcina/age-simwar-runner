# Resource authorization and ledger fidelity — SFA.2d

## Verified behavior

The existing resolver intentionally retains automatic Favor when the amount is omitted; `player_dice_allocation` permits explicit amounts rather than imposing complete allocation. A partial object containing Drama or Affinity does not itself opt out of Favor. The fact-linked native adjudication guard requires an allocation object when eligible resources are present, but does not require each amount. This is a facilitation/authorization gap, not an arithmetic error.

Seed-42 Second Whistle Epistemic, same post-shutdown and ruins checkpoint, actual `survey_lower_access` action, initial Favor 3:

| Request | Favor spent | Final Favor | Margin |
| --- | ---: | ---: | ---: |
| No allocation | 1 | 2 | +8 |
| Drama 0 only | 1 | 2 | +8 |
| Favor 0, Drama 0 | 0 | 3 | +2 |
| Favor 1, Drama 0 | 1 | 2 | +8 |

All pass, with one native Test each and verified replay. The ordinary no-allocation action summary lacks an adjudication field despite the committed Test. The partial object produces a receipt recording Favor 1, Drama 0 even though the submitted object did not specify Favor. Reconcile the original committed request and actual Test inputs; the receipt alone does not demonstrate player consent. Exceeding the available cap or attaching dice to an ordinary non-Test movement rejects without changing checkpoint bytes.

Fact-linked adjudication rejects a wholly missing allocation, but accepts Drama 0 alone and spends one Favor; complete zero preserves it. An actual Seal Hook/Emphasis-based Drama award supplies one Drama Die; a subsequent explicitly allocated INT Test consumes it once as an extra Base Die, with Favor unchanged and the expenditure linked to the Test index. A real confirmed-Damage fixture supplies a pending Fear Test: resolving it with Drama 0 alone spends Favor, while complete zero preserves it. The separate decision does not advance time or turn, repeat Damage, or allow a duplicate Fear resolution.

## Correction and verification

The branch operations reference now requires complete Favor/Drama amounts on supported explicitly allocated Tests, including pending Morale and fact-linked requests. Respect a previously approved automatic policy, ordinary non-Test actions and meaningful Player ownership; do not require redundant prompts or invent permission. Inspect every new native Test entry and actual expenditure rather than inferring counts from action summaries. Distinguish Inspiration retry, NPC Tests, Damage receipts and separate Morale Tests. Historical results remain unchanged.

Four new [regressions](../tests/test_explicit_resource_fidelity.py) and 30 existing focused tests passed (34 total): compiled previews, native adjudication, pending Morale, confirmed Damage, Injury Fear, Drama boundaries, Seal qualification, session resources, DXD Drama and ZED. Existing verified bundle reused; nine relevant runtime blobs and ten existing test module blobs match the fidelity branch, and the uploaded new test matches the executed blob. No full-suite or new experiential claim.

This correction is procedural: the native resolver still accepts partial allocations for compatibility. No new enforcement, configuration, Prime policy, GM Oath, treatment or root-branch change. A strict authorization guard would need separately approved policy and replay-compatible implementation if actual facilitated play continues to demonstrate unintended expenditure.

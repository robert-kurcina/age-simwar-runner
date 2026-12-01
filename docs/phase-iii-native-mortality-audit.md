# Phase III.F0 — Native narrative combat and mortality audit

Source inspected at main before #498 merge. #498 Tests 46612318406 and Chat Runtime Bundle 46612318229 passed; PR still open at inspection. This independent qualification PR does not edit its plan or scenario files, avoiding a merge conflict. The III.F queue in #498 is controlling when merged.

| Capability | Source-grounded finding |
|---|---|
| Pure Narrative Combat | Reviewed danger Beats compile objective Tests, with elapsed time and native resolved consequences. No generic melee/ranged damage resolver established by this audit. Magick Missiles pilot is Sarna Len only. |
| PC Injury | dxd_injury.apply uses native resolved Injury, not arbitrary raw damage. |
| PC Dying/death | Native size-dependent lifecycle and elapsed deterioration; ending_projection maps death to character_death. |
| NPC casualty | Inspected NPC availability, agency, time and continuity paths use schedules, Concerns and availability flags; no equivalent native NPC injury lifecycle established. Availability flags alone do not establish death. |
| Fear scenario coverage | Boothbay has seven local danger Beats, with two minor resolved Injury effects. Ram Island revised, Castine revised and both Last Dry Road configurations have no danger Beats or native injury lifecycle opt-in in their current rules. |

## Qualification implementation

Add test-only, source-bound reviewed Beat fixture using actual registered Boothbay loader with deterministic seed search and native Injury thresholds. No state injection, mocked dice, admitted content change or production resolver modification. Verify success, immediate death, Dying with elapsed deterioration, replay, empty action surface, terminal rendering contract and rejected post-death gameplay. Preserve legitimate administrative Spotlight/session closure. The fixture is not evidence of combat encounter quality or NPC death support; CI is required.

## Next implementation gate

Exercise actual supported native consequences before authoring dangerous encounters. Audit all NPC participation surfaces before introducing any persistent casualty authority; a single availability flag cannot guarantee that a dead actor stops agendas, travels, speaks or participates. Prefer reviewed scenario-specific consequences and native lifecycle reuse where demonstrably sufficient. Do not claim complete tactical Damage adjudication or create a duplicate NPC ledger. Nonlethal intervention and rescue, native NPC mortality, co-option, and actual catastrophic failure remain open. After #498 merge, reconcile this evidence into the controlling queue. 

## Fixture correction after #499

Tests 46613800338 ran 689 tests and failed two assertions requiring a native Degree of Failure; bundle 46613800289 also failed. The test-only TN7 important Test automatically received one Favor die, so its minimum unmodified roll of 3 cannot reach margin -5 at TN7. Native DoF is floor of negative margin divided by five. Change only the synthetic fixture to TN10 and minor significance (no automatic Favor at the initial pool); both success and DoF are reachable without mocked dice. Assert ordinary failure without DoF leaves Injury unchanged. This is a qualification fixture choice, not a recommendation for lethal minor encounters in actual play. Retain all terminal and replay assertions. CI required; NPC casualty authority remains open.

## NPC Injury first implementation and qualification correction

#501 bundle 46614966975 failed one test (691 executed): Vane has no explicit Bodypoint adjustment, so derived Bodypoints are None. Preserve explicit native derivation; test-only fixture selects zero adjustment, with no production character changes. Reject opted-in profiles missing the adjustment with a clear error. Add optional personal_actor on Event Clocks, restricted to selected consequential NPCs; incapacitation stops personal execution while actor-independent clocks and already-dispatched messages continue. No inference from source label; no automatic cancellation of independent consequences. Clock eligibility tested directly; no actual scenario clock ownership changes yet. CI and production activation remain pending.

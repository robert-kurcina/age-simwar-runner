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

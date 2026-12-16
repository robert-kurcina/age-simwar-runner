# 1453: The Last Siege — bounded Strategic state-only experiment

Status: author-approved reference premise for comparative research, not an admitted historical campaign or a supported production setting. Opening date April 6, 1453. The state-only rehearsal uses six eight-day intervals (48-day horizon, May 24); neither conquest nor relief is prescribed. End the trial at the horizon even if the crisis remains unresolved. Record that as an unresolved outcome, not victory. Subsequent matched trials must use the same horizon and terminal policy.

## Premise and historical calibration

- Constantinople has land and maritime defenses, a barrier across the Golden Horn, a small garrison and foreign professional contingents; the Ottoman army and fleet have the material initiative. Bombardment, repair labor, available defenders, food, coalition cohesion, communication and relief uncertainty constrain choices.
- The defender seeks continued sovereignty and civilian survival; as circumstances change these goals may conflict. Ottoman government seeks control of the city and weighs cost, prestige and uncertain external intervention. Giustiniani's contingent, local Venetian representatives and Genoese Galata do not constitute a single unified foreign command. Papal assistance is affected by ecclesiastical and political circumstances; neither a promise nor a religious concession assures the arrival of aid.
- Historical calibration: [Panorama Museum history](https://constantinople1453.org/en/history/) places the opening on April 6 and describes the defenders, naval blockade, relief ships and later harbor developments. [Sphrantzes translation](https://deremilitari.org/2016/08/the-siege-of-constantinople-in-1453-according-to-george-sphrantzes/) gives different defender totals; 7,000 is a rounded experimental assumption, not an exact verified muster. [BMCR review of Philippides and Hanak](https://bmcr.brynmawr.edu/2012/2012.03.27/) explains difficulties with the surviving historical sources. These are calibration references, not a pinned deep-lore corpus. Subsequent historical events are referee background only, not player foreknowledge or mandatory scheduled events.
- Provisions are an index relative to the opening assumption, not supply-days or a verified historical inventory. There is no mechanically derived attrition, quantitative morale, food, labor or military resolution in this arm. Actor aims and negotiated outcomes are GM interpretations or newly generated fiction. Do not present them as documented historical intentions or facts.

## Executable native state-only fixture

Use [scenario](../strategic/scenarios/qualification/constantinople-state-only.json) and [opening establishment](../strategic/scenarios/qualification/constantinople-state-only-opening.json). Both use existing native record formats. The scenario is a bare runner spec, deliberately outside the regular qualification inventory: the standard private-play launcher requires an admitted supported family and is not qualified for this state-only fixture. No catalogue, matrix, mandatory events, model-faction action selection, siege-specific mechanics or new runtime schema.

Initialize with runner.initialize(s); admit the opening command with runner.establish_context(s, state, runner.digest(state), opening); verify_checkpoint(s, state). For each interval obtain observe(s, state, actor) and pass only its scoped projection to the participant; GM interprets and adjudicates independently of the action catalogue. Use runner.communicate, runner.assess_proposition and runner.establish_context (exact current revision) for messages, beliefs and descriptive updates; advance, save, reload, verify_checkpoint and observe again. Record player intents and GM judgments in an external experimental transcript, not as automatic native orders. The descriptive ledger validates replay and record structure, not correctness of adjudicated resource estimates or binding consent. Manual mediation is not independent agent isolation. Interval boundary timestamps are coarse; do not infer period-accurate dispatch/delivery times from this run.

## Actual state-backed rehearsal, 2026-12-01

Executed against the uploaded age-simwar-runner-main.zip. Both repository fixture blob SHAs match the files used for execution: scenario e92caa176edfe0bfa324c415aa4b482947174cba and opening 81fef72b1eda4484edbdefdfa79f73b91fcf71af.

| Completed interval | Date | Estimated effectives | Provision index | GM outcome |
|---|---|---:|---:|---|
| Opening | Apr 6 | 7000 | 100 | Separate coalition command; relief unconfirmed |
| 1 | Apr 14 | 6760 | 88 | Repair coordination agreed; no delegated vessel command |
| 2 | Apr 22 | 6420 | 83 | Small resupply; uncertain Galata warning |
| 3 | Apr 30 | 6090 | 71 | Limited enemy presence in harbor; earlier report corrected |
| 4 | May 8 | 5710 | 58 | Cessation discussed; no protection granted |
| 5 | May 16 | 5210 | 45 | Envoy passage offered only; coalition sovereignty limits retained |
| 6 | May 24 | 4650 | 32 | Broader protections refused; no binding surrender; defense persists at horizon |

Six decisions were manually mediated through ChatGPT as player and GM. Each was based on the latest retrieved actor-local records. Actual disk checkpoint reads and writes and native replay validation succeeded on all six intervals; final digest 78fa960cde4c08c21f29cc8279b1e1ebd5d712e8b1d84c3c0333f55c812d552f. Final ledger: 28 records (9 establishment batches, 17 communications, 2 assessments). Final checks passed: six manpower history changes retained; Ottoman-Galata private message visible to Galata but not Byzantium; proposition withheld from papacy; unknown-to-believes stance history; no binding surrender recorded. Altering the opening manpower description without reconciling later before-values was rejected during replay. This is not cryptographic tamper prevention or proof that all accepted adjudications are correct.

State-supported choices: retain separate allied command rather than assume command of vessels; distinguish uncertain warning from corroborated observation; retain the original warning when corrected; distinguish an inquiry, an offer limited to negotiating delegates and general civilian guarantees; keep independent refusal visible when judging conditional cessation. This run used no mechanical negotiation/consent authority. The GM adjudicated statements and consequences; no actual surrender was inferred.

## Critical evaluation and next step

Compared with vanilla 1453, free-form initiatives remain expressible without a matrix and persistent facts are retrievable through native projections. State-backed play preserved several specific limitations and refused an overbroad interpretation of earlier offers. The campaign did not reproduce the historical terminal date. But this is exploratory, not a causal comparison: six fixed intervals end May 24 versus May 29 in the earlier vanilla rehearsal; different player decisions, GM instructions, knowledge and adjudication may explain divergence. The numerical declines are narrated estimates. The GM retained conversation context; fresh Python processes are not fresh LLM sessions. No independent model, matched reset, player-facing full staff menu, deep-lore retrieval, validated casualty calculation or calibrated historical counterfactual was executed. All communications were recorded at coarse interval boundaries; no independent period-speed delivery test. Static fact audiences and the ability of the model to introduce unsupported descriptions remain limitations.

Next: matched continuous A/B and fair recap/reset comparison on this same opening, equal turn horizon, menu, player intents and context budget. Use exact records, not a hand-curated answer key. If state-only play matches vanilla flexibility and improves continuity, add deep lore in a distinct arm; then selective native adjudication only where material uncertainty actually warrants it. Do not add a siege simulator, compulsory narrative complications, a general state rewrite operation or scenario-specific action catalogue. Reuse Disputed Succession as a regression fixture. No new historical, Narrative, service or Grand Tactical scope.

## III.H1p — Premise Qualification Review, 2026-12-01

Reviewed the frozen runner spec (blob e92caa176edfe0bfa324c415aa4b482947174cba), opening establishment (81fef72b1eda4484edbdefdfa79f73b91fcf71af) and this premise document. This is a qualitative authoring review, not a new gameplay execution or historical verification.

| Fundamental | Finding |
|---|---|
| Ambition | Strong principal ambitions: Byzantine sovereignty and civilian survival, Ottoman control. Secondary factions have less explicit aims. |
| Conflict | Strong: incompatible sovereign claims and competing coalition obligations. |
| Constraint | Strong descriptive scarcity, fortifications, costs, conditional coalition and uncertain relief; no quantitative native siege accounting in this arm. |
| Leverage | Conditional: commercial access, diplomacy, coalition authority and allocation can change local outcomes; no established credible path to decisive reversal. Do not mistake delaying defeat for meaningful strategic agency. |
| Consequence | Strong: sovereignty, lives, institutional survival, political legitimacy, lasting commitments and partial accomplishments. |

**Disposition:** retain the premise for matched A/B, without modifying its opening or adding mechanics. Qualification of compelling play remains open. Principal factions have opposed aims; Galata has explicit private commercial/autonomy interests. Giustiniani and Venetian representatives have conditional cooperation but incomplete independent ambitions; Papacy has a role label but no distinct scoped opening ambition record. Do not silently fill these gaps in only one arm. Both arms receive the same premise document's contextual assumptions; newly generated actor aims are GM interpretations, not historical facts, and are recorded as such. Test whether they generate proactive initiatives and meaningful alternatives. No invented authority, unlimited outside assistance or mandatory historical event.

Negative probes: an ally refuses an initiative incompatible with its obligations; an apparent opportunity lacks feasible access or consent; a credible local gain persists despite adverse overall circumstances; a plausible alternative can change a strategic prospect rather than only postpone defeat. These are evaluation questions, not prewritten events or compulsory outcomes. The previously discussed choice-focused smoke rehearsal reported an inadequately grounded facility transfer; treat that as a reported adjudication failure, not verified success or evidence that a new subsystem is needed.

**Matched comparison contract:** six eight-day decisions, April 6–May 24; same opening facts, staff presentation, GM doctrine, player priorities and initial probes; no mandatory outcomes. A uses ordinary transcript and textual state, B adds scoped durable native records. Neither uses native matrix or on-demand deep lore. Record each actual intent, GM decision, knowledge basis, state consequence, later use, and any unsupported or contradicted claim. A pending offer is not fulfillment. Require authority, access, timing and a credible means of execution before crediting material accomplishment. Compare continuous play first, then a fair context-reset trial separately. Do not force identical divergent decisions, add a success quota or claim independent inference from dual-role authored traces. If no independent fresh context is available, mark that arm unqualified.

Transfer hypothesis: secondary factions need meaningful independent ambitions, constraints and leverage in proportion to their role. Validate that in play rather than creating universal faction schemas. Later compare a non-catastrophic contest within supported scope; do not infer general premise quality from a siege alone.

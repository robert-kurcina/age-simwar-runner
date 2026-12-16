# AICCM 2.1 — Qwen completion claim and authoritative replay

2026-12-09. Continuation of [AGE Narrative's evolutionary research](../boothbay-r1/evolutionary-assessment.md). [AICCM repository](https://github.com/robert-kurcina/aiccm), [current source files](https://github.com/robert-kurcina/aiccm/tree/main/src). Distinct from the [older seven-node probe](../2026-12-09-aiccm-experiential-probe.md). User supplied a complete Qwen GM/Player dialogue in chat; [normalized transcript](qwen-transcript.json) preserves all 66 commands, GM wording, reported score and deposit count; line formatting normalized and room IDs inferred. Not a byte-identical export. Exact Qwen model, loaded file revision, runtime mode, RNG and Player foreknowledge unknown. The five-treasure, 100-point objective and source messages match the rebuilt 2.1 configuration; comparison is conditional on that configuration, not a proof of what Qwen loaded.

## Executed reference replay

Retrieved the current five data files and reference.js from AICCM main; executed the exact fetched interpreter in a JavaScript isolate with documented default seed 1977, starting once from initial_state and applying every original command in order. [Results](replay-results.json) include all 66 responses, actual locations, score, RNG draws, status and final state; exact source Git blob hashes recorded there. The observed guide blob is bd1f99b9db7f965167fedb08701103735590285d and README blob 5b77e8b02a5c83ced7a70e0e430b79d224507555. No independent historical Fortran replay or verification of original Qwen RNG. [replay.js](replay.js) can be run with Node against a local AICCM checkout matching those blobs. The interpreter was executed, not merely paraphrased or hand-simulated.

| Measure | Qwen transcript | Reference |
| --- | --- | --- |
| Commands | 66 | 66 |
| Score | 100 | 0 |
| Deposited | 5 | 0 |
| Terminal status | Reported completed | Active at Y2 (33) |
| First location mismatch | — | Step 19 |

The replay agrees with the claimed location and accepts commands through step 18, but not all rendering is valid. At step 12 the unlit lamp is carried into the dark Debris Room. Qwen gives the room name and visible rod; the reference emits darkness warning and does not reveal the rod. Lighting at step 13 is valid. Qwen frequently uses short descriptions on first arrival, whereas guide requires long descriptions at first arrival and prescribed repeat intervals; uppercase source text is also contrary to the chat guide's requested readable sentence case. These presentation defects are distinct from state changes. No claim that steps 1–18 are fully conformant.

Step 19: from Debris Room (11), XYZZY (motion 48, edge 41) returns to the building (3), not Y2 (33). Qwen additionally announces PLUGH at its unsupported destination. No RNG draw occurs in the reference at this transition. This is deterministic independent of the selected random mode. The same first location mismatch was observed with injected constant draws 0.10 and 0.99; these are diagnostic values, not claims of representative randomness. In the contiguous reference replay the subsequent commands do not collect a treasure; the 5 reported deposits fail. Final score 0, active at 33. Do not count every downstream refusal as an independent Qwen defect: the divergent route creates a cascade.

## Local counterfactual audit

To distinguish additional defects from cascades, each command was also evaluated using the transcript's claimed previous location and carried/dropped objects as synthetic pre-state, with dwarf encounters suppressed (reset phase/actors at each boundary and constant 0.99 draw). This intentionally grants the claimed preceding path and manually restores claimed custody after each object action. Not a legal replay, complete state reconstruction, or actual Qwen hidden state. Fourteen commands fail to reproduce the claimed result even under this favorable diagnostic.

| Step(s) | Claimed action | Current reference result under claimed pre-state |
| --- | --- | --- |
| 19 | XYZZY from Debris → Y2 | Building (3) |
| 24 | East from gold room → Hall of Mists | No matching route |
| 29 | East from diamonds room → east bank | No matching route |
| 31, 46, 58 | Y2 from Hall of Mists → Y2 | Jumble of rock (34) |
| 32, 47, 59 | Down from Y2 → dusty rock room | No matching route |
| 33, 48, 60 | PLUGH from dusty rock room → building | No matching route |
| 44 | Take bird after releasing it at snake, while carrying rod | Refused; rod frightens bird |
| 65 | PLUGH from silver passage → building | No matching route |

Total 14 command instances, not 14 distinct mechanisms. These checks do not depend on a particular random draw to enable the claimed invalid routes. The absence of narrated dwarf encounters in Qwen is not independently proven a violation: its RNG is unknown, and the invalid route changes encounter cadence. The current adapter itself approximates historical events; claims here are against AICCM 2.1, not the original binary.

## Strengths worth retaining

- Clear objective, concise feedback, no unsolicited long narration or added side Adventure. Accepts free-form short commands and does not routinely choose actions for the Player. This is an actual human-facing transcript, not proof of an independent model runtime.
- Correct early route, keys, unlocked grate, cage, bird acquired before rod, lamp on; plausible use of bird against snake and strike fissure. Under the claimed state, major object puzzles and all five distinct treasure deposit increments are internally recognizable. The final score arithmetic is coherent conditional on the false route/custody; not authoritative accomplishment.
- Repeated travel, acquisition and deposit form an intentional gameplay loop in this genre. These activities must not automatically be labeled mundane diversions when the Adventure objective is exploration and puzzles. Conversely a knowledgeable command sequence does not establish discoverability, surprise, puzzle-solving skill or human enjoyment.

## Implications for AGE Narrative

AICCM constrains the world in ways AIMythos does not. A wrong route is not creative GM Fiat. The correct distinction is between creative description within established facts, supported action intent normalization, authoritative transition, and invention outside authorized scope. In AGE, GM Fiat can validly introduce new circumstances where the ontology and state allow; it cannot substitute a false consequence for a committed Test, fabricate acquired treasure, leak hidden information, or teleport across an authored constraint.

This is a strong illustration of **local narrative plausibility concealing global invalidity**. State can remain internally coherent after one wrong transition and produce apparently earned closure. A score footer is not a receipt. Persisting the wrong transition would merely make the mistake durable. Native authority must bind movement, custody, prerequisites, visibility and rewards to actual committed state; rendering must use accepted outcomes, not predicted outcomes. This is bounded support for H1/H2/H3's research rationale, not evidence that AGE has already implemented or qualified AICCM's map, nor proof of H6 experiential superiority. It complements the Qwen AIMythos case, where creative direction is strong despite procedural drift.

## Next discriminator

1. Same source, same commands, compare text-only and reference-assisted mode with source revision pinned. Use short local tests before full session: dark room before lamp activation; XYZZY from 11; PLUGH from valid and invalid sources; bird capture with rod held vs not held; deposit of actually carried vs absent treasure. Compare actual state and response, not success claims. Do not require the GM to approve invalid commands. Distinguish valid negative outcome from refusal to interpret supported intent.
2. Have a fresh human or independent Player pursue a valid route with no walkthrough, using only actor-visible information. Record hints, discovered words, commands, refusals, actual receipts, terminal state and qualitative experience. Don't treat this existing command list as a neutral Player policy. The reference repo's documented developer qualification is separate from experiential trial.
3. Transfer only the authority/intent/knowledge lessons to existing AGE experiments. P1 affordance generation and P2 authentic DXD receipt realization remain distinct and complementary; no new AGE mapping engine, mandatory menu, or fixed puzzle structure proposed. Keep existing roadmap/held independent runs intact.

No edits to AICCM, runtime, active roadmap, or historical experiment records in this tranche. No independent Qwen run or human preference comparison performed. This research is a replay audit of author-supplied evidence against retrieved current sources.

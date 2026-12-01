# III.F4d.1 — Generated scenario authority audit

2026-12-01. Source inspection of main after #510, not penetration testing or independent play. #510 Tests 46709124398 and Chat Runtime Bundle 46709124386 passed. No new execution authority in this increment.

## Authority map

| Concern | Existing source / authority | Boundary |
|---|---|---|
| Scenario | mythos.load, campaign registry, trial status, reviewed native activation and selected canon libraries | Catalog is trusted reviewed source, not a general candidate admission API |
| Initialization | mythos._initial and module validators | Establishes source digest, native state and empty history; validation distributed and not an exhaustive schema |
| State mutation | mythos._commit, _verified_read, verify, step, narrative_step, dialogue_step, establish_step, batch_step | File-backed commit verifies before and after, checks revision, projects before saving; in-memory helpers trusted, concurrent writers unsupported |
| Replay | mythos.verify | Rebuilds from one loaded story/rules snapshot and compares full state; rejects source digest mismatch, not a retained source archive or authentication mechanism |
| World progression | events.mark/advance_time/complete_action; dated events; activity clock | Existing flags and observations; private causal metadata is derived, not a second truth store |
| NPC decisions | npc_agency.objective, owned_source, objective_link, adaptation_candidates | Subjective objectives and evidence; no autonomous policy guarantee |
| NPC activity | npc_travel, npc_time, timed_details, npc_agenda, npc_injury | Actual travel/activity/injury; agenda is expectation, not location authority |
| Knowledge | epistemic, improvisation, dialogue ledger and scoped observations | Facts, reports, beliefs and source ownership distinct; flags alone do not prove NPC knowledge |
| Creative intent | proposals, beats, establishment | Reviewed methods and bounded committed details, not arbitrary effects |
| Player/GM views | projections.player_view/referee_view, narrative_memory | Private context separation but legal action metadata can cue hidden events; prose contract not enforcement |
| Terminal | mythos options and transition guards, native injury/hitpoints | Preserve no post-death play; qualify each operation family |

## Findings and disposition

| ID / priority | Evidence | Required control / owner |
|---|---|---|
| A1 P0 | mythos.load looks up current registry files; verify compares digest of resolved story/rules with checkpoint source. Changed source fails closed; no independent retained generated package. | F4d.2: admitted content-addressed snapshot, exact source resolution and dependency pins; retain catalog behavior. Reject missing, altered, unadmitted or mismatched package. |
| A2 P0 | _commit reads/verifies, checks revision, calls transition, verifies and projects, saves. Each transition/view currently reloads source; verify uses single snapshot only within that call. | F4d.2: bind same admitted source across operation; test changed source between resolution stages, stale revision, invalid checkpoint and atomic rejection. No concurrent writer guarantee. |
| A3 P0 | Catalog entry status and selected native activation/library checks are trusted; _initial invokes distributed validators. No generic generated candidate boundary. | F4d.2/F4e.3: explicit admission, allowlisted structured fields and native mechanisms, bounded sizes, strict references, reject path escape, arbitrary rules overlays, malformed or unknown data. No code evaluation. Canon/text review separate from schema. |
| A4 P1 | projections.player_view emits legal action ids/labels/destinations and scene cues; options gates on world flags. Boothbay ask_gilman_about_croft requires hidden croft_confidence_disclosed; ask_eleanor_search_progress requires private search trouble. | F4e.3/F4e.4: paired public-surface negative controls before disclosure; separate execution eligibility and player-known affordance, use neutral inquiries and earned disclosure. Inspect dice previews, pressure and other derived surfaces, not just prose. |
| A5 P1 | npc_agency.review_activities iterates timed_detail_events; npc_travel.record accepts linked objective; npc_travel.resolve checks injury/location/awake/continuity but not active objective. | F4e.5: reproduce objective deferred/abandoned while travel pending, determine coherent interruption or continued physical travel policy; ensure no unauthorized objective completion. Do not teleport actor back. |
| A6 P1 | events.advance_time snapshots eligible clocks, then marks each; mutually excluding grants can both resolve if eligible at same boundary. fear_cascades.validate checks structural cycles, not outcome exclusivity. | F4e.3: isolated negative fixture; explicit conflict policy or reject competing simultaneous terminal branches. Test elapsed boundary partitioning and intervention cutoff. Preserve independent simultaneous events. |
| A7 P1 | Eleanor search clocks depend on world flags, not owned NPC objective/knowledge; warning after dispatch assumed transmitted; no ordinary unwarned non-contested completion. | F4e.4/5: distinguish dispatch/receipt, authored deadline, actual search outcome and evidence; preserve baseline equivalence before repairs. |
| A8 P1 | epistemic.validate_propositions accepts flag producers from actions/dated events/encounters, not clocks or Beats. | F4e.1/3: compile earned observation/report actions using existing authority rather than assume any producer grants knowledge. Verify actor-specific access. |
| A9 P1 | establishment accepts bounded semantic assertions from trusted facilitator (including confirmed PC objective). Text length/shape checks do not authenticate player intent or narrative truth. | F4e.6/N4: benign and adversarial intent tests, preserve objective and consent, isolate generated text as data; explicit review of unsupported or deceptive requests. No claim of comprehensive prompt-injection protection. |
| A10 P2 | Full history replay on every file commit, repeated source loading and multiple projection surfaces. | N2: measure actual long-play latency/context before optimization. No speculative caching or storage rewrite. |

## Admission exit controls for next increment

- Existing catalog scenarios remain playable and existing matching-source checkpoints replay.
- Generated candidates cannot execute solely by claiming a trial status or by supplying a digest.
- Admission requires a trusted explicit operation, validates supported configuration and reviewed dependency selection, then pins exact resolved bytes/semantic source. Distinguish integrity hash from authorization; trust boundary is local experimental runner, not hostile filesystem security.
- Fresh process can resume using the retained admitted source without registry drift. Missing or altered source fails closed. Never overwrite prior admitted identity.
- One immutable source for transition, verification and projection; reject stale revision and corrupted history/state without replacing persisted checkpoint.
- Reject arbitrary paths, code, rules-system changes and unsupported effect fields. Bound candidate input. Preserve existing terminal guards.
- Retain exact source and operation evidence; independent play and literary quality remain subsequent gates.

These are source-derived risks and proposed negative controls, not claims that each defect has been reproduced. A4/A5/A6 have direct code-path evidence but no executed regression yet. Do not expand scope beyond demonstrated requirements. The next increment is F4d.2; choose smallest viable local admission boundary, not a service or production security platform.

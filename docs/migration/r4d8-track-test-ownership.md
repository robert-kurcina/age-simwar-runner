# R4d8 — remaining track-owned regression clusters

Baseline `972aa0ac7f3a15fca8786a983e0de327b8545619` (#939 merged), tree `7ec81fe579d41e61a22d6c284db7e7077bcb18dd`. #938 Tests and migration audit passed at initial inspection; offline bundle and #939 gates were outstanding. Require all outstanding and candidate gates before merge.

## Scope

Relocate 45 additional test modules (38 Narrative, seven Strategic). Narrative suites cover aftermath, local facts, physical consequences, creative exchange, character/NPC authority, medical, mystery, pacing, time and rendering. Strategic suites cover indirect agency, compound orders, concern exchanges, dynamic developments, model factions, novel interventions and private matrix. See the [cumulative map](r4d8-test-module-map.tsv) for exact names. Preserve all existing helper imports through explicit root adapters, including helpers still in shared root tests. Do not change fixtures or experimental behavior.

38 implementations reuse original blob identities; seven have precisely one reviewed repository-root expression changed from parents[1] to parents[2]: player_recap, indirect_agency, compound_orders, concern_exchange, dynamic_developments, novel_interventions, private_matrix. No runtime or assertion changes. The shared economy/assistance and participant-context suites are not moved merely because the Strategic runner is a consumer; review those explicitly in R4d9.

The map contains 175 track-owned implementations (128 Narrative, 47 Strategic) plus one Actualizer. 64 original root modules remain unclassified. The following inventory is a review queue, not an ownership determination:

- `tests/test_actor_local_authority.py`
- `tests/test_assistance_capacity.py`
- `tests/test_campaign_discovery.py`
- `tests/test_capability_book_projection.py`
- `tests/test_causal_compiler.py`
- `tests/test_chat_handoff.py`
- `tests/test_clock_response_windows.py`
- `tests/test_communications.py`
- `tests/test_compiled_resource_previews.py`
- `tests/test_configuration_evidence.py`
- `tests/test_contextual_event_library.py`
- `tests/test_dependent_events.py`
- `tests/test_draft_compilation.py`
- `tests/test_dxd.py`
- `tests/test_dxd_audit.py`
- `tests/test_dxd_character.py`
- `tests/test_dxd_conditions.py`
- `tests/test_dxd_damage.py`
- `tests/test_dxd_drama.py`
- `tests/test_dxd_fall.py`
- `tests/test_dxd_hitpoints.py`
- `tests/test_dxd_injury.py`
- `tests/test_dxd_inspiration.py`
- `tests/test_dxd_magic.py`
- `tests/test_dxd_magic_effects.py`
- `tests/test_dxd_modifiers.py`
- `tests/test_dxd_morale.py`
- `tests/test_dxd_physical_disability.py`
- `tests/test_dxd_psychology.py`
- `tests/test_dxd_recuperation.py`
- `tests/test_dxd_zed.py`
- `tests/test_e2_preflight.py`
- `tests/test_economy.py`
- `tests/test_faction_context.py`
- `tests/test_generated_composition.py`
- `tests/test_historical_dates.py`
- `tests/test_local_model.py`
- `tests/test_masked_direction.py`
- `tests/test_masked_direction_migration.py`
- `tests/test_metaphysical_sources.py`
- `tests/test_opportunity_latitude.py`
- `tests/test_participants.py`
- `tests/test_pattern_compiler.py`
- `tests/test_pattern_validation.py`
- `tests/test_phase_memory.py`
- `tests/test_play.py`
- `tests/test_private_economy.py`
- `tests/test_private_play.py`
- `tests/test_referee_exchange.py`
- `tests/test_reserve_accounting.py`
- `tests/test_role_history.py`
- `tests/test_runner.py`
- `tests/test_scenario_admission.py`
- `tests/test_scenario_authoring.py`
- `tests/test_scenario_preparation.py`
- `tests/test_scenario_profile.py`
- `tests/test_session_resources.py`
- `tests/test_setting_intelligence.py`
- `tests/test_settlement_activity.py`
- `tests/test_source_compiler.py`
- `tests/test_stock_accounting.py`
- `tests/test_terminal_ledger.py`
- `tests/test_timed_clock_travel_observation.py`
- `tests/test_transition_preview.py`

## Verification

Connector-only preparation; no local execution. CI compares implementation bytes against pinned #939, allowing the seven enumerated root-depth changes, actual root and tests-only discovery, canonical/legacy focused suites, source contract hashes, Agent Pilot repair, full Tests and offline bundle. Require outstanding predecessor checks as well. SQLite lifecycle warnings remain separate.

Next R4d9: classify every remaining module (shared, mixed, track-specific, or migration guard), relocate only justified residual track-owned modules, then close R4 after all gates pass. R5 runtime dependency analysis and R6 compatibility retirement remain separate.

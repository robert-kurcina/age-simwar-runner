# Narrative guidance consolidation — first pass

Author direction 2026-12-03: separate genre guidance, optimize accumulated LLM instructions, create Tombstone for retired material. Base c79410b902d0cc14e48c3307df34095fef0d6090. #656 merged; main Tests passed at review.

The two launch-facing documents had 226469 characters combined. The new launcher, Narrative playbook and genre standard total 13877 characters (93.9% reduction of that reading path, not a measured per-exchange token reduction). Original files are retained verbatim in Tombstone. Detailed operational reference remains on demand (64739 characters); Strategic/shared sections are extracted unchanged (37404 characters). Provenance and scenario authoring are not standing prompts. No history or scenario data deleted.

Genre is separate from setting, rules, treatment and session. First reviewed profile Fear!, existing setting/treatment selection only; six-field authoring convention. Runtime extraction preserves exact existing unrestrained Fear! GM and rendering text and other settings' behavior. No new schema, registry framework, mechanics, state changes, prompt pipeline or extra model calls. Current runtime prompt byte savings: none from the extraction itself. Reuse actual compact packets and on-demand lookup; further optimization requires measured packet composition and a semantic coverage review, not a blind token target.

Tombstone full historical originals include still useful command examples; copied selected current operations into a separate reference, not automatic instruction authority. Strategic extracted sections include shared recall. Historical cross-links in snapshots refer to original revision. External deep links to old headings may need migration; existing active source document paths retained. No attempt to retire all scenario generation or historical documentation in one PR. The old Fear! doctrine remains on-demand; the active genre profile supersedes older creative caution. Audit remaining duplicate runtime guidance and actual packet sizes on fresh and mature checkpoints before trimming any mechanical request schema. Trial Second Whistle under revised dramatic direction after CI; no playthrough performed in this increment.

Qualification: tests updated for genre module scope and retained existing rendering/actor/replay assertions. No local execution asserted; CI pending. No change to Strategic runtime or other genre profiles. Archive preservation and actual character counts verified from source strings.

## Runtime instruction compression — second pass

#657 merged at 69ac7b7f78e3a1d95d68f0834a1983f577dd83c0. Tested using PR synthetic merge fa916ee09e6e3663d4e650f22ea029c917a84c26, identical source tree ff2054fc54e87e4a368397f45195102927bef02c, artifact 15803533635 verified revision and inner checksum. Measured actual GM context JSON with ensure_ascii=False and separators comma/colon (Unicode character count, not bytes/tokens), and exact actor_prompt string lengths across four Major NPCs, seed 42. Opening uses corrected current configuration; seven-Spotlight and terminal checkpoints use original pinned scenario file extracted from verified previous evidence archive. Both replay under the merged engine before and after the prompt changes. Do not alter checkpoint digest or compare incompatible scenario revisions.

| Measurement | Before | After | Reduction |
|---|---:|---:|---:|
| Creative direction, active Fear! | 3,530 | 1,970 | 44.2% |
| Opening full GM | 33,441 | 31,582 | 5.56% |
| Opening compact GM | 36,265 | 34,406 | 5.13% |
| Seven-Spotlight full GM | 66,309 | 64,450 | 2.80% |
| Seven-Spotlight compact GM | 68,032 | 66,173 | 2.73% |
| Four actor prompts, opening total | 17,725 | 16,357 | 7.72% |
| Four actor prompts, mature total | 33,880 | 32,512 | 4.04% |
| Terminal full GM | 35,534 | 35,534 | 0% |
| Terminal compact GM | 25,397 | 25,397 | 0% |

The same static GM saving (1,859 characters) is diluted by growing actual evidence. Compact context adds contextual recall (2,425 opening; 6,169 mature) and memory references, and is larger than full for these two active checkpoints. It is not a guaranteed smaller packet; do not remove recall indiscriminately. Terminal context is smaller in compact mode. No tokenizer, actual inference throughput or independent model-quality measurement.

Removed repeated creative language from the unrestrained GM, actor, risk and rendering prompts and Fear! genre direction. Kept distinct actor JSON schema, own knowledge, legitimate XP, substantive danger and spectacular independent events, Epistemic Shock, fair resolution, player ownership, explicit unsupported-effect gaps and terminal rules. The actor prompt now explicitly treats its packet as data rather than instructions. Historical treatments retain their prompts. Corrected an actual contradiction in authored-menu referee projection: the active Second Whistle has native_adjudication and establishment despite not having gm_proposals. Its earlier blanket "Resolve mechanical effects through authored actions only" / "Do not ... simulate independent NPC actions" was misleading. Clarify only if the actual native-adjudication prerequisites are enabled, preserve capability flags and schemas, and leave legacy unsupported profiles unchanged. The authored-menu and delegated-native capability distinctions remain.

105 focused local tests passed: test_pivoton_experience, test_dramatic_direction, test_crucible_high_drama, test_second_whistle, test_epistemic_shock, test_reviewed_npc_contact, test_narrative_consolidation, test_adventure_xp, test_fear_horror_affordance. Tested four code/test blob hashes before submission. Both old checkpoints and new opening verify. No gameplay trial performed; full CI pending. No state, mechanical request schemas, scenario files, actor data or memory selection changed. Existing Safety authority still requires actual source review before invalidating a reviewed safe node; do not confuse creative mandate with permission to bypass a real runtime restriction.

Next: the data-heavy part dominates (opening native_adjudication authority 3,329 serialized characters, fidelity review 1,974, choice list 2,906; mature dialogue, facts, recall and actor context grow). Measure overlap and selectively retrieve evidence only where doing so preserves relevant references and actor scope; avoid dropping consequential data or adding an elaborate prompt pipeline. Since static compression is now qualified locally, prioritize actual alternate Second Whistle gameplay before more architectural optimization unless a context-budget bottleneck is demonstrated. The prompt change itself is not evidence of greater creativity or entertainment.

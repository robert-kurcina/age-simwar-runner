# Compact projection and retrieval fidelity — SFA.2e

## Defect and correction

The existing compact-history diagnostic is assembled by the referee projection before the private GM Facts collection is attached. Consequently `history_scope.omitted_counts` can be empty even when GM Facts have been trimmed. The selected collection was correct; its diagnostic was incomplete.

The fidelity branch now records the actual number of GM Facts omitted from that direct private collection, only when nonzero, and explains the count's scope. The count is relative to the noncompact GM collection, not a count of inaccessible facts or all missing prompt material. Some omitted records can also appear in contextual recall or the player surface. Both packet modes contain other bounded views. No selection, ranking, retrieval, actor visibility, native state or replay policy changed.

The operational reference explains how to use existing scoped Memory Book queries: GM scope with literal ID/text and optional knowledgeable-actor filter; player scope with known-description queries. An actor filter on a GM query does not make the private payload safe to deliver to that actor.

## Verification

Reconstructed the 107 historical operations previously examined in SFA.1 (Second Whistle trial and Seal economic qualification) and repeated the 13 saved boundary comparisons, including the Epistemic opening. Every state replayed. Every noncompact packet was exactly unchanged; every compact packet was exactly unchanged after excluding only the new diagnostic guidance and nonzero GM Fact count.

| Boundary | Noncompact GM Facts | Compact GM Facts | Corrected omitted count |
| --- | ---: | ---: | ---: |
| Seal after 65 operations | 15 | 13 | 2 |
| Seal terminal after 76 operations | 18 | 13 | 5 |
| Other 11 saved boundaries | — | Same as noncompact | 0 |

Two additional replayable controlled fixtures (Second Whistle Epistemic, authored referee; Boothbay integrated S36, delegated referee) each establish 18 GM Facts. Both retain 13 direct records, including an older current local fact, and report five omissions rather than the prior empty count. All five omitted records in each fixture are retrievable through the existing verified Memory Book. Player scope retrieves the earlier known account without private basis, known_by or hidden supersession links; hidden successor and unshared evidence remain unavailable to the player. GM actor filtering selects the knowledgeable owner without disclosing that successor through PC-scoped queries. Checkpoint bytes, digest, player surfaces, rendering contract and selected direct records remain unchanged. Both controlled full/compact before/after comparisons confirm only the diagnostic changes.

Three new [regressions](../tests/test_compact_fact_fidelity.py) cover authored/delegated paths and the no-omission case. The new tests plus existing GM Facts, narrative memory and narrative consolidation suites passed all 87 tests. The verified source bundle at 1c3ec7d44db8f17036b8b9a9f8aba9269399b6aa was reused; four relevant implementation files and three existing test modules matched the branch before patching. Uploaded implementation and test blobs match the executed local files. Existing SQLite connection ResourceWarnings recur; no full-suite or independent inference claim.

This is a bounded projection diagnostic correction, not broad context optimization. The compact prompt metadata changes and can affect inference or packet digests even though selection and mechanics are unchanged. Keep it on narrative-fidelity; do not integrate into the ongoing root Adversarial GM comparison. Actual automatic recall quality, comprehensive access isolation and whether compactification causes conservative GM behavior remain unqualified. SFA.2f literary and character continuity is next.

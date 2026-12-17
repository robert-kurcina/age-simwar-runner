# R6a2 — canonical regression consumers

Baseline main f37098ef5719fcfff10c33b98b21de5df85429ea, tree e516cc37de6e50959e651065e8ae7dd31d6dfe36. PR #950 passed Tests 49965690162, offline bundle 49965690180, migration audit 49965690147. Recovered public CI bundle artifact 17076107486: verified outer SHA-256 62ac01b750a0c5c65903c0a6e84e0bc8bfd68159512d511813033b4cdfada4ac and inner SHA256SUMS. Merge-test revision 6bb70f97652ea6a3d22752770eaeacfead73ad77 has the identical tree to merged main.

## Scope and review

- 143 Narrative, 54 Strategic and 26 shared/root regression files migrated (223 of 227 static legacy consumers). No path moves, runtime, fixtures, source, admissions, historical evidence, test adapters or gameplay behavior changes.
- Import rewrites derive from the R5d compatibility map. Mixed-owner import statements are split; ordinary mock targets and two embedded subprocess imports point to canonical modules. A normalized AST comparison against baseline finds zero differences after accounting for these namespace changes. Preserve existing legacy CLI invocation in Creative Exchange.
- Four reviewed files retain static legacy runtime imports: test_masked_direction_migration.py, test_persistence.py, test_shared_interfaces.py and test_source_inputs.py. Dedicated Narrative/Strategic runtime ownership tests remain unchanged (dynamic import/CLI witnesses); their negative-import checks and all other explicit compatibility behavior are preserved.
- Static dependency inventory: 215 canonical runtime modules, zero errors. Canonical boundary guard and pinned module ownership pass. Both exact frozen R4 report hashes reproduced. Discovery yields 1,274 cases once in each mode (root and tests-only); no changes to the canonical test IDs.
- New tranche-specific CI check verifies discovery against the exact baseline, the four static exceptions and all canonical runtime blob hashes. Existing permanent guard and frozen reports, full Tests on supported Python versions, and offline bundle remain mandatory.

This is structural maintenance, not an expansion of Narrative or Strategic research. R6b will independently review remaining retained aliases, public commands, test adapters and migration-only guards. Do not delete public or frozen paths based solely on static absence of callers.

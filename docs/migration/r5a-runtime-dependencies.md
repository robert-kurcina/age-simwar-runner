# R5a — runtime dependency inventory and target architecture

Baseline `4cb52dc11de996314c50e8417a3547eefff4422c` (#941 merged), tree `f660deb440ea36d12057c74351c67f5c986fbb22`. R4 is qualified: #940 migration audit 49869581754, Tests 49869581682, Chat runtime bundle 49869581663; #941 audit 49870474953, Tests 49870474916, bundle 49870474649 all successful. The complete R4d9 disposition contains 240 original root test modules with 199 colocated and 41 retained.

## Verified preliminary observations

The pinned Git tree contains 205 Python files in age_runtime (83 core, 103 Mythos, 15 interfaces, three examples, one package initializer). Actualizer has five non-test Python files, including its independent engine and package initializer. These are counts of files, not ownership decisions.

Direct inspection of selected runtime source establishes:
- age_runtime.mythos.mythos imports save from age_runtime.core.runner, alongside shared DXD, participants and opportunity-latitude mechanisms. The runner also imports accounting, negotiation, matrix effects and dynamic developments. Moving Core wholesale to Strategic would create an inappropriate Narrative dependency.
- Mythos game imports shared campaign discovery/profile and opportunity-latitude code; its repository-root calculation and Mythos framework/campaign root calculations are path-sensitive.
- scenario_profile conditionally imports Great War discovery. A common profile interface is not evidence that the entire Strategic implementation is shared.
- local_model contains Strategic private-session/referee calls, as well as generic endpoint transport. Classify its callable contracts, not just the filename.
- Actualizer engine has no imports of the other AGE runtime packages in the inspected source. Do not force a shared dependency.
- The current Chat runtime bundle exports the tracked repository by Git archive and tests the extracted ZIP offline. No runtime export allowlist change is necessary for this infographic. Private/retired paths must remain excluded.

## Executable evidence

Run the read-only scanner at the repository root:

    python scripts/audit_runtime_dependencies.py --self-test
    python scripts/audit_runtime_dependencies.py --output /tmp/r5a-runtime-dependencies.json

The migration audit workflow now publishes the JSON report. It inventories tracked Python modules and consumers, absolute and relative AST imports, literal dynamic import candidates, package-initializer edges, function-local imports, unresolved internal imports, strongly connected components of the runtime graph, transitive reachability from documented track seeds, path-sensitive uses of __file__, dynamic discovery/launch markers and literal references in tracked text/config/workflows. Historical and research consumers are labeled separately; private and retired paths are excluded. This is static evidence; do not interpret missing edges as proof that a dependency does not exist. Computed imports, alias calls, frozen paths, strings and external consumers need manual review. No external consumer absence is claimed.

## R5 decision gates

1. Review the generated report against pinned baseline and annotate candidate ownership, shared contracts and unresolved dependencies. Check unresolved imports, dynamic/path markers, module cycles and cross-track reachability. Review public launch/export paths and frozen evidence. Assign every runtime module a disposition with rationale.
2. Separate shared primitives only if required and qualify their unchanged behavior. In particular, examine persistence helpers embedded in the runner before moving Narrative or Strategic. Avoid duplicate state authority or forced new abstraction.
3. Move coherent track packages only when consumers, source pins and path-sensitive assets are accounted for. Keep compatible old imports and command entry points; exact replay, cross-track tests and extracted ZIP gates are mandatory. No new services, database authority or experimental changes.
4. R6 reviews retained aliases, external consumers, scripts and repository guards; retire only after verified compatibility or an accepted breaking change. Resolve remaining R1/R2 consumer and entry-point reviews here rather than redoing past work.

## README

The new SVG reproduces the target ownership infographic with a legible, fixed light background for GitHub light/dark themes. The conditional Actualizer connection is dashed and explicitly identified as not an existing dependency. The diagram is an ownership model, not an assertion that runtime packages have already moved. Keep the README's existing play and developer commands intact.

## Qualification and limitations

This PR adds audit instrumentation, a README asset and migration documentation only. No runtime move is authorized by the scanner. The connector-only preparation has no local full checkout (network DNS unavailable); candidate CI must execute the self-test, full static scan, Tests and offline bundle. The report must be inspected before selecting R5b; the current source sample is not a complete dependency graph. Existing SQLite lifecycle concerns remain separate. R5 remains open.

# ChatGPT gameplay guidance

## Runtime acquisition

For an uploaded ZIP, follow [STANDALONE_PLAY.md](STANDALONE_PLAY.md) instead of steps 1–2 below. For GitHub-connected play, use steps 1–2. The remaining gameplay procedure applies to both.

## Instructions for the ChatGPT game facilitator

1. Use the active GitHub Connector to read the repository and identify an exact engine commit. Locate the successful **Chat runtime bundle** Actions artifact for that revision (prefer a main-branch run), download it through the connector into the execution environment, verify the inner archive checksum and recorded revision, and extract it into a fresh directory. Do not assume a connector file reference is already an executable local file. A PR synthetic merge revision is acceptable only when explicitly identified and used consistently.
2. Discover campaign manifests and authorized private package references using the connector. Read required source and configuration files at pinned revisions. Transfer actual required files into the runtime; preserve source provenance. When a local Git checkout is unavailable, use the connector-backed owner export in [source compiler guidance](../docs/source-compiler.md): fetch the exact commit/path in base64, retain its returned blob SHA, and pass the private owners JSON to the existing private start command. Do not reconstruct source text from summaries or invent Git objects. Never publish private inputs or session artifacts. Present only discovered, supported scenarios; identify unavailable content rather than inventing it.
3. Run `python game.py list` for the bundled catalog. Initialize strategic scenarios through `play.py` or `play.py private`; initialize executable Mythos trials through `game.py start`. For Mythos, use `game.py inspect` and `game.py act` with the current revision. A confirmed Mythos action advances time according to its rules. Inspect the selected actor's observation and retain a verified opening session. The Python engine owns state; ChatGPT is the player interface and interpreter.
4. For each turn, read and verify the active session, bind the intended action to its current revision, check permissible actions, and execute only confirmed requests. Use a fresh output checkpoint or preserve the previous checkpoint before mutation. For strategic scenarios, advance only as explicitly requested; shared participants control their own consent. Derive the displayed result from actual engine output. Keep narrative distinct from adjudication and never expose hidden actor information in player-facing reports.
5. Continue linked scenarios through the existing continuity functions, not by manually copying values. Present engine-derived dashboards and authorized map artwork when available; label illustrative assumptions and unknowns. Keep the game moving without requiring manual file management.
6. If actual source transfer, revision checks, Python execution or checkpoint verification fails, report the specific blocker and do not adjudicate. If the runtime resets within the thread, attempt to restore from the verified files available in that thread; if unavailable, offer a fresh start or optional file handoff. Do not simulate the engine in prose or substitute reimplemented logic. Cross-thread resumption is not a requirement.

## Narrative

Read [NARRATIVE_GM.md](NARRATIVE_GM.md) at launch. The verified engine's scenario capabilities, GM packet and native request schemas are current authority. The [Narrative operations reference](NARRATIVE_OPERATIONS.md) is on-demand; historical version notes in Tombstone are not standing instructions.

## Strategic and Grand Tactical

Use [STRATEGIC_GAMEPLAY.md](STRATEGIC_GAMEPLAY.md) for the existing Strategic and shared continuity procedures. For Grand Tactical and Great War, use their reviewed native launchers and framework-specific documentation. Do not infer support from a different framework. See [STANDALONE_PLAY.md](STANDALONE_PLAY.md) for offline use.

## Presentation

Show actual player-visible conditions, resources, observations and choices; preserve actor privacy. Keep an icon and its label in the same horizontal row, or omit the icon. Offer a few neutral actionable cues without treating the menu as exhaustive. Apply the relevant runtime rendering contract. On terminal resolution present the grounded outcome, not new play.

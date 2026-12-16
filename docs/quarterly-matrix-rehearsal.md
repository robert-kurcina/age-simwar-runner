# AGE-owned quarterly matrix rehearsal

All engine, campaign, scenario, calibration and testing work belongs to AGE.
Canonical vaults are read-only dependencies. Do not create branches, commits
or pull requests in dependency repositories for AGE work.

The public `strategic/scenarios/quarterly-matrix-synthetic.json` is an eight-turn
mechanical rehearsal using anonymous actors and hypothetical values. It is not
a historical opening or an approved historical roster.

## Local historical configuration

Use the existing ignored `private/` directory or an external private workspace
owned by the AGE operator. Keep the historical scenario JSON, assumption
ledger, source mappings and checkpoints there. Never stage these in public Git
or run them in public CI. The runtime accepts an explicit scenario path:

```sh
python -m age_runtime.core.runner private/quarterly-opening.json --validate
python -m age_runtime.core.runner private/quarterly-opening.json private/checkpoint.json --turns 0 --actor PLAYER_ID
```

Supply each model faction choice through the existing faction packet interface.
Use `--turns 0 --request ACTION --actor PLAYER_ID` to register a player order,
then advance after all model actors have decided. Keep referee checkpoints
private. For the public fixture, substitute its path and `patron_a`.

Resolve historical evidence against pinned local vault checkouts or authorized
connector exports using the existing source reader. The source compiler accepts signed historical-model dates, e.g. `-1524-01-01`.
An abstract quarterly matrix is not a literal Gregorian calendar: use the
historical boundary schedule for quarter labels. A dated evidence reference
pins a reviewed source section; it does not resolve missing numerical facts.
The historical JSON remains unreviewed until private compilation and calibration.

The public fixture uses the same accounting and matrix paths as the historical
draft. Its regression test exercises two independent policy sets and eight
turns, replay, reserve conservation, stock nonnegativity and observation
scope. This is mechanical evidence only when tests pass, not historical
validation, balance testing or experiential qualification.


## Private session integration

For a source-independent rehearsal, wrap the fixture (or a private
self-contained draft) in the ordinary version-1 scenario spec with
`effective_date`, `scenario` and empty `initial_refs`. Create an inventory
entry with status `draft-unreviewed`, the spec's relative path, and explicit
`player_factions` containing the default human actor and any other eligible
perspectives. Do not list autonomous institutions as playable unless intended.
Use a group with status `provisional`. Discovery and rehearsal use the
existing commands:

```sh
python play.py private discover private/inventory.json
python play.py private rehearse private/inventory.json quarterly-matrix-synthetic patron_a private/session.json
python play.py private decision-brief private/session.json
python play.py private pending-factions private/session.json
python play.py private faction-brief private/session.json ACTOR
python play.py private resolve-turn private/session.json private/responses.json --revision REVISION
python play.py private briefing private/session.json
```

Submit or commit the player's confirmed decision before collecting independent
faction responses. Each response uses the exact packet ID and a supported
action or null for abstention; the responses object must cover exactly the
pending factions. A failed response leaves the session unchanged. Resume
from the saved session without re-reading source files. The briefing includes
only actor-visible matrix conditions, owned accounts, costs and recent
consequences. Terminal briefings report objective outcomes and no further
orders. The existing reviewed start path still requires pinned source
compilation and author-reviewed registration.

This first adapter slice accepts accounted matrix scenarios with complete
intervals and one human perspective, without unconditional scheduled events
or constraints. Existing reserve/stock writer restrictions remain intact.
Calendar dates in the adapter are elapsed-day labels, not historical quarter
labels; the Great War opening must still bind the approved quarter schedule.
The CLI supports offline manual/referee exchange; automatic local-model
opposition in the interactive terminal is not yet implemented.


## Positional and capability prerequisites

An optional `matrix_requirements` map binds accounted action IDs to
currently observable bounded matrix properties. For example, a scenario
may require sufficient regional access before an intervention:

```json
{
  "matrix_requirements": {
    "intervene": {
      "regional_access": {"comparison": "at_least", "threshold": 3}
    }
  }
}
```

The example assumes that the action and property already exist. Supported
comparisons are at_least, at_most and equal. All conditions must pass.
The acting faction must have a current report of every condition; hidden
rival resources or intentions cannot serve as implicit eligibility tests.
Use distinct regional properties only where a decision depends on them.
No map topology, automatic adjacency inference, or native PL conversion
is introduced.

The briefing identifies unmet conditions and retains the authored action
as a potential future opportunity. Submitting a request does not guarantee
fulfillment. All requirements are evaluated against the common opening
matrix conditions before any resource debit or matrix contribution. An
ineligible order is reviewed with fulfillment matrix_prerequisite_unmet,
and pays no action cost. Ordinary interval recovery and production still
occur. A competing or preparatory action can open or close an opportunity
for the next interval, not retroactively change the current batch.
Scheduled events cannot write guarded matrix properties. Validated dependent events may change bounded conditions only after the order batch, so their effects change eligibility for the following interval.

This is a bounded prerequisite mechanism, not a complete geography,
permission or capability system. Scenario authoring must establish actual
authority and appropriate property meanings separately.


## Conditional strategic developments

Reuse the existing dependent_events definition and one-shot records. In an
accounted matrix, a due event must fall on an interval boundary. Its
participant must have current visibility of every condition and target.
Conditions may be at_least or at_most. After all orders, accounting flows
and net matrix effects resolve, evaluate the conditions in authored event
order. If met, apply the authored changes within existing matrix bounds;
record the realized deltas in the existing ledger. A missed condition
expires that one-shot event; no automatic retry. The participant sees the
latest interval's outcome and actual visible deltas; other actors see
only their normal reports. These events cannot debit stocks, alter reserve
capacity, grant consent or establish new authority. No new scheduler or
arbitrary model-supplied effect is introduced. Legacy dependent events
retain their original guard and update semantics.

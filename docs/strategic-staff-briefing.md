# Strategic staff briefing interface

Use `python play.py private staff-brief SESSION.json` for a read-only,
actor-scoped structured briefing. The command does not write a checkpoint and
does not depend on a language model. An optional presentation JSON can be
supplied with `--presentation PATH`; the existing
`frameworks/strategic/presentation.json` defines five intervention domains.

A presentation can add explicit, reviewed mappings:

```json
{
  "domains": [
    {"id": "information", "label": "Information and assessment"},
    {"id": "logistics", "label": "Finance and logistics"}
  ],
  "action_domains": {"patron_a_routes": "logistics"}
}
```

An order is classified only when a mapping names an available domain.
Unmapped orders remain available under `unclassified_orders`. The
five-domain default does **not** imply that five legal types of action exist
in every scenario. Mapping is display metadata, not a change to mechanical
action legality or expenditure.

Opening reports show known objectives, visible conditions and owned resources.
Subsequent reports show the actor's reviewed orders from the previous turn,
pending orders, observed net changes and eligible public developments.
The opposition section never exposes hidden faction requests or attributes
a net property change to a particular opponent without observed evidence.
The assessment keeps observable results separate from unknown causal detail.
At completion, the report switches to a terminal assessment and disables
further orders.

Custom orders are currently supported as **expressed intent only**, not
automatic arbitrary-effect adjudication. Existing action IDs remain the
only automatically accounted orders. Proposed novel orders must undergo
explicit referee interpretation, authorization and review in a later
adjudication slice; neither the UI nor a model may silently grant authority
or write matrix properties.

This interface derives solely from the existing player briefing projection.
It does not inspect referee checkpoints for additional facts, maintain a
second state, or change the quarterly matrix experiment. The synthetic
eight-turn scenario remains mechanical rather than historically calibrated.

## Reviewed compound orders

After reviewing a player's free-form intention and the available components,
a trusted referee/player may explicitly confirm two to eight distinct,
accounted action IDs in the same interval:

```sh
python play.py private commit-compound SESSION.json combined-01 \
  --intent "Improve access and cohesion" \
  --actions patron_a_routes patron_a_cohesion --revision REVISION
```

Use the current session revision from the staff brief. Registration is
all-or-nothing; fulfillment is not. Components enter the ordinary simultaneous
accounting batch and may succeed or fail independently, subject to shared
resource conflicts and opening prerequisites. No resources move until turn
resolution. The original intention, order ID and component list are retained
in the existing request ledger and checked by deterministic replay. A rejected
submission leaves the original checkpoint unchanged.

This is a compound execution mechanism, not an autonomous referee or a new
effect language. The trusted caller reviews the interpretation before invoking
the command. It does not support new action capabilities, conditional execution,
or model-faction compound submissions. The eight-component limit is a bounded
interface choice, not a simulated resource constraint.

## Referee-reviewed novel interventions

A trusted referee can now review a free-form intent and register a one-interval
intervention that has no authored action ID. For the synthetic matrix:

```json
{
  "id": "limited-corridor",
  "intent": "Improve routes with limited disruption",
  "rationale": "A smaller intervention within the existing access capability.",
  "funding": {"kind": "reserve", "account": "patron_a", "amount": 3},
  "effects": {"transit_access": 1},
  "requirements": {}
}
```

```sh
python play.py private commit-novel SESSION.json INTERVENTION.json --revision REVISION
```

The command is a trusted referee operation, not a player or model authorization
boundary. The current human participant must own the expenditure account.
The referee must assess the actual intended means, plausibility and authority;
the engine enforces only a conservative mechanical envelope. Effects must
target currently visible bounded properties, use an authored direction and
magnitude, preserve the supporting capability's prerequisites and fit the
authored spending envelope. The aggregate magnitude-to-cost bound is a
conservative admission heuristic, not a calibrated probability or pricing model.
Reserve spending and stock expenditure are supported; transfers and new
commitment slots are not. The authored catalog is not mutated.

The intervention enters the same simultaneous resolution as authored orders.
Pending cost is visible to the owner, not to opponents. Prerequisite failure
or allocation conflict prevents expenditure and contributions. Opposition and
bounds can defeat an otherwise successful intervention. Replay retains the
reviewed specification; it verifies mechanical consistency, not referee identity
or the truth of the supplied rationale.

The earlier intent-only description applies to unreviewed orders. The referee
can now explicitly approve a bounded mechanical specification, but independent
model factions still use the existing action protocol. Truly new capabilities,
different effect directions without precedent, persistent commitments, and
multi-account costs remain outside this implementation.

## Independent faction interventions

The trusted referee may now return a reviewed novel intervention in the
existing faction response, instead of an authored action ID or null:

```json
{"packet_id":"CURRENT_FACTION_PACKET_ID","action":{"intervention":{
  "id":"limited-counter","intent":"Apply limited counterpressure",
  "rationale":"Use existing counterpressure capability.",
  "funding":{"kind":"reserve","account":"patron_b","amount":3},
  "effects":{"transit_access":-1},"requirements":{}
}}}
```

Use only the faction's own packet and decision brief when formulating the
order. The same mechanical capability and expenditure checks apply to
player and model factions. This counts as that faction's single decision
for the interval, is replayed from the recorded specification, and enters
the ordinary simultaneous resolution. No other faction receives the
pending order or its rationale. Existing authored-action, abstention and
negotiation responses remain supported.

This supersedes the earlier limitation on model-faction novel interventions.
The referee must still review plausibility and authority before submitting a
response; accepting this JSON is not automatic LLM adjudication. Full action
count symmetry is not yet achieved: human participants may submit multiple
orders, while each model faction currently has one decision per interval.

## Independent faction intervention packages

A matrix faction may now use one decision to register two to eight simultaneous
interventions, mixing authored accounted action IDs and reviewed novel
intervention objects:

```json
{"packet_id":"CURRENT_FACTION_PACKET_ID","action":{"package":{
  "intent":"Coordinate regional interventions",
  "orders":["patron_b_security",{"intervention":{
    "id":"limited-counter","intent":"Apply limited counterpressure",
    "rationale":"Use existing counterpressure capability.",
    "funding":{"kind":"reserve","account":"patron_b","amount":3},
    "effects":{"transit_access":-1},"requirements":{}
  }}]
}}}
```

Packages are trusted referee submissions, subject to the same per-order
capability, ownership and prerequisite checks as before. Registration is atomic;
fulfillment is independent and uses the existing simultaneous batch. A package
does not establish conditional sequencing, provide extra resources, or allow
nested packages, abstentions, or negotiations inside a package. Duplicate
authored IDs and duplicate novel intervention IDs are rejected. The existing
single-order and abstention response forms remain available. The package counts
as one faction decision and its component records replay together.

This removes the single-intervention restriction but does not impose a global
eight-order cap on human participants, who may submit multiple confirmations.
A shared per-turn action limit, if required, belongs in scenario policy rather
than being inferred from the exchange format. Automatic LLM adjudication
remains separate.

## Free-form referee exchange

Use the existing private session interface. These are facilitator/operator
commands, not required player-facing interactions.

```sh
python play.py private referee-interpret SESSION.json "Improve routes and cohesion"
python play.py private referee-review SESSION.json "Improve routes and cohesion" RESPONSE.json
python play.py private referee-confirm SESSION.json "Improve routes and cohesion" RESPONSE.json --approve APPROVAL_DIGEST
```

The first command produces an actor-local prompt and packet. The model returns
the packet ID, assessment, risks and proposed simultaneous orders. Review is
read-only and stages a detached candidate through the same authoritative
admission path used for confirmation. Gross pending expenditure is reported
against opening balances, including over-allocation warnings. Admission does
not guarantee fulfillment, plausibility, consent or net benefit.

The player or trusted facilitator must approve the exact reviewed proposal
using its approval digest. Stale, altered, empty or unauthorized proposals
cannot be confirmed. Confirmation records the original instruction, assessment,
risks and intervention list together in the request ledger; it does not advance
time. Continue with the existing independent faction exchange and resolve-turn
operation. Replay reconstructs committed rulings without calling a model.

For local inference, use:

```sh
python play.py private referee-local SESSION.json "Improve routes and cohesion" --model MODEL_ID
```

This uses the existing loopback-only OpenAI-compatible adapter, defaults to
http://127.0.0.1:1234/v1 and returns a proposal for review, never automatic
execution. Save the returned response object separately for confirmation.
No provider fallback is performed.

Current limits: the referee packet still carries the full actor-visible
briefing; bounded historical context is the next distinct work item. The
approval digest binds the reviewed content but does not authenticate a person.
Semantic intent and historical plausibility remain trusted facilitator
responsibilities. The exchange is not a complete automated conversational
turn orchestrator. Deliberate waiting uses the existing explicit decision
path, not an unresolved proposal.

## Bounded inference projections (version 2)

Routine referee exchanges now project recent completed order history while
retaining pending orders, complete multi-order groups, current resources,
goals, obligations and capabilities. The default retains the last five
order records plus current/previous-turn records and any complete groups
intersecting that selection. Superseded assessment and establishment
histories use the same recent-record rule. Communications, proposition
sources and negotiation ancestry are deliberately retained until a separate
evidence/receipt-sensitive projection is qualified. This is not a hard token
budget or a claim of constant-size context.

Use `--recall-turn 0` (repeat for up to eight distinct turns) on
`referee-interpret`, `referee-local`, `referee-review` and
`referee-confirm` to retrieve exact actor-visible order records from
specified turns. Use the same selection throughout a reviewed exchange;
the packet ID binds the selection and the session revision. Version 1
unconfirmed proposals must be regenerated; committed rulings and saved
checkpoints are unchanged.

For independent matrix factions use:

```sh
python play.py private faction-inference SESSION.json FACTION --recall-turn 0
```

This returns a single compact observation, derived matrix choices and the
original full-observation packet ID. Submit the usual packet_id/action
response through existing faction-choice or resolve-turn paths. Full
faction-packet, faction-brief, briefing and institutional recall remain
available for authorized inspection. Never supply another actor's
projection to the model. The caller must select the appropriate faction;
these trusted operator commands do not authenticate users.

No authoritative record is deleted or summarized by this projection.
Omitted counts indicate incomplete historical views. If necessary evidence
is missing, retrieve it before adjudicating. Regression cases compare
serialized packet size and exercise retrieval and replay; live model token
usage and long-campaign performance remain unqualified.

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

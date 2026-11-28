# Great War experience — final-cycle design

The aim is a memorable strategic tragedy or triumph shaped by the player, not
a sequence of optimization puzzles or a predetermined historical narrative.
This is AGE-owned design guidance, not a canonical historical source.

## Great War campaign abstraction

The native Great War design is a semantic reference, not a runtime specification.
A future native game engine may implement its complete rules; this testbed needs
only enough mechanical consistency to support strategic position, meaningful
resource management, triggers, events and consequences. The first scenario
remains the eight-quarter opening of 1524–1523 BCE. Do not extrapolate a complete
Twilight Wars campaign or import the 286 CE world map.

| Native concern | Minimum useful strategic representation | Do not implement now |
|---|---|---|
| Position | Relevant regions, presence, access, reach, contested control; only links that constrain decisions | Full hex movement, exact counter placement |
| PL, PR and Domains | Distinct spatial presence, available/committed/depleted reserve, relevant capabilities and eligibility | Automatic PL/PR conversions, exhaustive Domain procedures |
| WON, Economy, RP | Dated productive capacity and sustainable support; explicitly calibrated stocks, costs and interval flows | Full native arithmetic port or invented equivalence between support units |
| Population and welfare | Aggregate demographic capacity, shortages, displacement or deprivation when consequences matter | Individual demographic schedules or unsupported population estimates |
| Military and trade | Aggregate readiness, deployment/support, regional access and economic opportunity costs | Tactical combat, individual formations or global economic model |
| Political and religious relations | Independent mortal authority, patronage, allegiance, legitimacy, consent and obligations where relevant | Omniscient faction control or universal diplomacy simulation |
| Events and Time! | Explicit interval, guarded developments, recovery and due commitments with recorded causes | Native event deck and Time! procedure reproduction |
| Objectives | Asymmetric goals and observable outcomes informed by the native design | Forced canonical ending or unverified native victory conditions |

These are candidate abstractions, not assertions of complete native mechanics.
Use selected pinned source evidence for each consequential rule or property.
Distinguish canonical facts, reviewed adaptations and illustrative values.
No general conversion is assumed between divine presence, reserves, mortal
stocks and population. A Deity's presence does not itself authorize a mortal
institution's resource expenditure.

For the private opening, choose a small set of regions and independent actors
with conflicting goals. Begin with concrete choices rather than a comprehensive
world inventory. For each choice specify position and capability prerequisites,
who authorizes each commitment, what is expended, what may improve or worsen,
what can oppose it, when it resolves, and what becomes observable afterward.
Use existing accounts, properties, events and action definitions where possible.
If the engine cannot express a necessary tradeoff or consent path, record that
gap rather than fabricate a result. A cost may be a debit, a binding commitment,
lost opportunity or accepted risk; distinguish actual cost from possible harm.

An illustrative campaign dilemma: supporting a threatened region may consume
available divine reserve and improve security, but leave another region without
support. A mortal institution may choose its own mobilization policy, incurring
separate material costs and exposing food supply or trade to pressure. If a
shortage threshold is reached, a subsequent eligible event may create new
political or humanitarian stakes. No particular historic event or numerical
effect is implied here. Each step needs an authorized, validated state change
and an appropriate scoped report; consent cannot be inferred from the initial
divine intervention.


## Geographical and demographic source selection

Author direction (2026-11-28): leverage the existing Sarna Len workbooks and
structured map data rather than inventing geographical names, terrain,
road networks or population baselines. All sources remain read-only.

Source navigation is pinned to Sarna Len revision
`fe2d4bcf16f1c127efd92ace8642f1cdd9c739e6` and Great War revision
`da7e1140e92d5450fd82393acc2a15a3ff36a037`. Exact source inventory and
use restrictions belong in [the strategic plan](../PLAN_STRATEGIC.md).
The workbook paths were located, not newly decoded in this increment.

Use the physical-feature topology IDs as candidate stable geographical
references. Select only regions and links relevant to the opening dilemmas.
Terrain and physical connectivity are candidates for historical continuity,
not proof of unchanged coastlines, climate, traversability or infrastructure.
A river or pass is not automatically a usable trade route. A modern road
segment or sailing route does not establish ancient construction, traffic,
permission, security or logistical capability.

Join a dated historical settlement or polity record to a physical reference
only when identity and continuity are supported. Keep the physical ID separate
from period-specific names and aliases, jurisdiction, occupancy, population,
roads, ports, production and control. Preserve uncertainty where a spatial
join is ambiguous. Do not assign exact quantities merely because a later
map contains them. Use historical population evidence or explicit, reviewed
rehearsal assumptions; do not import 286 CE distributions, density totals or
current settlement classes into the 1524 BCE opening.

The scenario should retain only the small set of region, access, presence,
capacity and resource properties that change actual decisions. Express
regional eligibility through existing bounded matrix requirements when
sufficient. Use the existing source compiler for supported references;
workbook cells and geography joins currently require selective private
review and staging, not an implied automatic compiler feature. Record
revision, path, sheet/cell or physical-feature ID, applicable date,
classification and derivation in the private assumption/evidence ledger.
Do not copy restricted source values or maps into public Git.

## Dramatic contract

Each consequential choice should expose a conflict between things the player
has reason to value. A choice is not meaningful merely because a number
changes. The briefing should establish a concrete stake, a credible reason
to act now, materially different courses, and uncertainty about independent
actors. Consequences should return later as changed relationships, access,
resource availability, institutional decisions or opportunities. No outcome
is narrated as achieved until the engine records it.

Use the following authoring targets for the eight-quarter opening. These
are pressure patterns, not mandatory scripted plot beats:

| Phase | Dramatic purpose | Gameplay proof |
|---|---|---|
| Q1–2 | Establish rival interests, attachments and a contested opportunity | Two feasible approaches with different costs; restraint is viable |
| Q3–4 | Bring the consequences of earlier commitments into conflict | At least one prior choice materially changes a subsequent opportunity |
| Q5–6 | Escalate through autonomous institutional choices and resource pressure | A credible counterstrategy or independent development forces reassessment |
| Q7–8 | Convergence of earlier decisions; resolution of outstanding stakes | Distinct endings with gains, losses and unresolved consequences explained |

A quiet quarter is legitimate. Do not artificially create a crisis when
there is no supported cause, or force a betrayal, defeat or canonical ending.
The 6/12/24 Critical Decision pacing targets remain independent of quarters.

## Briefing and choice construction

Start with a short concrete incident or report grounded in actor-visible
state, then explain its strategic significance. Prefer a specific institution,
relationship, threatened commitment or opportunity over abstract global
indices. Give a small set of meaningfully different feasible approaches,
including restraint when relevant; invite a custom intention. Never
promise an unsupported action or invent odds.

The matrix decision brief now exposes opening affordability, authored
contributions, isolated goal tradeoffs, recent own resolutions, remaining
turns and observed changes. An isolated effect is NOT an outcome forecast.
Show the player the price paid even when the net result is unchanged.
Unseen counterpart orders remain private. The LLM may interpret dramatic
significance but may not manufacture ledger changes.

Illustrative, noncanonical choice: an independent council is deciding whether
to maintain a contested transit route. Protecting the route might preserve
access but exhaust resources needed elsewhere; supporting local autonomy may
cost short-term influence; abstaining preserves capacity but lets other
actors determine the result. A council's acceptance cannot be assumed.
This example is a target for scenario authoring, not a claim that consent
mechanics are integrated into the matrix yet.

## Closure qualification

Run at least two distinct player strategies against the same opening and
independent opposition. Preserve the actual recorded choices and outcomes.
Review whether the player could explain the stakes before committing, whether
a later situation arose causally from an earlier decision, whether restraint
was credible, whether opposing actors remained independent, and whether
the ending reflects the player's gains and sacrifices rather than a forced
plot. These are experiential review questions, not automated scores.

The remaining concrete integration work is the private historical opening,
bounded negotiated consent where required, scenario-authored developments,
and quarter-specific presentation through the existing play adapter.
Do not create a parallel narrative engine or a generic drama scoring system.
Historical specifics stay in the AGE private workspace; vaults are read-only.
Stop expanding after Great War delivery and qualification.

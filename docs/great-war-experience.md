# Great War experience — final-cycle design

The aim is a consequential strategic command and management exercise, not
a sequence of optimization puzzles or a predetermined historical narrative.
Plausibility and recorded causality govern outcomes; drama does not.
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


## Distributed divine agency and indirect political influence

Author-approved direction: a strategic faction is a locus of agency, not
necessarily a collective. A Deity is a personable individual whose Prominence
has regional extent; Manifestations and Embodiments provide localized means
of acting within that distributed presence. Multiple local interventions may
serve one Deity's strategic intention. Do not model every Manifestation as
an independent faction or turn the strategic exercise into personal roleplay.

Distinguish the following in the private opening:

| Concern | Minimal representation |
|---|---|
| Identity and motivation | Persistent Deity identity, personality-informed objectives and independent decision policy |
| Prominence | Separate dated regional presence per Deity; overlapping presence is allowed and does not imply exclusive territory |
| Direct intervention | Domain-appropriate, regionally eligible, independently funded contributions to supported conditions |
| Indirect intervention | Manifestation/Embodiment-mediated influence upon Worshippers and their institutions, expressed as actor-specific political pressure |
| Affiliation | Distinct from obedience, institutional membership or control of a polity |
| Authority | The mortal polity or institution retains its own decision authority and owned resources |
| Feedback | Mortal policy, patronage and material conditions can support or oppose later divine presence where the scenario defines a causal contribution |

Use separate matrix properties for presence and the relevant Deity-to-polity
influence relationship, not a global shared patronage score. Distinguish
Worshipper affiliation from effective influence; neither is a percentage
unless the scenario has a reviewed denominator and quantitative basis.
Use only as many regions, affiliations and influence links as produce
meaningful choices. Current normalized calibration units are not native
PL, PR, Domain ratings, population percentages or guaranteed voting power.

A Deity's indirect order may expend its own reserve to change a visible
influence condition through eligible believers. It must not directly submit
a mortal order, spend mortal stock, transfer political authority, assert
consent or set a policy as though the polity had decided it. The independently
controlled polity considers the observed influence, own goals, capacity,
opposing interests and other available evidence when choosing its own
intervention or abstention. The polity can resist, accommodate or cooperate.
Use existing actor-scoped observations, faction motivations, accounted actions
and bounded matrix prerequisites. New pressure established in one simultaneous
batch is normally visible for subsequent decisions, not retroactively inserted
into another actor's opening deliberation. Distinguish observed pressure
from hidden divine intent and actual policy from influence attempts.

No universal influence-to-compliance function, population conversion,
embodiment-count simulator or mandatory allegiance network is required.
Specific direct supernatural compulsion, if relevant, needs separate
source-grounded eligibility and explicit adjudication; it is not assumed
by ordinary influence. Do not grant authority through prose or novel orders
that merely rename an influence capability.

Qualification: a distribution-safe synthetic test must demonstrate that
a regionally eligible divine intervention changes influence but does not
commit mortal expenditure or policy; a subsequent independent mortal
choice can accommodate or resist that influence, with different recorded
results and exact replay. Also test unavailable regional access, simultaneous
opposition and actor-local information boundaries. This tests causal
separation, not historical accuracy or live model behavior. Private
scenario calibration and source reconciliation remain separate.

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

## Staff-exercise contract

Follow the author-approved strategic matrix experience contract in
[PLAN_STRATEGIC.md](../PLAN_STRATEGIC.md). The player acts as a Deity in
strategic capacity, not as an Embodiment in a personal scene. Mortal
institutions and other Deities make independent decisions.

There are no prescribed dramatic phases. A quiet quarter is legitimate;
the severity and timing of developments follow the scenario conditions,
independent decisions and recorded commitments. The eight-quarter horizon
is not eight mandatory Critical Decisions. Preserve the independent 6/12/24
decision pacing targets.

Opening briefing: dated situation, position, immediate pressures and scoped
intelligence. After a resolved interval present player results, opponent
and third-party activity as known, assessment (result, why, cost, main
danger), and options. Use the five strategic domains with two meaningfully
different suggestions where credible, optional communication and explicit
custom-order invitation. Use a concise actor-visible state summary and
end with “Your orders.” Stop; the player chooses. The terminal briefing
instead evaluates objectives and actual consequences. This reporting
sequence does not give opponents access to undisclosed current orders or
change simultaneous accounting.

## Decision construction and adjudication

Use concrete reports, not authored incidents or dramatic scene-setting.
Explain actual conditions, material tradeoffs, uncertainty and outstanding
commitments. The matrix decision brief exposes opening affordability,
authored contributions, prerequisites, isolated goal tradeoffs, recent own
resolutions, remaining turns and observed changes. An isolated effect is
not an outcome forecast. Show actual costs even when the net result is
unchanged. Never manufacture a crisis or imply hidden knowledge.

Offer authored interventions as reliable mechanical affordances, not an
exhaustive menu. Assess a custom intention on its merits: rationale,
authority, preparation, target, costs, constraints, independent opposition,
timing and feasible consequences. Map it to supported operations or an
explicitly reviewed bounded ruling. Unsupported effects remain unresolved.
Do not directly mutate state, infer another faction's consent or promise
partial success without an accountable mechanism. Persist accepted
adjudication inputs so replay does not require model inference.

Illustrative, noncanonical choice: an independent council controls a
contested transit route. The player may expend divine reserves to support
access, preserve capacity for another region, seek cooperation on alternate
terms, or propose a different feasible approach. A council's acceptance
cannot be assumed. The actual effect depends on validated commitments,
position, opposition and state. This is a scenario design target, not a
claim that negotiated consent or custom rulings are already integrated.

## Closure qualification

Run at least two distinct strategies against the same opening with
independent opposition. Use the strategic plan's acceptance checklist.
Demonstrate custom-order agency, credible partial outcomes, adaptive
opposition, scoped intelligence, actual costs, causal consequences and
meaningful final objective assessment. Compare actual choices and outcomes,
not prescribed plot beats. A compressed player state summary is not a
complete resume artifact; keep the validated private checkpoint.

The remaining concrete work is private historical opening, staff-briefing
delivery, flexible adjudication and only those additional mechanisms that
actual gameplay requires. Historical specifics stay in the AGE private
workspace; vaults are read-only. Stop expanding after Great War delivery
and independent qualification. Author-led UAT remains mandatory.

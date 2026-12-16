# Fear! character design standard (trial)

Use DXD Book III's five-stage sequence for the PC and consequential principal NPCs. Minor characters use minimal profiles, developed and retained when relevant. Curate established adults from scenario biographies rather than randomly regenerating their identity. Unknown personal details remain null until grounded and committed; do not infer ancestry, religion, sex or gender from names. The original scenario is narrative source authority; executable profiles are explicit adaptations.

| Stage | Fear! properties |
|---|---|
| Background | Origin region/settlement, current residence, age group/age, demographics, heritage, social rank, personality, formative event, Disabilities, beliefs. |
| Intrinsics | Earth Human baseline, nine curated non-derived Attributes, MOV and SIZ (legacy ZED compatibility only), Trade, Profession, Wealth Rank. |
| Proficiencies | Native Skills, Abilities, Talents and languages with Levels and required specializations. |
| Properties | Existing body profile indices, derived dimensions, movement, physical properties, Concern capacities. |
| Utilities | Name/identity, equipment, Relationships, other established assets. |

Use a small provisional Social Rank convention: 0 marginalized/dependent, 1 ordinary worker or resident, 2 established professional or proprietor, 3 locally prominent official or professional, 4 local civic elite; higher ranks only when a scenario supports them. Rank is scoped standing, not universal obedience or a proxy for ethnicity. Institutional authority is separate. Wealth Rank is a provisional economic standing index; actual cash is independent. No Sarna Len wealth generation table or conversion to currency is implied. Use broad existing Trade categories when a sensible fit exists; specific Profession is historical. Do not mechanically award Sarna Len Trade benefits. Earth Human is a baseline, not a fictional Sarna Len lineage. PML, spells and magic items remain absent unless supported; derived ZED is retained solely for current runtime compatibility. Author-approved: Affinity is optional for Fear! and its use is deferred. New Fear! body definitions may omit Affinity; the runtime records no selection and supplies neutral ZED 7 solely to satisfy the legacy twelve-Attribute schema. Existing explicit valid Affinity values and their ZED remain unchanged for checkpoint compatibility. Do not present the neutral value as native Affinity, a magic capability or a meaningful Test modifier. Sarna Len retains strict native Affinity and ZED. Approved additional Trade sets: Politician and Bureaucrat as Academic; Artisan as Service (all INT, KNO, POW). No universal Affinity mechanics or Core DXD source amendment.

Source: [DXD Book III](https://github.com/robert-kurcina/vault-sarnalen/blob/main/book-rewrite/02_Master_Manuscript_Entries/03_Character_Creation.md), [Book IV](https://github.com/robert-kurcina/vault-sarnalen/blob/main/book-rewrite/02_Master_Manuscript_Entries/04_Character_Options.md), [Book II](https://github.com/robert-kurcina/vault-sarnalen/blob/main/book-rewrite/02_Master_Manuscript_Entries/02_DXD_Core_Rules.md#SL_594_gathering_dms).

Use actual native effects: Investigate finds difficult clues; Persuade advances claims; Suss detects lies/bluffs or interprets unfamiliar social meaning, not general visual acuity; Reasoning requires adequate information; Grit modifies Resilience and Morale, and ignores initial Fear tokens; Discipline concerns self-control. Gossip has native culture/duration constraints, not a universal interview bonus. Addict > Drunkard and contextual Emotional are recorded; full trigger/Discipline/status procedures remain pending. Do not automatically equate PTSD with cowardice or Phobia. No arbitrary NPC modifiers or blanket Skill bonuses. Use existing modifier gathering, named owned sources, applicable context and native diminishing Levels/explicit effects. A profile is not proof every mechanical effect is implemented.

Boothbay v31 retains existing Investigate 2/Persuade 1 numerical levels (renamed from legacy aliases), adds provisional biography-grounded Skills and profiles for six principal characters. Body/Attribute records remain authoritative, not duplicated. Profile metadata such as unknown languages or wealth/standing is descriptive until an applicable mechanic exists. Major NPCs that are not yet active remain non-interactable. Complete mechanical chargen, training expenditure, native Addict/Emotional triggers, wider NPC Skill opposition and automatic trait applicability are pending. No source corpus edits.

## Experienced professional progression (Fear! v34)

Age Group Rank and Professional Rank replace PML as the principal design axes; no PML surrogate or lifetime XP simulation. Retain Book III Human age-group thresholds (24 Adult, 40 Mature, 56 Middle Age, 76 Elder) provisionally without Sarna Len biological bonuses. Curated ages/ranks are adaptation choices. Record current Trade, Profession, professional rank, occupational title, former careers and attained ranks; preserve one owned level per Skill with its training source. Former careers do not grant current institutional authority. Career lists are in `professional-progression.json` (snapshot bundled in Boothbay). Native Book IV Warrior Ladder uses the entire career set; A/B/C counts are additional qualifications. Qualification is not promotion. Historical appointment, actual competence, and age are distinct; do not force novice Age Rank minus 3 limits onto fast-tracked adults. No blanket rank DM. Warrior professions: Soldier, Veteran, Enforcer, Government, Trooper. Other careers provisional.

Fast-track bonus SP = age years + 3 × Professional Rank, omitting 10 × PML; cumulative Skill cost = IM × L × (L+1)/2. Audit costs against this budget, not a spendable lifetime balance. Existing profile baselines are curated, not historical XP transactions. Ordinary ongoing professional XP remains 10/month; 100 XP converts to 1 SP. Native source soft limits and rank bonus apply; ordinary purchased Attribute growth provisionally capped at +3 with no PML adjustment. Attribute improvement uses native IM × desired increment in SP/months. No live training transactions, promotions, aging, wealth conversion, or full Attribute/disability creation budgets yet. High-rank affordability requires qualification; do not fabricate extra SP. Six Boothbay profiles are provisional and career-qualified, with Skill-only audit. Source: Book IV Warrior Progression (SL_3151), Book VII Fast-tracking and Character Progression (SL_8455, SL_8486, SL_8519, SL_8609).

### v37 — automatic affordance enforcement

Author decision: lightweight age-simwar-runner automatically enforces applicable Character Hooks, Disability effects and Character Emphasis, with automatic Inspiration retained. Full-stack AGE should restore explicit player enactment/invocation UX; do not mistake this runner policy for a DXD or SH44SER canon change. Native objective Genetic/Intrinsic restrictions remain compulsory; automatic adjudication never authors the PC's voluntary decisions. Scope Hooks to recorded facts and committed context; do not count a fact twice through Skill, Inspiration, Disability, or persistent adjustment. Initial automatic Hook examples: professional scrutiny during police inquiry (-1, 5 XP) and tenacity during pressured evidence relay (+1). XP follows an executed adverse Test, not mere presentation, with one award per Test and concern per Scene identifier; schedule +1/+2/+3 or greater equivalent adversity = 5/10/20 XP. Contextual native penalty dice use +3 per die as award valuation; not a change to ordinary dice resolution. Persistent adjTN circumstances and semantic duplicate detection remain deferred. Scene identifiers are conservative deduplication across revisits. No manual Hook command. Character Emphasis XP is tracked separately from curated creation audit; conversion/spending deferred. CI pending; restart earlier Boothbay checkpoints.


## Bounded native sheet binding — DXD testbed

When a five-stage character profile is supplied, initialization verifies
identity and body/Attribute links, Trade/PML agreement, native Skill and
Trait Levels, Skill-source coverage where supplied, PC proficiency agreement
with executable configuration, and existing Fear! professional qualification
and Skill-only budget checks where configured. No new rules or capabilities
are granted. These checks apply to the existing curated Boothbay sheets;
Castine and Ram Island retain authored mechanical-only records rather than
claiming full native sheets. Both full and compact private GM packets expose
the current native character context for the PC and relevant NPCs; current
mechanical values govern, opening definitions provide characterization.
This is not comprehensive DXD construction, source entitlement validation,
generated scenario admission or evidence of experiential quality.

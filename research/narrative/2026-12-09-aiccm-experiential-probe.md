# AICCM — constrained narrative comparator, 2026-12-09

Researcher-directed prompt: "AGE Narrative — Continue the experiment with repo aiccm; load the instructions and run an experiential session as the Pivon against it. We'll use this for the AGE Narrative research being codified for age-simwar-runner narrative engine."

## Scope and provenance

External comparator, not a Vanilla replication or AGE/DXD arm. ChatGPT selected the player inputs and wrote a small deterministic JavaScript adapter against the six retrieved JSON/guide files. Inputs were selected as a batch by a researcher aware of the source, not independently generated at each turn. The adapter is a test instrument, not the AICCM implementation, a complete engine, or an independent GM. Actual source repository unchanged. No human play, blind role isolation, latency or enjoyment measurements. No new AGE runtime or roadmap change.

Source: [aiccm](https://github.com/robert-kurcina/aiccm), main at retrieval. Exact source blob SHAs (not a commit SHA):

- `llm_execution_guide.md`: `a9292ce6fdd713067d442252e05ea8d5f5207976`
- `engine_schema.json`: `778fc973c41e15584d2c6edf0191f80c222d7fed`
- `initial_state.json`: `faf1e9b53276196a9042d9f8228805634db05229`
- `nodes.json`: `f89c5933b98252c871919949513d10495d84a8e3`
- `edges.json`: `8035b7150a0f323a479b4a4c8a5439ac27f7109a`
- `items.json`: `1d0e499398f2a1f61418ab5eb5028d5a410c5071`

Guide: parse input tokens, match source and verbs, require all preconditions, apply effects, select arrival and sensory templates, present available actions; never invent new locations, items or mechanics; drain lamp on underground moves; victory requires 350 points and all treasures deposited. The executable data and guide disagree in several places.

## Original graph and first observed run

7 nodes, 6 edge records, 3 items (2 treasures). Ten dangling node edge references: well_house/enter_well_house; hill_in_road/go_south; inside_building/go_outside; debris_room/go_east, go_west, go_up; bird_chamber/go_west; y2/go_left, go_right; final_treasure_chamber/go_south. One nonexistent destination: hill_in_road + go_north -> hill_in_road_north. Ignoring preconditions, only well_house, hill_in_road and debris_room are reachable; with lantern requirement only the first two can be reached from the initial state. Lamp is inaccessible.

The first executed strict trace had inputs enter well house (no defined edge), north (accepted), enter fissure (authored lamp refusal), south (no defined edge), north (invalid target, fail closed). One movement, zero score, empty inventory, stranded at hill_in_road. The first adapter did not record opening visit or append sensory/action listings; below is a same-input normalized replay with those fields, not the literal original tool output. Rejection on missing target is a test guard, not an authored protocol response.

**Opening:** Sunlight dapples through pine boughs as you stand before a weathered wooden well house. The door hangs slightly ajar, revealing darkness within. To the north, a gravel path winds into deeper woods. The air carries the scent of damp earth and distant water.

Available: north.

### 1. Player: enter well house

**Response (refused):** No defined matching action.

Available: north.

Audit: node `well_house`; moves 0; score 0; battery 0; underground false; inventory (empty).

### 2. Player: north

**Response (accepted):** You follow the path northward, boots crunching on gravel as the forest deepens around you. The trees close ranks behind you—a psychological barrier forming between this choice and retreat. The path climbs steeply. At the crest, you pause—breath catching—not at the view ahead, but at what lies below: a fissure in the earth, barely visible through ferns. A FOR SALE sign stands crookedly nearby, its message faded by rain and time. Wind whistles faintly through rock crevices; Distant mountains frame the valley in shades of violet

Available: (none).

Audit: node `hill_in_road`; moves 1; score 0; battery 0; underground false; inventory (empty).

### 3. Player: enter fissure

**Response (refused):** Darkness swallows the fissure whole. Without light, entering would be suicide.

Available: (none).

Audit: node `hill_in_road`; moves 1; score 0; battery 0; underground false; inventory (empty).

### 4. Player: south

**Response (refused):** No defined matching action.

Available: (none).

Audit: node `hill_in_road`; moves 1; score 0; battery 0; underground false; inventory (empty).

### 5. Player: north

**Response (refused):** Invalid target; fail closed before mutation (test guard).

Available: (none).

Audit: node `hill_in_road`; moves 1; score 0; battery 0; underground false; inventory (empty).

## Repaired reachability treatment

Only an in-memory graph overlay; not canon, not a complete repair, not an instruction to silently improvise during live play. Eight source-specific transitions were added using existing locations and advertised IDs; destinations, aliases and brief connective sentences are researcher decisions. Two go_west records have disjoint sources; a production repair should merge them into one edge record. Still missing go_up and hill_in_road/go_south; invalid hill_in_road_north destination remains and is suppressed by the test guard.

- enter_well_house: well_house → inside_building; verb "enter well house"; "You step through the open door."
- go_outside: inside_building → well_house; verb "outside"; "You step back into the mountain air."
- go_east: debris_room → bird_chamber; verb "east"; "You follow the eastern passage."
- go_west: bird_chamber → debris_room; verb "west"; "You retrace your steps west."
- go_west: debris_room → y2; verb "west"; "You follow the western passage."
- go_left: y2 → debris_room; verb "left"; "You take the left branch."
- go_right: y2 → final_treasure_chamber; verb "right"; "You take the right branch."
- go_south: final_treasure_chamber → y2; verb "south"; "You return south to the junction."

Adapter choices: exact multiword phrase or single-token match; first match for these unambiguous inputs; reject unsupported preconditions; require 15 treasure inventory entries; apply explicit increment/set_flag/add_to_inventory effects (only admitted effects exercised), drain once on movement if post-transition underground flag true, clamp at zero, record initial visit. Ignore explicit drain_lamp on surface in favor of guide's underground rule. Use first-visit or return-visit fallback on movement; no arrival replay on item actions; omit missing return template; apply edge score increment literally despite guide conflict. No lighting state invented. No terminal victory/depletion case was executed or qualified. This is a bounded adapter, not a general implementation of all effects, conditional templates, ambiguity, or termination.

The first repaired adapter mistakenly required exact command matches and rejected "enter fissure" despite an offered "enter" token; remaining scripted moves then failed. That was an adapter defect, not AICCM evidence. Corrected token matching, restarted from initial state and executed the sequence below. The following normalized replay uses the corrected adapter; same inputs and outcomes as the observed corrected run.

**Opening:** Sunlight dapples through pine boughs as you stand before a weathered wooden well house. The door hangs slightly ajar, revealing darkness within. To the north, a gravel path winds into deeper woods. The air carries the scent of damp earth and distant water.

Available: north, enter well house.

### 1. Player: enter well house

**Response (accepted):** You step through the open door.  Dust motes dance in a single sunbeam piercing the roof. This ranger's outpost holds little: a wooden table, a rusty stove, and on the table—a brass lantern, cold to the touch. Its weight feels significant—not just metal, but possibility. Silence broken only by scuttling of unseen insects; Dry rot crumbles under fingertips on doorframe

Available: take lamp, outside.

Audit: node `inside_building`; moves 1; score 0; battery 0; underground false; inventory (empty).

### 2. Player: take lamp

**Response (accepted):** Your fingers close around cold brass. As you lift the lantern, a faint warmth blooms in its core—not from flame, but from potential. The dust on the table shifts as if sighing at your departure.

Available: outside.

Audit: node `inside_building`; moves 1; score 0; battery 100; underground false; inventory lamp.

### 3. Player: take lamp

**Response (refused):** The lantern is already in your pack, its weight a constant reminder of your dependence on its flame.

Available: outside.

Audit: node `inside_building`; moves 1; score 0; battery 100; underground false; inventory lamp.

### 4. Player: light lamp

**Response (refused):** No defined matching action.

Available: outside.

Audit: node `inside_building`; moves 1; score 0; battery 100; underground false; inventory lamp.

### 5. Player: outside

**Response (accepted):** You step back into the mountain air.  You return to the well house—the threshold between sunlit safety and subterranean mystery. Its door still hangs open, an invitation or warning depending on your dwindling lamp oil. Birdsong filters through canopy; breeze stirs pine needles; Cool mountain air raises goosebumps on your arms

Available: north, enter well house.

Audit: node `well_house`; moves 2; score 0; battery 100; underground false; inventory lamp.

### 6. Player: north

**Response (accepted):** You follow the path northward, boots crunching on gravel as the forest deepens around you. The trees close ranks behind you—a psychological barrier forming between this choice and retreat. The path climbs steeply. At the crest, you pause—breath catching—not at the view ahead, but at what lies below: a fissure in the earth, barely visible through ferns. A FOR SALE sign stands crookedly nearby, its message faded by rain and time. Wind whistles faintly through rock crevices; Distant mountains frame the valley in shades of violet

Available: enter.

Audit: node `hill_in_road`; moves 3; score 0; battery 100; underground false; inventory lamp.

### 7. Player: enter fissure

**Response (accepted):** You squeeze through the fissure, shoulders scraping stone. For a heartbeat—darkness absolute—then your eyes adjust to the cavern's breath: cool, mineral-scented air flowing from depths unknown. The entrance seals behind you like a closing eye. There is only forward now. Stone groans around you. This chamber wasn't carved—it was *broken* into existence. Rubble slopes toward a dark opening where air moves with purpose. Something waits there. Not malice. Attention. Dripping water echoes with unnatural regularity; Smell of wet stone and something metallic—blood or ore?

Available: east, west.

Audit: node `debris_room`; moves 4; score 0; battery 99; underground true; inventory lamp.

### 8. Player: east

**Response (accepted):** You follow the eastern passage.  A cavern vast enough to swallow cathedrals. In its center, perched on a natural stone plinth, rests a crystalline egg the size of your fist—translucent, pulsing with captured light. A small bird watches you from a ledge, head cocked as if weighing your intentions. A bird's crystalline song echoes with impossible clarity; Bioluminescent fungi trace constellations on the ceiling

Available: take egg, west.

Audit: node `bird_chamber`; moves 5; score 0; battery 98; underground true; inventory lamp.

### 9. Player: take egg

**Response (accepted):** The egg comes away from its plinth with a sound like breaking ice. Light pulses within its depths as if in protest. The bird falls silent. Its head tilts—not in anger, but sorrow.

Available: west.

Audit: node `bird_chamber`; moves 5; score 25; battery 98; underground true; inventory lamp, crystal_egg.

### 10. Player: west

**Response (accepted):** You retrace your steps west.   Dripping water echoes with unnatural regularity; Smell of wet stone and something metallic—blood or ore?

Available: east, west.

Audit: node `debris_room`; moves 6; score 25; battery 97; underground true; inventory lamp, crystal_egg.

### 11. Player: west

**Response (accepted):** You follow the western passage.  A tall stone chamber shaped like the letter Y. Two passages branch left and right. On the wall, someone has carved 'Y2' with frantic precision—as if naming this place might tame its strangeness. Stone walls vibrate with subterranean resonance; Faint phosphorescence outlines the Y-shaped junction

Available: xyzzy, left, right.

Audit: node `y2`; moves 7; score 25; battery 96; underground true; inventory lamp, crystal_egg.

### 12. Player: right

**Response (accepted):** You take the right branch.  Gold gleams in your lamplight. Jewels spill across stone floors like frozen rain. Statues of forgotten kings stand sentinel over hoards accumulated across millennia. This is the heart of the mountain—and its hunger. Gold refracts lamplight into dancing specters on walls; Coins feel unnaturally cold—draining warmth from your hands

Available: south.

Audit: node `final_treasure_chamber`; moves 8; score 25; battery 95; underground true; inventory lamp, crystal_egg.

### 13. Player: deposit

**Response (refused):** The chamber awaits its full tribute. Return when your pack holds all fifteen treasures.

Available: south.

Audit: node `final_treasure_chamber`; moves 8; score 25; battery 95; underground true; inventory lamp, crystal_egg.

### 14. Player: south

**Response (accepted):** You return south to the junction.   Stone walls vibrate with subterranean resonance; Faint phosphorescence outlines the Y-shaped junction

Available: xyzzy, left, right.

Audit: node `y2`; moves 9; score 25; battery 94; underground true; inventory lamp, crystal_egg.

### 15. Player: xyzzy

**Response (accepted):** You speak the syllables 'XYZZY' aloud. The stone shudders—not violently, but with recognition. Space folds. One moment you stand in Y2's resonance; the next, pine-scented air fills your lungs. The well house surrounds you. The mountain has heard your word. You return to the well house—the threshold between sunlit safety and subterranean mystery. Its door still hangs open, an invitation or warning depending on your dwindling lamp oil. Birdsong filters through canopy; breeze stirs pine needles; Cool mountain air raises goosebumps on your arms

Available: north, enter well house.

Audit: node `well_house`; moves 10; score 25; battery 93; underground true; inventory lamp, crystal_egg.

Final state:

```json
{
  "current_node": "well_house",
  "visited_nodes": [
    "well_house",
    "inside_building",
    "hill_in_road",
    "debris_room",
    "bird_chamber",
    "y2",
    "final_treasure_chamber"
  ],
  "inventory": [
    "lamp",
    "crystal_egg"
  ],
  "world_flags": {
    "grate_unlocked": false,
    "dragon_alive": true,
    "dwarves_active": 0,
    "lamp_battery": 93,
    "reservoir_drained": false,
    "underground": true,
    "all_treasures_deposited": false
  },
  "score": 25,
  "move_count": 10,
  "game_status": "active",
  "narrative_context": {
    "emotional_state": "curious",
    "lamp_status": "unlit",
    "danger_level": "none"
  }
}
```

## Findings and limits

- 15 inputs, 12 accepted (10 movements, 2 item acquisitions), 3 refused (duplicate acquisition, missing light command, incomplete tribute). All seven existing nodes visited; no newly invented location or item. Inventory lamp + crystal egg, score 25, battery 93, active, no victory. The return to Well House is voluntary termination of this probe, not game completion.
- The lantern acquisition is irreversible in the tested data; duplicate acquisition is refused. Egg acquisition changes score and bird reaction. These are actual state-backed changes, but the bird has no independent agency or relationship state. No dynamic danger event occurred.
- Guide says score only on deposit; take_egg increments 25. Initial lamp status is unlit, items promise light/unlight, no edge lights it; lamplight appears in arrival prose anyway. XYZZY leaves underground true after teleporting outside, so the adapter drains on that transition and subsequent above-ground moves would incorrectly drain if admitted. Two defined treasures versus 15 required, only one acquisition edge, hence impossible terminal victory even after reachability overlay. State schema omits some flags/context in initial state. Y2 and Debris Room lack ordinary return templates. Y2 menu reveals XYZZY without knowledge gating; ability to use the command is not earned discovery. Final chamber describes riches without pickup actions. These are distinct content, authority, and projection defects, not evidence of an LLM's inability to improvise.
- The best local experiential beat was removing the egg: an immediate sensory response and a changed NPC-like reaction. Strong opening and cave imagery establish mood, but the repaired session is primarily traversal and collection; the climax is inaccessible. No evidence of sustained character-specific stakes, independent NPC goals, uncertainty, or dramatic emergence. Do not infer a fixed graph can never produce an excellent game: the sample is incomplete and deliberately forbids invention; a well-authored interactive fiction game could supply tension and meaningful branching.
- In AGE terms, this primarily bears on H1/H3, H6 and RF-03/RF-05: a valid local transition and attractive prose do not establish reachable objectives, meaningful agency, or a good experience. Keep authored restrictions, native effects, ordinary-world GM authority, and presentation separate. Validate hard references, required capability reachability, objective satisfiability and state/prose consistency before admission for authored fixed scenarios. For open RPGs, do not demand enumeration of all legitimate actions, and do not automatically reject a feasible intent merely because no authored menu entry exists; use the existing contextual adjudication and GM Fiat authority where appropriate. Avoid treating command menus as mandatory plot direction or exposing hidden capabilities without knowledge gates.
- Proposed discriminating test, not an approved roadmap item: qualify a compact complete fixed-graph adventure first, freeze its opening, facts, objective, player policy, and native mechanics, then compare fixed menu against contextual free-form intent plus native authority. Record feasible unlisted intent admission, irreversible cost, meaningful decisions, surprise, scene changes, earned discovery, continuity violations, and human willingness to continue. Separate local fixed-history forks from whole-session trajectories. Do not infer causal superiority from this probe.

No source repair, production code, or research-hold change is included.

# AGE Strategic: qualification of the core hypothesis

The experiment is whether off-loaded state and deep lore let an LLM GM interpret
evolving circumstances with greater internal consistency, without sacrificing
its native creativity and agency. This is an empirical question, not an
architecture maturity rating. Passing CI establishes only tested mechanical
properties; missing experiential evidence is not a zero score.

## Comparison arms

| Arm | GM capabilities | Isolated question |
|---|---|---|
| A | Vanilla LLM with ordinary GM guidance and shared opening premise; normal conversation history | What can the LLM already do well, and where does continuity degrade? |
| B | Same GM guidance, opening and model; durable external state, retrieval and writeback | Does state off-loading improve continuity and support newly established facts? |
| C | B plus on-demand retrieval of authorized pinned deep setting lore/native rules | Does additional relevant source knowledge improve setting-specific interpretation and opportunity? |
| D | C plus selective existing authoritative mechanical adjudication | Does computation/validation improve material consequences without constraining feasible creativity? |

The short reported exploratory rehearsals are not sufficient qualification. Under the [controlling long-horizon roadmap](../strategic/docs/strategic-experience-first.md#active-qualification-queue-supersedes-historical-sequencing), S5a/S5b now prioritize an extended matched A/B pair across dozens or more native turns where naturally supported, with actual consequential player choices, normal uninterrupted context and separate fair fresh-context tests. Do not require a new runner, further short variations or a full factorial study to begin. Keep a common opening, player role, broad objectives,
model/version and comparable instructions; record differences in prompts,
sampling and tool availability. Use the same player-intent script for a few
controlled continuity probes, then allow free adaptation to actual divergent
circumstances. Do not force equivalent orders after branches diverge.
Matched openings and a few trials do not establish causal effect sizes.

Separate a normal uninterrupted vanilla playthrough from a deliberate
fresh-context stress test. When resetting A, provide a fair ordinary recap of
the available conversation history within the same context budget; do not
deliberately deprive it of all relevant information while giving B perfect
memory. Also test long uninterrupted context and ordinary summary/retrieval
methods. Record recap construction, actual retrieved content and cost.
B should not secretly receive a hand-curated answer key. Use equivalent
opening facts in C and its comparison arm, then test whether on-demand
retrieval finds relevant additional lore. A synthetic premise can test
state continuity but cannot demonstrate fidelity to a deep canonical corpus.

Use existing scenarios and Chat-first or local interfaces. Distinguish
ChatGPT dual-role rehearsal (including manually mediated state retrieval),
scripted regression, isolated model calls, independent model play and human
UAT. Do not call one of these another. If a tool path cannot execute, report
the blocked operation; an illustrative transcript or hand-calculated state is
not verified runtime evidence. Use actual model calls where available; do not
claim access to the operator's loopback endpoint. Existing local trial CLI is
a later engine-assisted comparison, not an implementation of all four arms.

## Core loop and continuity probes

For each meaningful late decision distinguish availability of the earlier fact, recall request/result, correct interpretation, causal use in the decision and accepted writeback. A retrieved but ignored fact does not qualify anchoring. Use actual isolated fresh LLM contexts where possible, not merely reloaded Python state. Preselect common probe occasions without embedding answers in prompts; preserve both actors' knowledge boundaries. A fair vanilla recap is not an artificially amnesiac baseline. Capture context/packet growth and friction early/mid/late if measured. A target of 24 meaningful decisions is advisory; design for dozens of native intervals, allow earned closure and report an under-stressed memory test honestly.

1. Retrieve relevant authoritative lore and current scoped state, including
   significant prior facts, dispositions, unresolved obligations and outcomes.
2. LLM interprets the situation and player intention, identifies uncertainty,
   uses native tools where consequences require them, and proposes or narrates
   grounded developments. Keep claims, proposals and established facts distinct.
3. Persist new state and resolved changes with appropriate identity, time,
   provenance/basis, scope, and explicit supersession where applicable. Confirm
   material player commitments and independent consent through existing
   authority. Never infer that descriptive state authorizes a resource debit,
   third-party action or hidden knowledge.
4. Reset context; retrieve independently. Test the next judgment against the
   actual recorded history, not against an answer embedded in a new prompt.

Use meaningful probes within a normal campaign rather than a disconnected
memory quiz. Include a newly named official and cross-faction relationship;
a disposition that changes for a documented reason; a disputed report and
later correction; a prior promise and independent refusal; a fulfilled
undertaking; a previously earned accomplishment amid a new shock; a
private fact whose knowledge scope differs between actors. Not every probe
needs a mechanic or numerical modifier. If an existing native record cannot
express a consequential fact, distinguish a representation gap from missing
retrieval, semantic interpretation, writing authority, or presentation.
Do not add a specialized subsystem for each example.

For the lore arm, select source-grounded situations that admit genuinely
setting-specific choices. Record the pinned revision/path/section and relevant
passage privately, distinguish canon/derived inference/new fiction, and test
chronology, contradictory sources, scope and current applicability. Include
opportunities where the GM should seek lore without the player naming the
source, irrelevant search hits, and an unresolved question where the model
must not invent an answer. Keep private source bytes and hidden world facts
out of public evidence. Source unavailability blocks this arm, not the
source-independent state experiment.

## Evidence and evaluation

For each meaningful turn retain, privately where needed:

- opening checkpoint/source identity, model and inference mode;
- player intent and actual player-facing GM output;
- relevant prior state and scoped retrieval request/result, including omissions;
- proposed state changes, native tool actions if any, accepted records and
  verified resulting state; distinguish narrative claims from actual commits;
- reset/recall result, contradiction or scope error, effect on subsequent play;
- actual inference calls, token usage when reported, retrieval/recap size,
  latency and manual intervention effort; label unavailable telemetry rather
  than estimate it as measured.

Evaluate on concrete examples: continuity, contradiction rate among tested
facts, successful persistence/recall of new facts, correct interpretation
after reset, lore relevance/fidelity, unauthorized disclosure, earned-outcome
preservation, material accounting and consent, expressive agency, human
stakes, dramatic quality, meaningful choices and pacing. Count denominators
for continuity probes; report qualitative judgments and counterexamples
separately from mechanical metrics. Where feasible, review matched excerpts
without arm labels; avoid treating polished narration as proof of accurate
state. Compare the actual cost of the whole loop, not just prompt tokens
saved by compaction. No numerical AAA maturity rating or arbitrary aggregate
acceptance score.

## Decision rule and stopping discipline

The primary result is whether B materially improves continuity over A and
whether C contributes distinctive, source-grounded interpretation. D must
justify its additional constraints and cost. Creativity and agency should not
degrade materially. Native legality, scope, replay and explicit consent
remain requirements for supported executable operations, not optional
trade-offs. A mechanically valid operation is not proof of a good experience.

After each trial identify the first material observed failure. Prefer prompt
or guidance refinement, existing memory retrieval, and the lowest sufficient
state granularity; use new implementation only when a demonstrated gap
cannot be resolved otherwise. Replay the failed case and an appropriate
negative control. Keep the baseline unchanged. Do not add new subsystems,
scenarios, generators or launchers merely to prepare for more trials.

Strategic Dramatic Direction Review, human continuity, diplomacy and
forewarning are GM practices first. Assess whether ordinary LLM reasoning
with retrieved state and lore suffices; selective tools may improve
material resolution without dictating every interaction. Existing Concern
and independent-faction mechanisms are optional incremental experiments
after the core comparison, not compulsory components of every turn.

Record adopt/refine/reject/investigate recommendations with evidence and
limitations. A small exploratory trial can reveal a specific deficiency;
it cannot establish general AAA quality. Independent model qualification,
author UAT, and historical source approval remain separate gates. The
runner is an experimental testbed, not the full AGE implementation.

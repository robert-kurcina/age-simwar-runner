# v46 — agree on the model, then optimize information retrieval

**Superseded sequencing (2026-12-07):** [v48 ChatGPT experience-first development](narrative-v48-chat-experience-first.md) controls current Narrative work. Preserve this document as historical evidence and deferred acceptance scope. Local model qualification and optimization are suspended, not prerequisites for gameplay development; no outstanding historical NEXT instruction authorizes execution without renewed direction.

**Status update:** v47 records selected model and operational resource envelope; see [native Qwen qualification](narrative-v47-native-qwen-qualification.md). Preserve this document as the selection rationale. O1 remains queued until the bounded native evidence is reviewed.

## Sequence and decision gate

1. Complete model qualification and agree with the author on the primary local LLM/LRM and operating envelope.
2. Audit existing cross-repository SQLite infrastructure.
3. Design and qualify the smallest reusable relationship-aware retrieval library.
4. Integrate into AGE only after evidence of useful token reductions without losses of required grounding.

This sequence supersedes earlier active NEXT instructions in the Narrative plan; historical experiments and open qualification gates remain intact. No model default, native state, Prime data, rules, or runtime code changes in this planning increment.

## M1 — primary model selection (active)

The preceding E2 reviews report six completed proposals each for GPT-OSS 20B MXFP4, Huihui Qwen3 30B-A3B Q4_K_M, and Qwen3.8-27B Q6_K. Exploratory Dramatic Prime incorporation was classified as 2/6, 4/6, and 6/6 respectively. These are prior unblinded assessments, not new measurements in this PR. All cases came from one Adventure; each model generated once per treatment/case. Qwen3.8 had a larger context and output allowance. Do not attribute differences to quantization, reasoning, architecture, or parameter count in isolation.

Preferred candidate: existing Qwen3.8-27B Q6_K, context 40,960, output allowance 12,288, temperature 0.7, reasoning enabled; preserve its successful configuration for initial live qualification. One heavyweight model loaded at a time. Parallelism 4 was recorded in the successful run; prefer 1 for a separately verified resource configuration rather than silently changing the baseline. Verify actual loaded settings and capture errors, token usage, elapsed time and peak memory pressure. Keep Q8 and further model downloads deferred; no automatic production selection.

- Finish the planned independent review of the frozen proposals.
- Run bounded native gameplay with the candidate: initially three consecutive Spotlights in Seal, then a comparably small Fear! Second Whistle trial. Use selected-only Primes, explicit player choices, actual native adjudication, replayable operations and separate proposal/final-prose capture. Full GM context remains the initial baseline.
- Evaluate consequences, dramatic diversity, Prime responsiveness, independent NPC activity, identity and epistemic fidelity, valid mechanical proposals, agency and material-first literary realization. Do not reward verbosity alone.
- If evidence identifies a specific limitation, selectively test reasoning/sampling or an alternative candidate (e.g. Gemma) rather than broadening the matrix automatically.
- Agree with the author on the primary model and its memory/resource envelope. This explicit agreement is the start gate for O1. Reserve headroom for the optimization library; determine the actual budget by measurement rather than treating prior theoretical estimates as guaranteed.

## O1 — existing infrastructure inventory (queued, gated on M1)

Audit the SQLite implementations already used across the author's repositories, including AGE, meta-researcher and applicable DXD/TQS/AIGen repositories. Inspect actual schemas, APIs, migrations, indexing, provenance, synchronization and relationship functionality. Identify reusable components, gaps, and compatibility constraints. Decide the library's owning repository, packaging and interface after the inventory; meta-researcher is a candidate, not a mandated destination. Share the library, not a mandatory common database.

## O2 — narrow library scope

- Decompose large JSON into addressable objects/fields and Markdown into structurally meaningful sections, definitions, rules and tables. Preserve original source, location, hierarchy, stable identities and revision/content hashes.
- Index units with SQLite and suitable existing full-text search facilities (e.g. FTS5 where available). Store explicit typed relationships in indexed tables. Distinguish source-authored/verified relationships from inferred candidates. Support bounded dependency traversal.
- Retrieve relevant units with required definitions, exceptions, applicable rules and dependencies; assemble compact evidence packets within a token budget. Preserve source/revision citations. Do not truncate required dependencies silently; report omissions, uncertainty and budget overflow.
- Incrementally synchronize changed/deleted sources; ensure revision-consistent retrieval and deterministic rebuilds. Maintain private/public and actor-specific access boundaries throughout indexing, traversal and assembly.
- Reuse project-specific databases and adapters where practical. Indexed units are rebuildable derivatives, not competing authoritative simulation state. No replacement of existing Prime SQLite stores, no universal schema migration, no mandatory embeddings or graph server. Higher-level recursive reasoning, orchestration, and adversarial agents are consumers, outside the core scope.

## O3 — evidence before adoption

Start with a representative bounded JSON/Markdown corpus and frozen queries with expected source-backed results. Compare monolithic baseline against selective relationship-aware retrieval using the agreed model configuration. Measure input and total token use (including retrieval-related calls), required evidence recall, exact extraction, dependency and exception coverage, revision/provenance fidelity, response correctness, latency and peak memory. Test negative cases: conflicting revisions, dangling references, cycles, missing mandatory context, inaccessible actor-private records and stale indexes. Require no silent loss of required evidence or unauthorized disclosure. Set quantitative thresholds from baseline evidence with the author rather than assume a universal percentage reduction.

Only then trial an opt-in AGE GM packet adapter against frozen and native replay cases. Retain full context fallback, existing session/deck integrity, and authoritative engine adjudication. Evaluate gameplay quality as well as savings. Do not make the adapter a default until qualified.

## Deferred

Q8_0, expanded context, new model downloads, separate Dramaturge/Director models, independent NPC agents, the 96-Spotlight matrix, and optimization library implementation before model agreement. Revisit when evidence justifies the cost. Logical separation of proposal, adjudication, and material-first narration remains useful even if one model performs all three.

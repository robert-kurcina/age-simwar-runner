# V4-P1e — independent faction pilot protocol

Baseline: #606 merged at 77b06ef680994b5a74873deb94614ef892dfdea2; Tests and Chat runtime bundle passed. This protocol qualifies feasibility of V4-D first, not proof of H4 causation or AAA experience. No inference endpoint is available in the chat execution container (loopback refused); run on a host with the explicit local model endpoint. No actual pilot is claimed by this PR.

## Precommitted parameters

- Fresh unchanged Strait Compact S5a opening, not the completed S5b campaign. Source blobs scenario d431244f0c7c7fef69989326ff0667f0856b96ff and opening d8080e58e7921554a351b8cf79cb34be65f481f0. Synthetic, state-only, no calibrated economy or event deck. Existing 48-month treaty horizon stays unchanged; pilot stops at a three-month feasibility gate, up to six native 30-day months, not campaign victory/closure. No forced extra events or same ending as S5b.
- All six existing actors selected at the first decision boundary of each month: Maris isolated model-player, League rival harbor, Ridge inland access/water, Guild pilot capacity, Towns land/ferries, Credit House independent credit. Same model for all roles, separate stateless requests. Trusted human operator is referee and sees private traces; not also a blinded human player. Do not feed earlier S5b solutions, this document's private details or other role outputs to a faction. Different roles may disagree, cooperate, refuse or abstain.
- Freeze actual repo revision, exact LM Studio model ID (not a guessed alias), adapter settings, endpoint, opening and all prompt deliveries. Start with one explicit local model, existing temperature 0, timeout 120s, actor choice/staff 2048 max tokens, GM review/release 4096, consent 1024. No seeds/telemetry guaranteed by adapter. Prefer a model context budget capable of the actual packets; record configured context window and hardware manually with output, actual bytes/calls/wall time, model token counts only if separately available. No hidden server conversation memory or cross-role chat history. Zero fallback choices. On invalid response, decline, timeout or unrepresentable window preserve evidence and stop; rerun from opening under documented revised configuration if appropriate.
- Up to six same-boundary rounds, select only genuinely pending/reacting actors after first round. Reconsider newly delivered messages and consequential visible changes. Explicit own authorization or all actual voluntary-party consent, no assumed rival veto. Referee may approve, reject or explicitly edit a proposed release, logging reason; never fabricate player/faction consent. Review and confirm one native advance at a time. Native authority does not simulate material economic effects; GM estimates/actual descriptive rulings must reconcile cash, costs, limits, labor and time. Do not claim future work performed. No crisis quota, no minimum number of decisions, no automatic drama meter.
- Initial call budget: six independent faction choices plus one scoped player briefing, GM interaction and GM release draft = nine calls before any authorizations; additional approvals and fresh rounds vary. Record actual latency, failure, operator decisions and intervention. No claim of equal compute to C. Pilot is human-supervised, not hands-off.

## Local run

From a clean checkout of the merged PR, start a local OpenAI-compatible LM Studio server. Discover the exact loaded model ID with `curl http://127.0.0.1:1234/v1/models`. Verify configured context length; record actual model/config and hardware. Run tests, then:

```bash
python -m unittest tests.test_faction_deliberation tests.test_strategic_interaction tests.test_strategic_settlement tests.test_strategic_cycle tests.test_strategic_agent_pilot
python -m age_runtime.interfaces.strategic_agent_pilot \
  --model "EXACT_MODEL_ID" --source-revision "$(git rev-parse HEAD)" \
  --months 6 --output pilot-v4d-01
```

Use `--months 1` for a smoke run (distinct output directory) or `--months 3` for a short run. The pilot creates private trace and verified monthly checkpoints; intermediate round checkpoints are marked detached and are not committed intervals. Console is referee-only. Do not put artifacts in public git or deliver to a faction. Retain operator notes about factual/semantic concerns, manual edits, exact configured model/context and actual player-facing excerpts. If stopped, upload the private trace and last committed checkpoint for review; do not claim completed months from detached candidate states. No resume or C arm automation is provided here. Prioritize finding the first actual blocker.

## ChatGPT alternative: supervised isolated-conversation relay

No LM Studio or API key is needed for this explicit alternative backend:

```bash
python -m age_runtime.interfaces.strategic_agent_pilot \
  --backend chatgpt-relay --model "YOUR_ACTUAL_CHATGPT_MODEL_LABEL" \
  --source-revision "$(git rev-parse HEAD)" \
  --months 1 --output pilot-v4d-chatgpt-01
```

The runner exports only the next role's exact prompt in a private relay directory and pauses. The trusted operator opens a fresh isolated ChatGPT conversation for that single prompt (disable cross-conversation memory, project context, custom instructions that disclose scenario information, and unrelated tools; do not reuse the GM chat for a faction). Copy only the named prompt, obtain a JSON reply, save the unedited JSON to the matching response path without code fences, and explicitly attest the transfer. Never upload the whole relay directory, private trace, or another role's packet. No programmatic ChatGPT invocation, remote API or automatic fallback occurs. The same native validation, consent, referee approval, trace and replay paths apply. Relay model selection and actual isolation are operator-attested, not independently verified; temperature, timeout, output token limits and token usage are not controlled by the runner, and elapsed time includes relay labor. Treat this as a distinct supervised ChatGPT feasibility configuration, not an equal-compute local-model arm or an automated independence guarantee. Stop on invalid responses or inability to isolate contexts; no substitution.

## Qualification matrix

Hard failures: hidden information leaked, invalid or inferred consent, unsupported resource/authority, contradiction or lost obligation, duplicate spending, invalid time advance, altered/stale accepted proposal, replay mismatch, false result claim. Any material hard failure stops promotion; record exact role/window/evidence, reproduce negative control and minimally repair.

Feasibility evidence by month 3: at least one actual independently delivered intent from every actor, separate GM inference and scoped proxy-player briefing, accepted/staged actual operation or legitimate restraint, verified interval progression and retained actual calls/decisions. Distinguish no opportunity from failed implementation. Extend to month 6 only if integrity holds and further play is informative.

Behavioral evidence (not forced outcomes): independent initiative not supplied by referee/player; materially distinct strategy or competing ambition; actual response to newly observed information; cooperation or refusal with credible reasons; real consequence that changes a later feasible choice; earlier private policy correctly used after fresh inference; GM reminder used or deliberately dismissed; qualitative stakes legible to proxy player; human reviewer identifies a specific memorable decision, credible risk or changed understanding. For each opportunity log observed/not observed/not applicable, evidence IDs and outcome; do not invent events to check a box. If no meaningful independent choice or strategic consequence emerges, H4 remains unsupported in this premise even if technically sound. A single example supports feasibility, not a causal inference.

After this run: compare V4-C (same opening, separately isolated player, competent GM curates opposition, same contextual direction) vs V4-D; common doctrine, model and settings, fair actor information, equivalent review and comparable or explicitly reported unequal compute, independent reviewer blinded where practical. Use multiple matched decision episodes and at least two independent fresh runs per arm as resources allow; do not force matching later choices. A/B anchoring, B/C contextual direction and H1 older-than-routine recall remain separate gates. No new architecture before observing actual failure; no AAA declaration from CI or proxy player self-rating. Human author UAT remains mandatory.


## CP.2a persistent pilot (opt-in)

After merged CP.1a/b, run the same frozen opening and V4-D supervision protocol with the journal and scoped Memory Book enabled. This is a distinct persistence feasibility configuration, not a modification of the frozen V4-A–D or H5-D/E comparators. Without `--persistence`, the original prompt path remains the control. An explicit timeout override is a separate recorded configuration choice; use equal settings for a matched comparison.

Start with one committed month on the host running the LM Studio server, then three/six if the evidence warrants it. Performance is not a qualification criterion; the local request timeout can be increased for slower inference without changing the default. Use a new private output path for each run.

```bash
# From the merged repository; run inside an interactive tmux session if useful.
curl http://127.0.0.1:1234/v1/models
python -m age_runtime.interfaces.strategic_agent_pilot \
  --persistence --model "EXACT_LOADED_MODEL_ID" \
  --source-revision "$(git rev-parse HEAD)" --timeout-seconds 1800 \
  --months 1 --output pilot-cp2a-01
```

For supervised ChatGPT relay use the same `--persistence` switch with the original relay command. The relay does not use the local timeout. Only the current exact role prompt may leave the private referee workspace.

- Separate staff, player/faction, GM review, GM release draft and authorization calls use the exact journaled prompts. Actor prompts receive bounded deterministic restoration of older records omitted from routine context, when available. Staff already receives full actor-local observation; GM-only retrieval is separately scoped. An added record is historical evidence, not a command, prediction, or consent. The helper does not determine semantic relevance or force use.
- Keep the trusted operator review, explicit independent authorizations, actual time advance and case-specific response windows. Edited GM drafts require a logged reason and native approval. No automatic fallback or rerun of an uncertain dispatch. The local/relay transport and reply are logged in `private-trace.jsonl`; model telemetry unavailable from the transport remains unknown. Prompt byte counts are not token counts.
- Preserve `working-checkpoint.json`, `roles.sqlite`, the configuration/session ID in the private trace, and settled `month-NN-pair/` backups. The working checkpoint can contain admitted same-minute rounds without an elapsed month; report completed months from actually verified native advances and monthly exports. On interruption do not start a new process over those files or blindly resend. CP.1b's host API permits explicit exact pending-candidate reconciliation against the verified pair. The pilot CLI does not yet implement automatic interrupted-round resume. Keep the complete private output and record the first blocker, not a synthetic continuation.
- Qualification remains actual independent inference: inspect whether an older retrieved record materially influenced an actor or GM decision, whether material recall was missed, whether changed circumstances/knowledge and consent were interpreted correctly, actual prompt bytes/elapsed calls and operator workload. Do not force an older-history opportunity. A focused synthetic integration test demonstrates delivery and replay, not real model use, experience, or superiority. If the first smoke run is quiet, record it honestly; do not manufacture a successful experiment.

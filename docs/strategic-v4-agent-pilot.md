# V4-P1e — independent faction pilot protocol

**Current runtime checkpoint (IC.1):** follow [RD.1 extreme doctrine](../strategic/PLAN.md#rd1--extreme-doctrine-delivery-v4-p1p2-implementation-checkpoint) and the [NR.1 refusal-capable derivative](../strategic/PLAN.md#nr1--nonterminal-refusal-and-counterproposal-v4-p1tp3-implementation-checkpoint). Explicitly opt in to `--nonterminal-refusal` for valid declined releases to resolve without ending play. Prior controls remain unchanged. Preserve independent authorization, actual response windows and invalid/uncertain fail-closed behavior; the [IC.1 derivative](../strategic/PLAN.md#ic1--independent-occurrences-and-material-consequences-v4-p2h5tp3-implementation-checkpoint) adds separately selected independent occurrences and native funded service. Live gameplay qualification remains pending.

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


## CP.2b compact referee context (opt-in)

Add `--compact-context` to an existing `--persistence` invocation (local or supervised relay). This selects `CP.2b-referee-refs-v1` in the journal identity, configuration and result; keep the same explicit mode on reopen/fork. The ordinary control is unchanged. Independent role calls, scoped staff, actual consent, native exchange/review IDs, authority and time advancement are unchanged.

GM review and draft delivery factor exact submitted choices, shared recorded speech and established detail projections into existing evidence-index references; actor-specific differing or older views remain inline. The complete native packet and exact compact delivered prompt remain journaled. The draft explicitly treats runtime-owned policy/refusal/occurrence IDs as read-only; native rejection remains authoritative. Local dispatch logs numeric provider usage only when actually reported (including available cache/reasoning token counts); relay counts remain unknown. Input bytes and parsed-response bytes are not provider token counts. This is lossless delivery factoring, not a semantic history cap or a guarantee of backend context fit. Check the selected backend budget, reserve actual output context and stop rather than truncate essential evidence.

Use a new labeled derivative, check private exact-packet/replay integrity and compare prompt bytes, intervention and call counts alongside consequential gameplay. Do not infer improved agency, better semantic accuracy or longer-horizon qualification from smaller packets alone. See the canonical [CP.2b checkpoint](../strategic/PLAN.md#cp2b--context-and-inference-efficiency-v4-p3p1p2).

## AFD.2 / TP.3a native undertakings (opt-in)

The [canonical plan](../strategic/PLAN.md#tp3-and-later-causal-progression) extends the IC.1 derivative, not the frozen H5-E or AFD.1 control. Select a new private output, the verified checked-out source, and the same independent inference protocol. Example for a local smoke (use the actual verified loaded model):

```bash
python -m age_runtime.interfaces.strategic_agent_pilot \
  --model "EXACT_LOADED_MODEL_ID" --source-revision "$(git rev-parse HEAD)" \
  --persistence --compact-context --ferry-arm H5-E --material-speech-review \
  --faction-dynamics --nonterminal-refusal --independent-occurrences \
  --consequential-undertakings --high-volatility --ruthless-npcs \
  --months 2 --timeout-seconds 1800 --output pilot-afd2-tp3a-private
```

For ChatGPT relay add `--backend chatgpt-relay` and use the actual independently relayed model label. Keep CP.2b and extreme doctrine consistent across compared treatments; neither is required for this contract capability. Charter purchases are still optional; actual paid invoices are shared only with the two parties under the exact purchase authorization. A separate five-credit partial reimbursement requires both parties' independent approval and a real eligible invoice; a three-credit one-time Guild inspection requires Guild and Towns approval, and its dated condition finding is scoped to them. A fresh or reviewed release without native undertaking terms remains descriptive only. Native stock accounting resolves at elapsed interval end; an approve/decline response or scheduled commitment is not completed work.

For the GM model only, a native contract uses the existing settlement draft with offer fields `id, initiator, parties, undertaking`. Choose an actual offered contract from the current private referee evidence; the runner constructs and displays exact terms for independent consent without rewriting the faction's submitted intentions. Never use a bare stock request for these actions. No script auto-accepts a payment or inspection. Neither an unused option nor a refused settlement creates a new obligation. The journal binds the derivative and retains every accepted/declined reply, native record and due-boundary result. Preserve the opening, archived IC.1 run and private evidence; compare with independent live choices rather than requiring either contract to occur. Do not repeat routine negotiations just to exercise the mechanism.

## H5.1 paired ferry pilot (opt-in)

The [H5 experiment](../strategic/docs/strait-compact-h5-experiment.md#h51-native-paired-integration--2026-12-27) now has native rule/role/journal integration. This is a distinct experimental configuration, not the frozen original V4-D, not a gameplay result. On the host with the real LM Studio endpoint and the merged source, use a fresh private directory for each arm. A single interactive tmux session per run is sufficient; continue to require a trusted referee, separate stateless model requests and real actor authorizations.

```bash
curl http://127.0.0.1:1234/v1/models
python -m age_runtime.interfaces.strategic_agent_pilot \
  --persistence --ferry-arm H5-E --model "EXACT_LOADED_MODEL_ID" \
  --source-revision "$(git rev-parse HEAD)" --timeout-seconds 1800 \
  --months 6 --output pilot-h5-e-01
```

Use `--ferry-arm H5-D --output pilot-h5-d-01` for the separately initialized manual control, with the same actual model, settings, timeout, horizon and supervision. `--months 1` is a smoke run, not the paired qualification. The relay alternative is still supported (record actual model/attest isolated role contexts). Do not send the raw private scenario, future weather tape, checkpoint or trace to a faction or routine GM call. The trusted operator's console contains private output; never use it directly as the player's interface.

- Both arms receive exact common opening and synthetic extension; GM calls receive currently due private actual process evidence, E also receives evidence-linked material attention candidates. Factions/Maris staff receive only scoped state. A genuine Towns maintenance intention must be independently authorized via the structured maintenance field in the release. No inferred consent, duplicate allocation, unearned discovery or fabricated fulfillment. Adjudicate other free-form intentions under current authority; if a material physical change is unsupported, report the gap and pause that affected adjudication. Do not force one of the mechanical test trajectories.
- D requires the competent GM/referee to supply actual `capacity`, `moved`, `queue_after` and `obstruction_after` from current evidence at the review boundary. Enter the exact independently obtained arithmetic and its actual source/basis at the private operator prompt; it is verified, not corrected. A wrong result stops, retaining actual evidence. The current D input is operator-entered rather than an automatically journaled LLM call; if the operator used an actual isolated GM inference for it, retain that exact prompt, response, model/settings and elapsed time privately. Otherwise label human/manual arithmetic; do not assert equal-compute independent inference. E computes the same transition automatically. Review actual substantive consequences, not raw calculations, in ordinary play.
- Preserve the private `scenario.json`, `opening-extension.json`, `private-trace.jsonl`, working checkpoint, `roles.sqlite` and paired month exports. Manual arithmetic and authorization receipts are linked to reviewed native progress. The original scenario/opening files are unchanged. CP.1b host reconciliation remains available for an explicitly pending exact candidate; unattended CLI resume is not implemented. At month 6 the weather input tape is exhausted; the 48-month fictional campaign is not thereby terminal. Do not proceed beyond six without separately approved input/extension authority.
- Actual H5.2 qualification remains open: six verified native months in each arm (or honestly reported earlier stop), actual independent inference/appropriate manual D source, scope and semantic mechanical-opacity review, decision-changing logistics and meaningful follow-through, intervention, surprise, workload and human evaluation. Keep the independent CP.2 fresh-context qualification separate. If the run fails, preserve the first blocker and committed month count; do not equate successful synthetic transport with captivating gameplay.


## H5.2 local paired qualification

At merged #961 (`6f863ba0ec6e8d0fd06f0af1feadc30edb1da48e`), the chat execution host could not connect to `127.0.0.1:1234`. No actual role/model inference or paired gameplay was initiated there. Run on the host that can reach LM Studio; the following is the preparation protocol, not evidence of gameplay.

### Precommit and start

Historical matched local qualification protocol; the [latest corrective sequence](#h52-chatgpt-smoke-and-next-corrective-sequence) now gates any new run. The commands below document the original interface, not a claim that planned TP controls are already implemented.

1. On the local model host, use a clean checkout of the merged H5.2 run-preparation revision. Record `git rev-parse HEAD`, exact loaded model ID from `curl --fail http://127.0.0.1:1234/v1/models`, LM Studio software version, configured context size, inference settings and hardware. Save these privately before starting either arm. If the endpoint or exact model cannot be verified, stop before creating a gameplay claim. Do not substitute another model/backend.
2. Use one private tmux session per arm, preferably sequentially on a single local GPU to avoid resource contention. Run from the same checkout; choose unique fresh output directories outside the repository. The operator (human or a Codex referee) must review the private console and approve only supported proposals, not type blanket affirmative responses. The program dispatches all faction, player, staff and GM requests separately to the configured model; a Codex operator must not supply their choices.
3. Run the same six-month horizon, same model and settings. Below, set `MODEL_ID` to the exact verified ID and `RUN_ROOT` to a new private common parent directory on the local host. Use separate tmux sessions or Codex threads with these same frozen configuration values (do not share the other arm's private evidence with role calls).

Inside the H5-D session (`tmux new-session -s age-h52-d`):

```bash
umask 077
python -m age_runtime.interfaces.strategic_agent_pilot \
  --persistence --ferry-arm H5-D --ferry-d-source model \
  --model "$MODEL_ID" --source-revision "$(git rev-parse HEAD)" \
  --timeout-seconds 1800 --months 6 --output "$RUN_ROOT/H5-D"
```

Inside the independent H5-E session (`tmux new-session -s age-h52-e`), with the same explicit model and source revision:

```bash
umask 077
python -m age_runtime.interfaces.strategic_agent_pilot \
  --persistence --ferry-arm H5-E \
  --model "$MODEL_ID" --source-revision "$(git rev-parse HEAD)" \
  --timeout-seconds 1800 --months 6 --output "$RUN_ROOT/H5-E"
```

Ensure the variables are actually set inside both tmux sessions. For the next qualification, the operator must run a separate one-month smoke first in each arm, with a different run root, after the latest corrective sequence qualifies mechanically. Do not combine smoke checkpoints with the independently initialized six-month comparison.

### Referee instructions

- `--ferry-d-source model` is optional and D-only. Instead of asking the operator to enter arithmetic, D makes a separate private calculation-only request to the same model via the selected transport. Its prompt contains the current due inputs, not the future tape or a previous arithmetic answer. Its private fsynced trace binds exact prompt, output, model configuration, call number, candidate revision and subsequent reviewed advance ID. This auxiliary request is not a fabricated faction decision round; normal decision exchanges still use Role History. The native verifier checks the unedited arithmetic, never substitutes it. A timeout, invalid output or wrong result stops the run with evidence. The original operator-input mode remains available as a separately declared control. E cannot use the flag.
- At each round, inspect the delivered player briefing for actor knowledge, material risks/opportunities, and payment/commitment direction. Inspect the proposed release for feasible intent, proper authority, exact terms, and disclosure. Reject or record any necessary referee intervention; never author another actor's consent. Preserve the actual first blocker on invalid responses, unsupported physical intervention, or unresolvable windows. Do not try alternate model responses until one passes.
- Advance whenever all real material response windows are settled and the native preview is valid. Do not make up deadlines, complications or vetoes to turn quiet periods into extra rounds, and do not omit genuine triggers merely to reach six months. On `Advance review`, choose advance/round/stop based on actual evidence; enter `[]` only when no relevant free-form response window exists. The native review and explicit confirmation remain necessary. Month 3 is the existing feasibility gate. If a model or authority failure stops play, retain evidence and run the other arm independently on the same merged revision if feasible.
- Do not direct actors toward any reference maintenance sequence. Do not reveal the latent condition, formula, private trace or another faction/arm's packets to the player. Let actors anticipate, decline, negotiate, mitigate or exploit based on their own information. The experiment is about strategic decision opportunities, not optimizing the native metric.

### Evidence and review

Preserve each complete private output directory and the host preflight record. For each arm report the result status, verified committed months (not detached rounds), first stop/blocker, actual model/backend/context/settings, call counts/elapsed time and operator intervention. Include `result.json`, `private-trace.jsonl`, `scenario.json`, `opening-extension.json`, the monthly native exports and private paired SQLite/checkpoint backups. Check each committed checkpoint's replay and native interval; do not report a same-minute working checkpoint as elapsed time. Use the private `ferry_calculation_dispatch`, `inference_input`, `inference_output`, `ferry_manual_input`, `ferry_calculation_reviewed` and `committed_interval` records to distinguish D calculation attempts, reviewed results and actual committed consequences. D's additional calculation inference is an intentional recorded workload difference, not an equal-compute experiment.

After six committed months in both arms (or an honest premature stop), a separate reviewer should compare specific decisions and their actual next-interval consequences, continuity, discovery/mitigation, information scoping and mechanical opacity, independent player/faction initiative, GM direction, inaction, surprise, and narrative/administrative burden. Identify each example by private month/round and evidence record; record absent opportunities rather than manufacture them. If no material decision or actual elapsed gameplay exists, report no qualified gameplay evidence. Do not treat a synthetic test, arithmetic agreement, or model-player self-assessment as human UAT. Keep full evidence private; only redact/derive safe findings for a public PR. Do not extend the frozen tape or promote H5 before reviewing the actual pair.


### H5.2 corrective rerun (after first live pair)

The first actual pair on merged #962 (`90f713d3b7d82678dda055fdc596c3ec5a4cd8f8`) exercised local GPT-OSS inference but both arms stopped at minute zero. Ridge supplied a coherent grouped private conditions paragraph that exceeded the old 240-character per-entry limit. See [the reviewed evidence and correction](../strategic/docs/strait-compact-h5-experiment.md#h52-first-live-pair-and-response-contract-repair--2026-12-27).

The common actor response contract now uses one shared 1,760-character private intent+limits budget with up to eight condition entries, rather than imposing short per-condition fields. Ordinary private paragraph whitespace is accepted. Retain the actual reply; do not split, summarize, re-infer or remove a constraint to pass validation. The native message count/length/recipient rules and exact authorization schema still apply. On invalid choice output, the private stop record now gives a field-specific safe diagnostic while preserving failure disposition; do not replace an invalid delivered response. This is the same prospective repair for both arms, not a retroactive change to their original private records.

On the local model host, repeat the two commands above from the corrected merged revision with new `RUN_ROOT` and the same `MODEL_ID=openai/gpt-oss-20b`, context/settings and six-month horizon. Continue independently beyond Ridge only if the new actual responses and subsequent stages qualify. The previous D/E inference prompts and responses were identical through Ridge; no effect from autonomous dynamics was yet observed. Do not treat the successful read-only revalidation of their archived responses as a new live run or resume those failed journals. Preserve the first local pair and fresh rerun separately. Where the result fails, distinguish private text envelope, actual actor authority/knowledge, native transaction, and operator intervention; report verified elapsed months and actual model calls, never hypothetical fulfilled actions.


### H5.2 second corrective rerun (GM provenance)

The actual second pair, merged #963 (`3ee0b568d06de47e9c2c52f899d9399a172f42f4`), accepted all six faction decisions in each arm. Both stopped during GM interaction review (0/6 elapsed months). The delivered prompt already required the proposed actor's intent key; the GMs cited background facts rather than the actual choice identities in all proposed rows and interactions. [Verified actual evidence and the correction](../strategic/docs/strait-compact-h5-experiment.md#h52-corrective-rerun-and-gm-provenance-correction--2026-12-27).

The normalized advisory review now separately records `host_choice_bindings` when a valid, nonempty model evidence list contains no intent IDs. The host only derives mechanically known current submission identities from the verified actor/selected parties; the model's original citations, terms and decision remain untouched. Do not interpret these bindings as evidence that the GM's proposed terms follow from the actual intent, that an actor agreed, or that a material change occurred. Unknown, duplicate, empty-required or explicitly wrong intent references still fail. Check the exact actual submissions, conditions and affected parties before approving any release; fiscal ceilings are not lending commitments, hypothetical expansion is not realized capacity, and current ferry authority does not support general expansion.

After merge, rerun both commands from the new common revision with new output directories and the same exact model and context. Preserve both historical paired failures, no replaying their decisions as live inference. If the next review/draft/authorization or temporal boundary fails, report actual phase, field-specific diagnostics, evidence and committed months rather than substituting model responses or manufacturing progress.


### H5.2 third corrective rerun (advisory output recovery)

The [third live pair](../strategic/docs/strait-compact-h5-experiment.md#h52-third-actual-pair-and-advisory-output-recovery--2026-12-27) reached actual same-minute speech in D but both arms committed zero months. For the next run, initialize separate one-month D/E smoke directories, adding `--advisory-recovery` to both commands above (and changing `--months 6` to `--months 1`); if both pass, start fresh six-month pair directories with the same model, settings, common recovery policy and D-only model calculation. Default existing policy remains fail-closed.

- Inspect each player briefing. If inaccurate, choose `omit` and state the factual reason. The original structurally accepted reply stays private in Role History; the independent player receives only its verified current actor-local observation plus normal scoped recall, never replacement advice or the referee's reason. Do not supply the player's choice.
- Confirmed malformed final GM draft content (not malformed API envelope or uncertain delivery) records safe hash, length, finish reason and parse position where available. If actual submitted speech exists, choose `speech` only when appropriate, state why, then explicitly approve the native empty unilateral release and confirm reviewed round. No invented speech, action, consent, commitment, maintenance, effect, settlement or elapsed interval; pending intentions and recipient responses remain. Do not retry or replace actor/authorization/arithmetical results. Continue to enforce the native boundary review. Stop on unsupported material proposal or uncertainty rather than manufacturing progress.
- Optional `--structured-draft` requests local JSON schema only for the release draft envelope. Preflight the exact format on the exact local model before electing this flag equally; if unsupported, stop and record a separately configured run, not silent fallback. No semantic guarantee. Report recoveries separately from model-produced output and actual committed months. If either smoke fails, preserve the blocker; consider separately initialized matched-model comparison, not mixing models across arms or switching midway.


### H5.2 ChatGPT smoke and next corrective sequence

The independent [ChatGPT smoke](../strategic/docs/strait-compact-h5-experiment.md#h52-chatgpt-smoke-and-temporal-progression-finding--2026-12-27) on #965 admitted one negotiation round in each arm (13 communications each), no committed months. D's stop was a workspace relay acknowledgment race; E's was a 427-character speech claim exceeding the 400-character native limit. Neither historical run resumes. The workspace harness was corrected prospectively; before any future relay run, test atomic publication of exact validated reply bytes and acknowledgments, fresh isolated agent delivery and uncertain receipt behavior. The local-only recovery gate was adjusted in the workspace copy for staff omission; no runtime-wide relay support or new CLI flag is implied.

Do not repeat the unchanged paired run as the next development action. Follow [TP.0–TP.2 in the canonical plan](../strategic/PLAN.md#temporal-progression-and-consequential-undertakings--v4-p1p2h5-author-approved) before fresh smokes: routine communication can remain pending for a later legitimate decision without globally blocking monthly progression, actual material response windows/authority still block unsafe advance, speech limits must align with native validation while preserving exact content, and the selected backend/relay must pass preflight. TP.0–TP.2 are implemented and mechanically tested; [both corrected ChatGPT one-month smokes completed at 52165e7](../strategic/docs/strait-compact-h5-experiment.md#h52-successful-chatgpt-paired-smokes--2026-12-27). Sustained gameplay and a fresh matched local run remain unqualified. Reuse existing authorized standing work; TP.3 is evidence-gated and does not hold the smoke if no material missing capability prevents play. Do not fabricate action, response, deadline, consent, funding, progress or process result. Preserve matched conditions, actual original month/accounting cadence, D model calculation vs E native calculation, scoped knowledge, explicit native confirmation and separate backend provenance. After implementation and mechanical qualification of TP.0–TP.2, preflight the chosen common backend/policy in both arms and run fresh one-month smokes; only if both complete a verified month and the evidence is reviewed start the fresh six-month pair. If one stops, preserve the actual failure and correct only the demonstrated blocker. Do not silently reissue a model call, infer consent, repair substantive intent or resume across mismatched checkpoint/policy. The operator must still distinguish actual calls, accepted replies, admitted communications, committed intervals and the actual stage of failures. Do not treat mere synthetic advancement as live play. See the [experience-first course correction](../strategic/PLAN.md#experience-first-course-correction--2026-12-27) for separate High Volatility and Northern Line probes; neither requires H5.2 to finish.

**TP.0–TP.2 repaired smoke protocol:** after merge, record the actual revision and preflight the chosen backend. Start both fresh one-month H5 runs with `--persistence --material-speech-review --advisory-recovery --months 1` and the existing arm/model/output/source arguments; for D use `--ferry-d-source model`. Optionally `--structured-draft` only on the local backend and identically in both arms. Relay staff withholding is now supported without a workspace-only source patch; malformed relay JSON/uncertain delivery still stops instead of using the local malformed-final-content recovery. Speech claims permit up to 800 characters each, four entries and 1,600 total; actual exact replies only. Archive both smoke outcomes independently.

At advance, the private console displays actual unconsidered speech and unresolved other actors. The trusted GM/referee reads the content, current situation and existing commitments, then supplies the JSON list of exact `{id, recipient, reason}` entries **only** for ordinary deliveries that may await the next native boundary; no guessed IDs, no blanket deferrals, no invented urgency, no hidden consent. A reason is at most 240 characters. Use `[]` if none. Omitting material/uncertain deliveries preserves their pending response; return to affected actor(s) when the actual response is needed. Still enter actual outstanding material response windows, basis and exact advance confirmation. The native receipt binds original delivery and scheduled consideration, not fulfillment. At the next month all six independent faction decisions remain mandatory. Do not require an extra actor call merely for exploratory correspondence. Actual private GM judgment, not an automatic classifier, drives the disposition. Never reuse archived replies or the read-only synthetic deferral counterfactual as real gameplay.

For external relay/control wrappers, publish reply bytes to a private same-directory temporary file; validate exact JSON and digest, flush and atomically replace the intended final response path; only then publish the acknowledgment using the same temporary-file/atomic-replace pattern (one trusted writer). Never acknowledge partial writes, overwrite a previously acknowledged answer, retry uncertain dispatch or infer consent. Preflight both paths and intentionally interrupted publication on the chosen host before dispatch; verify scoped prompt isolation and one journal receipt per accepted reply. The earlier 100 deterministic publication checks do not certify transport or OS isolation in a new run.


### AFD.1 autonomous faction direction (separate H5-E derivative)

Use the [canonical AFD plan](../strategic/PLAN.md#autonomous-faction-dynamics--h4h5-author-approved) and retain the original H5-D/E six-month protocol, without `--faction-dynamics`. AFD.1 is not a required repair for those controls. For a matched policy comparison, choose two privately separated output directories, same actual source revision, verified model and backend, identical operator/material-speech/advisory policies. Start each at the frozen opening. Use the existing local invocation with a two-month initial horizon, for example (replace the model and private paths with actual values):

```bash
python -m strategic.runtime.strategic_agent_pilot \
  --model "$MODEL" --backend local --source-revision "$(git rev-parse HEAD)" \
  --persistence --ferry-arm H5-E --material-speech-review --advisory-recovery \
  --months 2 --output "$PRIVATE_CONTROL"
python -m strategic.runtime.strategic_agent_pilot \
  --model "$MODEL" --backend local --source-revision "$(git rev-parse HEAD)" \
  --persistence --ferry-arm H5-E --material-speech-review --advisory-recovery \
  --faction-dynamics --months 2 --output "$PRIVATE_AFD"
```

For the supervised relay use `--backend chatgpt-relay` in both and preflight the same transport. AFD needs no additional model call. Only NPC choice prompts carry the private qualitative direction and the additional `policy_response` disposition/reason contract; agents must return actual independently produced JSON, not host-inserted fields. The role journal records each assessment and exact prompt in the existing private `advisory_events`/exchange tables (kind `afd:<actor>`); raw accepted output retains the disposition, while the native choice and GM review omit that metadata. Do not pass these records to the player, other factions, or printed ordinary gameplay. Compare actual priorities, concrete offers/decisions, adaptations/refusals, confirmed authorizations, and native outcomes at the second boundary. A directive is not an authorization; review feasibility, exact consent and material speech as before. Stop on invalid or uncertain results rather than substituting an NPC choice. A successful mock run does not establish the hypothesis. If both actual short arms reach meaningful decisions, review and extend using the same frozen policy in fresh six-month runs.


### RD.1 extreme doctrine (separately labeled derivatives)

On the persistent H5-E material-speech-review path, select `--high-volatility` for the GM treatment; select `--faction-dynamics --ruthless-npcs` for the AFD-R treatment. The combined exploratory arm selects all three flags. Keep all other policies, opening, model and backend fixed for isolated contrasts; keep original H5-D/E and AFD.1 flags unchanged for their controls. Example (the separately labeled refusal-capable combined exploratory derivative):

```bash
python -m strategic.runtime.strategic_agent_pilot \
  --model "$MODEL" --backend local --source-revision "$(git rev-parse HEAD)" \
  --persistence --ferry-arm H5-E --material-speech-review --advisory-recovery \
  --faction-dynamics --high-volatility --ruthless-npcs --nonterminal-refusal \
  --months 2 --output "$PRIVATE_EXTREME"
```

RD.1 changes actual GM review/draft/attention guidance and assertive staff delivery, plus NPC choice and exact-terms authorization direction; AFD.1 scores and native authority are unchanged. Journal and run records identify the opted-in doctrine; role scope is preserved across isolated calls and forks. Without NR.1, the historical negative-authorization stop policy remains. With NR.1, a legitimate decline resolves the attempted release, not permission to manufacture acceptance. RD.1 and NR.1 alone do not establish independent GM-only developments or new native effects; opt in to IC.1 below for that bounded bridge. Synthetic dispatch tests do not qualify gameplay.

### NR.1 refusal-capable progression

Select `--nonterminal-refusal` with `--persistence --ferry-arm H5-D|H5-E --material-speech-review`; use it identically in compared arms. It adds no model calls by itself. On a complete valid declined receipt, confirm *the declined outcome*, not the proposed release. Every original response remains in the private trace and journal, with the round disposition `declined`. No proposed action is executed and no settlement is admitted. Only factual scoped notices of the attempted decision, and the refusing actor's own attributed rationale, are recorded; do not propagate private reasons. Actual independently submitted speech is separate from attempted unilateral action consent.

- For a mixed unilateral batch, even approved actions remain withheld until a genuinely fresh decision and independently reviewed exact release/authorization; never carry over old assent. Fresh authorization prompts with visible refusal notices require material changes before reversing an earlier refusal. An inseparable declined settlement creates no agreement.
- Choose a fresh actor window for a material counteroffer/alternative, or explicitly review a safe next time interval. Independent factions issue actual communications and decisions; neither the GM nor the operator can invent a counteroffer for them. Normal pending, speech, deadline, replay and bounded-window rules remain; a refusal alone is not a transport failure, assent, or an obligatory further negotiation.
- The result reports `refusal_policy: NR.1` and `resolved_declined_rounds`. Invalid, incomplete or uncertain replies still fail closed. The existing native 256 establishment-record limit and material authority/semantic referee checks remain. These are synthetic correctness claims pending live gameplay.


### IC.1 independently generated occurrences and funded service

Use the same persistent H5-E + material-speech-review + NR.1 configuration and explicitly add `--independent-occurrences`. This is a separately labeled derivative; do not relabel it H5-E control. The combined qualitative/native experience to run next is:

```bash
python -m strategic.runtime.strategic_agent_pilot \
  --model "$MODEL" --backend local --source-revision "$(git rev-parse HEAD)" \
  --persistence --ferry-arm H5-E --material-speech-review --advisory-recovery \
  --faction-dynamics --high-volatility --ruthless-npcs --nonterminal-refusal \
  --independent-occurrences --months 2 --output "$PRIVATE_IC1"
```

The opening remains unchanged narratively. From month two onward, before any fresh actor choice, the private `gm_independent_occurrence` exchange supplies current facts/process and realized occurrence history, never the future tape or fresh faction choices. The referee reviews and explicitly confirms the exact receipt, including no-occurrence responses. Invalid or uncertain output stops before new choices; no hidden repair or fallback. The occurrence is native-journaled, independently established and scoped; the operation is not a player/NPC authorization and cannot bind a party or invent a payment. The result reports `occurrence_policy: IC.1`, `reviewed_occurrence_boundaries` and `admitted_occurrences`.

The bounded native effects are a one-interval change of -3 to +3 ordinary ferry slots and/or an opportunity for an independently authorized Towns charter (10 of its 30 opening credits for up to two additional service slots). The exact current offer, affordability and authorization matter. Only verified stock expenditure at the native advance permits additional charter capacity; refusal or nonpurchase incurs no cost. Ordinary weather, maintenance, queues and cargo continue to resolve natively. No repeated charge or carryover of the occurrence's modifier to a new interval. These quantities are synthetic experiment parameters, not economic estimates. Do not expose private truth, receipts, future conditions, hidden mechanics or another actor's treasury in role prompts or player prose.

Synthetic paired three-month runs established native consequence and persistence, not independent-model experience. Against the same berth closure, one Towns charter obtained four moved lots with 20 credits left; the declined charter moved two with all 30 credits left. Both paths continued to month three. Run the actual independent roles through two committed months; inspect their choices and consequences rather than count event prose, then continue to six if informative. If blocked, record the precise boundary and preserve evidence; the separate free-form probe need not wait. This experiment implements neither a general wildcard pool nor a full economy.


## Simulation-first Treatment C (SF-C.2)

See the [canonical plan](../strategic/PLAN.md#simulation-first-inference-on-demand--author-approved). The opt-in uses the **same** AFD.2/TP.3a + optional TP.1d headworks derivative and frozen opening as B. Keep the model, context, weather, occurrence policy, GM doctrine, player and time controls matched; add only the independent policy routing flag for C. Example using the existing supervised relay (or use the documented verified local model backend):

```bash
python -m strategic.runtime.strategic_agent_pilot \
  --backend chatgpt-relay --model YOUR_MODEL --months 2 \
  --source-revision "$(git rev-parse HEAD)" --output PRIVATE_NEW_PATH \
  --persistence --ferry-arm H5-E --material-speech-review \
  --faction-dynamics --nonterminal-refusal --independent-occurrences \
  --compact-context --consequential-undertakings --headworks-assessment \
  --autonomous-progression --simulation-first
```

Use a different new private directory and omit only `--simulation-first` for B. Keep optional high-volatility/ruthless-NPC flags consistent across arms if used. Extend to six on actual successful decision episodes; do not infer quality from fewer calls alone.

Treatment C evaluates known Towns/Guild decisions and exact authorizations from own scoped observations before dispatch. Bank/League/Ridge initial and noncovered ambitions, new scoped facts/speech, active open-ended intentions and periodic review remain independent model routes. All player decisions and independent occurrence proposals remain model/operator exchanges as in the comparator. Completely modeled, speech-free rounds can use deterministic review/draft; noncovered choices/speech require the independent GM. Release, authorization, operator review, refusal continuation, pending-party review, SQLite binding and native advance remain required. If a native settlement is unaffordable or unavailable, the routine referee blocks its release privately, not inventing debt or refusal. For distinct pending initiatives select the actual unresolved actor(s) for another substantive round; never pretend a proposal was fulfilled. No automatic retry/substitution after attempted inference.

**TP.1c/TP.1d temporal intent (journaled B and C).** A faction submits `intent` only for an initiative requiring execution review or exact authorization now. Actual exploratory messages may accompany null immediate intent. Optional `deferred_intent` records its own future objective or reconsideration condition, not approval, execution, a due external promise or a new fact. Omission retains the latest settled actor-owned objective in the journal; explicit null clears it. The same prose ceiling applies across immediate intent, limits and deferred objective. The GM classifies an explicitly deferred null-intent choice as `deferred`; a real submitted immediate initiative cannot be classified as deferred. Existing ordinary-speech deferral, pending material-review, authorization and native advance requirements are unchanged. C routes due deferred objectives to independent reconsideration at a native boundary or earlier on changed scoped evidence. No owner-private objective belongs in another role's briefing. The private journal binds the current TP.1d policy; old sessions cannot be resumed under this changed contract. Use fresh paired pilots and preserve prior evidence.

**TP.1d mixed releases and headworks.** Speech can accompany an exact settlement from the original review. Consent packets include the scoped newly delivered speech; the journal atomically admits it once with the approved agreement or the valid declined outcome. Do not treat consent as blanket consideration of unrelated messages or initiatives. On advance, a trusted referee may explicitly identify a delivery as exactly considered by same-round party consent/refusal via `settled_by` with the displayed confirmation ID. Both sender and recipient must be parties to that exact receipt; other material speech remains pending. Add `--headworks-assessment` to both arms for the separately labeled bounded Ridge fact-book probe. Ridge may independently authorize the 2-credit assessment, receive its actual dated private finding after the month, and choose the exact 12-credit maintenance package at a later boundary. The initial two-of-three service condition and costs are synthetic assumptions. Neither the assessment nor eligibility implies repair, consent or general water allocation.

**SF-C.2 exception routing.** When reviewing an ordinary unconsidered delivery at advancement, the trusted referee may supply the optional boolean `script_safe:true` only for an exact recipient delivery with no new decision-relevant evidence, terms, risk or obligation. Otherwise leave it absent. This is not assent, and material or unknown deliveries stay pending. C uses committed recipient-specific receipts to avoid automatic redispatch, then independently reconsiders queued routine speech within two more intervals or earlier with new material evidence. Exact consent recipients with new same-round speech require independent interpretation. Resolved native initiatives no longer automatically reopen as unmodeled ongoing decisions; unresolved and due objectives still do. Previous runs cannot be resumed under the changed policy.

**TP.1e targeted boundary progression (shared B/C opt-in).** Add `--autonomous-progression` to both fresh H5-E persistent runs with material speech review. Native pinned proposals omit administrative `id`, `label` and `terms`; the engine supplies exact identity and terms before release. The combined draft/release review displays the native preflight and requires explicit approval; if an explicit bad identifier or other preparation error is present, choose edit with a recorded reason and separately approve the resulting exact release, or stop. Never silently repair substantive terms, change an accepted actor response or infer consent. The program tries the next native boundary after each confirmed round; ordinary speech deferral and actual material response windows still require trusted review. If native replay reports pending actors, the program selects just those exact actors from the revision-bound result and rechecks after their new round. No blanket all-actor reissue, mandatory new round after a successful boundary, or automated date change. A genuine deadline without an attributable pending decision, unrepresentable delivery/time, uncertain response, invalid review, or exhausted round bound still stops for explicit resolution; preserve the last verified pair. All exact authorization and native advance confirmations remain. A separate recovery flow for arbitrary interrupted sessions and eliminating duplicated model exchanges are not provided by this option. Trace fields: `release_preflight`, `exact_release_approved`, `targeted_decision_route`; result includes `progression_policy` and `targeted_decision_rounds`. The legacy manual pacing mode remains default; the fresh matched experiment is prospective, not a continuation of an old run.

**TP.1e.2 exact transactions (shared B/C opt-in).** Add `--exact-transactions` to both prospective runs with `--autonomous-progression` and `--consequential-undertakings` (and their required persistence, H5-E, AFD.1, NR.1, IC.1 and material-speech controls). Only available pinned undertaking options are offered privately to the relevant party as actor-local `exact_orders` with terms, due boundary and opaque order ID. An actor may independently return one `exact_order_id`, the exact terms as its sole immediate intent and no additional limits; ordinary prose, proposals, counters and conditional intentions use the normal path. This is own authorization only, conditional on every other actual party authorizing; never a payment, finding, another party's consent or a guarantee of success. Treatment C's known Towns/Guild policy issues an explicit exact order only for its independently selected eligible own contract; changed/new speech and unmodeled decisions retain their existing inference route.

The GM review remains required. If every party independently selected identical terms, the reviewed terms are exact, and no same-window speech involves those parties, the journal prepares the native batch without a separate GM draft or repeated authorization. The referee must approve the exact candidate. Compatible disjoint-party contracts are admitted together on the same verified opening, with cumulative native reservation checks and only one speech staging; fulfillment remains due-boundary accounting. Other proposals remain pending; speech is still explicitly reviewed. For a normal single native settlement, an actual matching order can supply that party's consent without another call if no new same-window speech involving the actor or changed terms require renewed consent. Missing, different or prose-only choices require actual separate consent; an exact authorization never settles unrelated free-form intent. If all-party exact batching is unavailable, retain the ordinary GM release path. Valid refusals and uncertain deliveries are unchanged. This deliberately does not batch mixed free-form/unilateral/native transactions or multiple orders from one party; it is not a generalized transaction scheduler. Configuration and journal bind `TP.1e.2-exact-transactions-v1`; private trace `exact_batch_confirmed` records per-contract choice authorization evidence and native receipt. No new inference output is synthesized for a bypassed phase. Original flags and stored historical exchanges remain unchanged.

The private trace records `simulation_route` for each exchange, with policy identity, mode (script/model), exact script response and scope/reason; only actual requests emit `inference_input/output`. Result includes `scripted_exchanges`, `model_routes`, and actual `requested_calls`. Journal history/receipts label decision source. Do not forward the private route records, policy thresholds, rival state or mechanical prompts to the player. The synthetic six-month fixtures (27 model requests + 38 script exchanges each) verify material effects and deliberate refusal, not live inference savings or gameplay.

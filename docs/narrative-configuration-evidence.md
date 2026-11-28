# Narrative configuration evidence review (N98/N100)

This is a private pre-admission review for newly generated narrative candidates.
It reuses the pinned source compiler's exact Markdown section evidence contract.
It does not compile native narrative rules, register a scenario, or change
game state. Existing authored trials do not require a new review packet.

## Procedure

1. Obtain the candidate configuration JSON and authorized pinned source owners
   mapping. Search and inspect primary sections using the setting intelligence
   procedure. Keep source bytes private.
2. The trusted referee, independently of the model's proposed evidence claims,
   identifies consequential configuration targets and their required source
   domains/classifications. Include historical, geographical, cultural,
   technical, institutional, character, mechanical and referee-guidance
   concerns as applicable. Do not let the generator reduce the review scope.
3. Bind the requirements to the exact candidate and scenario date. The model
   supplies separate claims and evidence for those targets.
4. Execute the review. Resolve missing or unresolved targets and rerun against
   unchanged configuration, or establish fresh requirements if it changes.
   Inspect the actual cited sections and evaluate entailment, applicability,
   competing evidence, native legality and author approval independently.

```sh
python -m age_runtime.core.configuration_evidence CONFIG.json REQUIREMENTS.json CLAIMS.json OWNERS.json
```

The trusted referee can calculate a candidate or requirements digest using
the existing `age_runtime.core.runner.digest` function over parsed JSON.

Requirements format (replace the placeholders with actual calculated values):

```json
{
  "version": 1,
  "configuration_digest": "CONFIG_DIGEST",
  "effective_date": "2044-11-01",
  "targets": [
    {"path": "/location", "domain": "history", "classification": "canonical"},
    {"path": "/characters/0/name", "domain": "character", "classification": "authored"}
  ]
}
```

Targets are exact JSON pointers to existing values, not free-form descriptions.
Arrays use zero-based indices; escape a literal slash as ~1 and tilde as ~0.
A field can have different domain-specific review targets. Allowed domains:
history, geography, culture, technology, institution, character, mechanics,
referee-guidance. Classifications: canonical, historical, inference, authored,
unresolved. The trusted referee chooses which classification is appropriate.
An authored detail can still require native legality or separate source-backed
character/culture review; do not use "authored" to exempt consequential
native constraints from review.

Claims format:

```json
{
  "version": 1,
  "requirements_digest": "REQUIREMENTS_DIGEST",
  "claims": [
    {
      "path": "/location",
      "domain": "history",
      "classification": "canonical",
      "rationale": "Why the selected section applies to this date and field.",
      "evidence": [
        {
          "owner": "vault",
          "revision": "FULL_COMMIT_SHA",
          "path": "History.md",
          "heading": "Reception",
          "reviewed_for": "2044-11-01",
          "classification": "canonical"
        }
      ]
    },
    {
      "path": "/characters/0/name",
      "domain": "character",
      "classification": "authored",
      "rationale": "New scenario character; native naming remains subject to review.",
      "evidence": []
    }
  ]
}
```

Canonical, historical and inferred claims require evidence; inferred claims may
use canonical or historical evidence. Canonical/historical claims must match
the reference classification. Authored claims may cite contextual evidence.
Unresolved claims may replace the expected classification but block review;
they require a rationale and an empty evidence list.

The report records the candidate, requirements and claims digests, exact
configuration value digests and existing content/section digests. Missing
targets or unresolved claims return "blocked" and exit 1; malformed input,
stale bindings, unavailable/invalid sources and classification mismatches fail
closed with a CLI error. A complete report is "evidence-bound-unreviewed" and
still explicitly has semantic review pending, native validation not performed
and registered false. The trusted referee must compare the report to the exact
candidate; do not treat an edited report or a digest as an approval signature.

## Boundaries

This verifies evidence existence and structural coverage of declared targets,
not that the LLM read, understood or correctly applied the source. It cannot
discover omitted material targets or decide historical applicability merely
from a review date. The independent trusted requirements step is essential.
It does not establish an automatic runtime admission gate; no generated
narrative scenario registration facility is currently available. The active
scenario-generation protocol requires the review as an operational step.
Keep reports, source exports and private configuration outside public bundles.
No new source database or mechanical rules are introduced.

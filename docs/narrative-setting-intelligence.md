# N98 pinned setting discovery and content retrieval

The narrative GM must discover what exists in the authorized setting before
choosing specific source material for an Event. This capability is **not**
the strategic scenario compiler, a new database, a canon approval process,
or authority to adjudicate narrative mechanics.

`age_runtime.core.setting_intelligence` provides three read-only functions:

- `discover(owners, revisions)`: deterministic Markdown-path inventory for
  explicitly authorized local Git vault checkouts or trusted connector exports, each pinned to a full
  commit SHA. Excludes symlinks and submodules. Descriptive names are
  `title_hint` values, not established lore.
- `find(catalog, query, limit=30)`: bounded keyword matching against paths
  and title hints. It does **not** search body text or imply semantic coverage.
  A missing match is not evidence that the concept is absent from the vault.
- `inspect(owners, document, heading=None, max_chars=12000)`: fetches source
  bytes using the existing pinned reader, returns the Markdown text, headings,
  content hash and explicit truncation status. Duplicate selected headings
  are rejected. Source inspection remains **unreviewed**.

Operator example (in a trusted local environment with both vaults checked out):

```python
from pathlib import Path
import subprocess
from age_runtime.core.setting_intelligence import discover, find, inspect

vaults = {
    "sh44ser": Path("/authorized/vault-sh44ser"),
    "sarnalen": Path("/authorized/vault-sarnalen"),
}
revisions = {
    owner: subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "HEAD"], text=True
    ).strip()
    for owner, root in vaults.items()
}
catalog = discover(vaults, revisions)
matches = find(catalog, "Formian Social Laws")
for doc in matches["documents"]:
    print(doc["owner"], doc["path"])
    # Inspect only the pertinent document, never blindly dump the whole vault.
    # print(inspect(vaults, doc, max_chars=4000))
```

## Authority and scope

1. Neither filenames nor inspected prose automatically establish factual
   authority, period eligibility, mechanical effects, species or culture rules,
   NPC naming, or the validity of an Event.
2. Before adoption into a scenario, verify exact canonical source definitions,
   chronology, intended genre, cross-references, and applicable native
   generators and mechanics. Existing reviewed source-compiler and approval
   gates remain authoritative where applicable.
3. Keep hidden GM-only and player-visible information separate. Preserve the
   independent causes and plans of the world; do not force the Pivoton into
   an encounter or alter committed events to salvage a plot.
4. Apply the setting-indispensability test: if replacing proper nouns would
   produce the same adventure, revisit source composition rather than
   dressing generic fiction in setting terminology.
5. Never infer mechanical permission or publish private vault text solely
   from discovery results. Connector discovery is limited to explicitly exported
   files and verifies transferred bytes upon inspection; it does not query the remote vault.

## Content and cross-reference research (second slice)

Use the private CLI from the engine root, with the same authorized owners JSON
as the source compiler and a revisions JSON mapping owner IDs to exact commit SHAs.

```sh
python -m age_runtime.core.setting_intelligence OWNERS.json REVISIONS.json discover
python -m age_runtime.core.setting_intelligence OWNERS.json REVISIONS.json search "Social Obligation" --limit 20
python -m age_runtime.core.setting_intelligence OWNERS.json REVISIONS.json inspect sh44ser PATH --heading "Competence, Autonomy, and Conflicting Duties"
python -m age_runtime.core.setting_intelligence OWNERS.json REVISIONS.json references sh44ser PATH --max-depth 2 --max-documents 20
```

Replace PATH with an actual catalog entry. Use repeatable `--prefix DIRECTORY`
before the subcommand to narrow expensive searches to pertinent directories;
search without a prefix when broader coverage is necessary. A prefix also limits
cross-reference resolution. Preserve the same pinned revisions between calls.

- `search_content` matches case-folded Unicode word tokens in Markdown body
  text outside fenced code, ranks by distinct query-term coverage then best
  matching line, and reports one exact line excerpt per matching document.
  Terms are OR-matched and may occur on different lines. Heading hints can be
  ambiguous; inspect the exact section or full document before adoption.
- `cross_references` follows explicit Markdown links, wiki links and backticked
  Markdown paths within the same owner and revision. It reports unresolved,
  ambiguous, depth-limited and document-limited references; never fetches remote
  material automatically. It traverses whole source documents even when returned
  text is truncated. Anchor selection and non-Markdown links are not supported.
- Coverage distinguishes a pinned local Markdown tree from an exported subset.
  Document/result limits and truncated excerpts are explicit. A missing match
  is not proof of absent lore. Connector exports do not establish repository
  authenticity; the existing pinned reader checks Git blob hashes upon reading.
- Search is lexical, not semantic, and does not determine historical applicability,
  authoritative precedence or whether the LLM understood the sources. Search
  scans selected documents directly; broad local scans incur per-file Git reads
  and connector scans reuse the existing manifest reader. No benchmark or
  large-vault performance claim is made. Narrow by domain, reuse verified results,
  and optimize measured bottlenecks before adding a database.

## Remaining N98–N104 work

Content retrieval is available to the trusted referee; it does not automatically
run during gameplay or enforce the five-fidelity review. Next: bind material
configuration claims to reviewed pinned evidence and dated applicability,
validate native character definitions, and reuse institutional participant
profiles. Native name generators and actual generated gameplay qualification
remain pending. No source files are copied into public bundles.

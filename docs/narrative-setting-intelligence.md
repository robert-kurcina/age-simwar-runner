# N98 pinned setting discovery — first bounded slice

The narrative GM must discover what exists in the authorized setting before
choosing specific source material for an Event. This capability is **not**
the strategic scenario compiler, a new database, a canon approval process,
or authority to adjudicate narrative mechanics.

`age_runtime.core.setting_intelligence` provides three read-only functions:

- `discover(owners, revisions)`: deterministic Markdown-path inventory for
  explicitly authorized **local Git** vault checkouts, each pinned to a full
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
   from discovery results. Connector-export discovery is deliberately not
   supported in this slice; only explicit pinned files may be fetched through
   the existing connector flow.

## Remaining N98–N104 work

The current slice establishes **path discovery and on-demand inspection only**.
It does not yet provide content-wide concept coverage, canon relationship
extraction, period-aware indexing, Formian/Gana-Peetu naming integration,
Ar-Karu source verification, Sarna Len cultural composition, Event selection,
N97 psychological modeling or N104 dramatic quality assessment.

Next: derive a compact **reviewed** setting overview from inspected sections
and link it to source identities and dated eligibility, followed by selective
retrieval for N98–N100. Use sampled comparisons across both vaults to measure
whether path-only discovery misses significant cross-references before
considering a more elaborate index. Do not add vector infrastructure
without evidence of inadequate simpler retrieval.

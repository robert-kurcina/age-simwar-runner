"""Private Prime source inventory, not a DXD rules or ownership authority.

Catalog records retain separate provenance. Matching labels are candidates for
review, not permission to merge cross-setting mechanics. Actual character
instances and reviewed aliases are a later composition boundary.
"""
import json
from pathlib import Path

DEFAULT = Path(__file__).resolve().with_name("prime_source_inventory.json")


def load(path=DEFAULT):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("schema_version") != 1:
        raise ValueError("unsupported Prime source inventory")
    sources = {s["id"]: s for s in data["sources"]}
    entries = {e["id"]: e for e in data["entries"]}
    if len(sources) != len(data["sources"]) or len(entries) != len(data["entries"]):
        raise ValueError("duplicate Prime inventory identity")
    for source in sources.values():
        for field in ("commit", "blob"):
            value = source[field]
            if len(value) != 40 or any(c not in "0123456789abcdef" for c in value):
                raise ValueError("invalid source pin")
    for entry in entries.values():
        if (entry["source"] not in sources or not entry["label"].strip()
                or not entry["locator"].strip()
                or entry["id"] != ":".join((entry["source"], entry["family"], entry["label"]))):
            raise ValueError("invalid source entry")
    return data


def label_candidates(data, family, label):
    """Exact case-folded label candidates; never automatic cross-setting alias."""
    return tuple(e["id"] for e in data["entries"]
                 if e["family"] == family and e["label"].casefold() == label.casefold())

"""Shared read-only discovery of the existing bundled campaign manifests."""
from pathlib import Path


def bundled_manifest_paths(root):
    """Discover bundled manifests in historical campaign-directory order.

    Narrative's two relocated catalogs have one physical authority. Do not
    silently pick a stale legacy copy or admit new implicit Narrative roots.
    The remaining root campaign discovery contract is unchanged.
    """
    root = Path(root)
    names = ("mythos", "sarna-len")
    paths = list((root / "campaigns").glob("*/campaign.json"))
    if any(path.parent.name in names for path in paths):
        raise ValueError("legacy Narrative campaign manifest present; use narrative/campaigns")
    paths.extend(path for name in names
                 if (path := root / "narrative" / "campaigns" / name / "campaign.json").is_file())
    return sorted(paths, key=lambda path: path.parent.name)

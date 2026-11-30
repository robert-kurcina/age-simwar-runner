"""Reviewed Fear! metaphysical vocabulary; pure, stateless admission and GM projection.

Names without mechanism semantics are never permission to create effects.
"""
import copy

_ALLOWED = {"documented-premise", "name-only"}

def _validate_source(source):
    if not isinstance(source, dict) or set(source) != {"repository", "path", "blob_sha"} or not all(isinstance(v, str) and v.strip() for v in source.values()):
        raise ValueError("metaphysical library requires pinned source provenance")
    if len(source["blob_sha"]) != 40 or any(c not in "0123456789abcdef" for c in source["blob_sha"]):
        raise ValueError("invalid source blob SHA")


def validate_library(library):
    if not isinstance(library, dict) or library.get("version") != 1 or library.get("setting") != "Fear!":
        raise ValueError("invalid metaphysical library")
    source = library.get("source")
    _validate_source(source)
    mechanisms = library.get("mechanisms")
    if not isinstance(mechanisms, dict) or not mechanisms:
        raise ValueError("missing metaphysical mechanisms")
    for ident, entry in mechanisms.items():
        if not isinstance(ident, str) or not ident or not isinstance(entry, dict):
            raise ValueError("invalid metaphysical entry")
        if entry.get("authority") not in _ALLOWED or not all(isinstance(entry.get(k), str) and entry[k] for k in ("label", "section")):
            raise ValueError("invalid metaphysical authority")
        if entry["authority"] == "name-only":
            if set(entry) != {"label", "authority", "section"}:
                raise ValueError("name-only mechanism must not assert effects")
        else:
            required = {"label", "authority", "section", "established", "limits", "use"}
            if set(entry) not in (required, required | {"source"}):
                raise ValueError("incomplete documented mechanism")
            if "source" in entry:
                _validate_source(entry["source"])
            for field in ("established", "limits"):
                if not isinstance(entry[field], list) or not entry[field] or any(not isinstance(s, str) or not s.strip() for s in entry[field]):
                    raise ValueError("missing mechanism constraints")
            if not isinstance(entry["use"], str) or not entry["use"].strip():
                raise ValueError("missing mechanism use constraint")

def validate_selection(selection, library):
    """Validate scenario's explicitly reviewed source references, no implied effects."""
    validate_library(library)
    if not isinstance(selection, dict) or set(selection) != {"version", "mechanisms"} or selection["version"] != 1:
        raise ValueError("invalid metaphysical selection")
    ids = selection["mechanisms"]
    if not isinstance(ids, list) or not ids or any(not isinstance(x, str) or x not in library["mechanisms"] for x in ids) or len(set(ids)) != len(ids):
        raise ValueError("invalid metaphysical references")
    if any(library["mechanisms"][x]["authority"] != "documented-premise" for x in ids):
        raise ValueError("name-only Shift cannot be selected as an executable mechanism")

def projection(selection, library):
    """Private GM background only; caller must never include in player packet."""
    validate_selection(selection, library)
    return {"source": copy.deepcopy(library["source"]),
            "mechanisms": {ident: copy.deepcopy({**library["mechanisms"][ident], "source": library["mechanisms"][ident].get("source", library["source"])})
                           for ident in selection["mechanisms"]},
            "authority": "GM-only canonical premises, not player knowledge, proof of an observed cause, new DXD effects or permission for cross-Frame travel. Select manifestations separately and reconcile them against documented limits."}

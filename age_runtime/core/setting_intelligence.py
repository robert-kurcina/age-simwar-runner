"""Read-only discovery of Markdown material in explicitly pinned local vaults.

This is a discovery index, not a canon interpretation or scenario compiler.
Only authorized local Git checkouts and full commit IDs are accepted. Inspection
reuses the existing pinned-source reader; neither stage changes game state.
"""
import hashlib
from pathlib import PurePosixPath
import re

from age_runtime.core.source_compiler import git, read_pinned_source

_COMMIT = re.compile(r"[0-9a-f]{40}\Z")
_TOKEN = re.compile(r"[^\W_]+", re.UNICODE)


def _identity(owner, revision, owners):
    if not isinstance(owner, str) or owner not in owners:
        raise ValueError("unapproved source owner")
    if not isinstance(revision, str) or not _COMMIT.fullmatch(revision):
        raise ValueError("source revision must be a full commit SHA")
    if isinstance(owners[owner], dict):
        raise ValueError("vault discovery requires an authorized local Git checkout")
    root = owners[owner]
    if git(root, "cat-file", "-t", revision).strip() != b"commit":
        raise ValueError("source revision is not a commit")
    return root


def discover(owners, revisions):
    """List eligible Markdown paths, without claiming to have read their content.

    Output ordering is stable; the pinned revision is recorded on every item.
    A catalog is intentionally descriptive, not a set of reviewed canon facts.
    """
    if not isinstance(revisions, dict) or not revisions:
        raise ValueError("missing pinned vault revisions")
    items = []
    for owner, revision in sorted(revisions.items()):
        root = _identity(owner, revision, owners)
        records = git(root, "ls-tree", "-r", "-z", revision).split(b"\0")
        for record in records:
            if not record:
                continue
            metadata, encoded = record.split(b"\t", 1)
            mode, kind, _blob = metadata.decode("ascii").split()
            if kind != "blob" or mode not in {"100644", "100755"}:
                continue  # Never follow a symlink or submodule.
            path = encoded.decode("utf-8")
            relative = PurePosixPath(path)
            if relative.suffix.lower() != ".md" or relative.is_absolute() or ".." in relative.parts:
                continue
            items.append({"owner": owner, "revision": revision, "path": path,
                          "title_hint": relative.stem.replace("_", " ").replace("-", " ")})
    return {"version": 1, "status": "unreviewed-discovery",
            "documents": items}


def find(catalog, query, limit=30):
    """Rank discoverable file names/paths only; absence is not proof of absent lore."""
    if type(limit) is not int or not 1 <= limit <= 200:
        raise ValueError("invalid result limit")
    if not isinstance(catalog, dict) or catalog.get("version") != 1:
        raise ValueError("invalid catalog")
    if not isinstance(query, str) or not query.strip():
        raise ValueError("empty discovery query")
    terms = set(t.casefold() for t in _TOKEN.findall(query))
    ranked = []
    for doc in catalog["documents"]:
        path = doc["path"].casefold()
        tokens = set(t.casefold() for t in _TOKEN.findall(
            doc["title_hint"] + " " + path.replace("/", " ")))
        overlap = len(terms & tokens)
        if overlap:
            ranked.append((-overlap, path, doc["owner"], doc))
    ranked.sort(key=lambda item: item[:3])
    return {"query": query, "matching_paths": len(ranked),
            "documents": [item[3] for item in ranked[:limit]],
            "search_scope": "paths-and-title-hints-only"}


def inspect(owners, document, heading=None, max_chars=12000):
    """Inspect exact pinned bytes; expose source text, never assertions of approval.

    A heading selects exactly one Markdown section; duplicate headings are
    ambiguous and rejected. Truncation is explicit. Output is not an authority
    to grant NPC abilities, canonical dates or mechanical consequences.
    """
    if type(max_chars) is not int or not 1 <= max_chars <= 100000:
        raise ValueError("invalid text limit")
    if not isinstance(document, dict) or set(document) != {
            "owner", "revision", "path", "title_hint"}:
        raise ValueError("invalid discovery document")
    owner, revision, path = (document[k] for k in ("owner", "revision", "path"))
    _identity(owner, revision, owners)
    relative = PurePosixPath(path)
    if relative.is_absolute() or ".." in relative.parts or relative.suffix.lower() != ".md":
        raise ValueError("invalid Markdown path")
    raw = read_pinned_source(owners, owner, revision, path)
    text = raw.decode("utf-8")
    headings = []
    fence = None
    lines = text.splitlines(keepends=True)
    for i, line in enumerate(lines):
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if marker:
            token = marker.group(1)
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
            continue
        if fence is not None:
            continue
        match = re.match(r"^ {0,3}(#{1,6})\s+(.+?)\s*$", line)
        if match:
            headings.append((i, len(match.group(1)), match.group(2)))
    if heading is not None:
        if not isinstance(heading, str) or not heading:
            raise ValueError("invalid section heading")
        selected = [(i, depth) for i, depth, name in headings if name == heading]
        if len(selected) != 1:
            raise ValueError("missing or ambiguous source heading")
        start, depth = selected[0]
        end = next((i for i, level, _ in headings
                    if i > start and level <= depth), len(lines))
        text = "".join(lines[start:end])
    return {**document, "content_sha256": hashlib.sha256(raw).hexdigest(),
            "heading": heading, "headings": [name for _, _, name in headings],
            "text": text[:max_chars], "truncated": len(text) > max_chars,
            "status": "source-inspected-not-reviewed"}

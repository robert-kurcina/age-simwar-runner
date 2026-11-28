"""Read-only discovery of Markdown material in explicitly pinned local vaults.

This is a discovery index, not a canon interpretation or scenario compiler.
Authorized local Git checkouts or bounded trusted connector exports and full commit IDs are accepted. Inspection
reuses the existing pinned-source reader; neither stage changes game state.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import posixpath
from collections import deque

from age_runtime.core.source_compiler import git, read_pinned_source, parse_json

_COMMIT = re.compile(r"[0-9a-f]{40}\Z")
_TOKEN = re.compile(r"[^\W_]+", re.UNICODE)


def _identity(owner, revision, owners):
    if not isinstance(owner, str) or owner not in owners:
        raise ValueError("unapproved source owner")
    if not isinstance(revision, str) or not _COMMIT.fullmatch(revision):
        raise ValueError("source revision must be a full commit SHA")
    if isinstance(owners[owner], dict):
        source = owners[owner]
        if set(source) != {"kind", "files"} or source["kind"] != "connector-export-v1" or not isinstance(source["files"], list):
            raise ValueError("invalid connector source manifest")
        return source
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
    coverage = {}
    for owner, revision in sorted(revisions.items()):
        root = _identity(owner, revision, owners)
        if isinstance(root, dict):
            paths = []
            seen = set()
            for record in root["files"]:
                if not isinstance(record, dict) or set(record) != {"revision", "path", "blob_sha", "content_base64"} or not all(isinstance(v, str) for v in record.values()):
                    raise ValueError("invalid connector source record")
                key = (record["revision"], record["path"])
                if key in seen:
                    raise ValueError("duplicate connector source identity")
                seen.add(key)
                if record["revision"] == revision:
                    paths.append(record["path"])
            coverage[owner] = "exported-files-only"
        else:
            records = git(root, "ls-tree", "-r", "-z", revision).split(b"\0")
            paths = []
            for record in records:
                if not record:
                    continue
                metadata, encoded = record.split(b"\t", 1)
                mode, kind, _blob = metadata.decode("ascii").split()
                if kind == "blob" and mode in {"100644", "100755"}:
                    paths.append(encoded.decode("utf-8"))
            coverage[owner] = "pinned-git-markdown-tree"
        for path in sorted(paths):
            if not _markdown_path(path):
                continue
            relative = PurePosixPath(path)
            items.append({"owner": owner, "revision": revision, "path": path,
                          "title_hint": relative.stem.replace("_", " ").replace("-", " ")})
    return {"version": 1, "status": "unreviewed-discovery",
            "coverage": coverage, "documents": items}


def _markdown_path(path):
    if not isinstance(path, str) or not path:
        return False
    relative = PurePosixPath(path)
    return (not relative.is_absolute() and ".." not in relative.parts
            and str(relative) == path and relative.suffix.lower() == ".md")


def _read_document(owners, document):
    if not isinstance(document, dict) or set(document) != {
            "owner", "revision", "path", "title_hint"}:
        raise ValueError("invalid discovery document")
    owner, revision, path = (document[k] for k in ("owner", "revision", "path"))
    root = _identity(owner, revision, owners)
    if not _markdown_path(path):
        raise ValueError("invalid Markdown path")
    if not isinstance(root, dict):
        record = git(root, "--literal-pathspecs", "ls-tree", "-z", revision, "--", path)
        if not record or record.count(b"\0") != 1 or not record.startswith((b"100644 blob ", b"100755 blob ")):
            raise ValueError("source is not a regular Markdown blob")
        if record.split(b"\t", 1)[1][:-1].decode("utf-8") != path:
            raise ValueError("source path mismatch")
    return read_pinned_source(owners, owner, revision, path)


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
    raw = _read_document(owners, document)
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


def _catalog_documents(catalog):
    if not isinstance(catalog, dict) or catalog.get("version") != 1 or not isinstance(catalog.get("documents"), list):
        raise ValueError("invalid catalog")
    documents = {}
    for doc in catalog["documents"]:
        if not isinstance(doc, dict) or set(doc) != {"owner", "revision", "path", "title_hint"} or not all(isinstance(v, str) for v in doc.values()) or not _markdown_path(doc["path"]):
            raise ValueError("invalid catalog document")
        key = (doc["owner"], doc["revision"], doc["path"])
        if key in documents:
            raise ValueError("duplicate catalog document")
        documents[key] = doc
    return documents


def _bounded(value, upper, label):
    if type(value) is not int or not 1 <= value <= upper:
        raise ValueError("invalid " + label)


def search_content(owners, catalog, query, *, limit=20, max_documents=10000):
    """Lexical body search over a bounded, explicit catalog; not semantic review.

    Return exact matching lines and nearest preceding heading, with pinned
    identities and content hashes. One best match per document; query terms
    may occur on different lines. Never silently claim complete coverage.
    """
    _bounded(limit, 200, "result limit")
    _bounded(max_documents, 100000, "document budget")
    if not isinstance(query, str) or len(query) > 1000:
        raise ValueError("invalid content query")
    terms = set(t.casefold() for t in _TOKEN.findall(query))
    if not terms:
        raise ValueError("empty content query")
    docs = _catalog_documents(catalog)
    ranked = []
    for key in sorted(docs)[:max_documents]:
        doc = docs[key]
        raw = _read_document(owners, doc)
        lines = raw.decode("utf-8").splitlines()
        heading = None
        best = None
        found = set()
        fence = None
        for number, line in enumerate(lines, 1):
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
            match = re.match(r"^ {0,3}#{1,6}\s+(.+?)\s*$", line)
            if match:
                heading = match.group(1)
            overlap = terms & set(t.casefold() for t in _TOKEN.findall(line))
            found.update(overlap)
            if overlap and (best is None or len(overlap) > best[0]):
                best = (len(overlap), number, heading, line)
        if best is not None:
            score, number, heading, line = best
            ranked.append((-len(found), -score, key, {
                "document": doc, "content_sha256": hashlib.sha256(raw).hexdigest(),
                "heading_hint": heading, "line": number,
                "excerpt": line[:1000], "excerpt_truncated": len(line) > 1000,
                "matched_terms": sorted(found)}))
    ranked.sort(key=lambda row: row[:3])
    scanned = min(len(docs), max_documents)
    return {"status": "unreviewed-content-search", "query": query,
            "search_scope": "markdown-lexical-content-excluding-fenced-code",
            "coverage": catalog.get("coverage", {}), "catalog_documents": len(docs),
            "scanned_documents": scanned, "document_budget_exhausted": scanned < len(docs),
            "matching_documents": len(ranked), "results_truncated": len(ranked) > limit,
            "results": [row[3] for row in ranked[:limit]]}


# Explicit Markdown links, Obsidian wiki links, and backticked Markdown paths.
# Never resolve URLs, image embeds, or external repository names.
_LINK = re.compile(r"(?<!!)\[\[([^\]\n]+)\]\]|(?<!!)\[[^\]\n]*\]\(([^)\n]+)\)|`([^`\n]+?\.md(?:#[^`\n]*)?)`")


def cross_references(owners, catalog, seeds, *, max_depth=2, max_documents=20, max_chars=12000):
    """Breadth-first inspection of explicit links inside the same owner/revision.

    Missing or ambiguous references are reported; no network access or guessed
    source selection. Traverse full source even when the returned text is capped.
    """
    _bounded(max_depth, 8, "reference depth")
    _bounded(max_documents, 200, "document budget")
    _bounded(max_chars, 100000, "text limit")
    docs = _catalog_documents(catalog)
    if not isinstance(seeds, list) or not seeds or len(seeds) > max_documents:
        raise ValueError("invalid reference seeds")
    queue = deque()
    seen = set()
    for doc in seeds:
        if not isinstance(doc, dict):
            raise ValueError("invalid reference seed")
        key = (doc.get("owner"), doc.get("revision"), doc.get("path"))
        if key not in docs or docs[key] != doc:
            raise ValueError("seed outside catalog")
        if key not in seen:
            seen.add(key)
            queue.append((key, 0))
    visited, edges = [], []
    omitted = 0
    while queue and len(visited) < max_documents:
        key, depth = queue.popleft()
        doc = docs[key]
        raw = _read_document(owners, doc)
        text = raw.decode("utf-8")
        visited.append({"document": doc, "depth": depth,
                        "content_sha256": hashlib.sha256(raw).hexdigest(),
                        "text": text[:max_chars], "truncated": len(text) > max_chars})
        # Strip fenced examples before looking for links.
        fence = None
        for line in text.splitlines():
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
            for match in _LINK.finditer(line):
                target = next(v for v in match.groups() if v is not None)
                target = target.split("|", 1)[0].strip().strip("<>")
                target = target.split("#", 1)[0]
                if not target or ":" in target or target.startswith(("/", "\\")):
                    continue
                if match.group(1) is not None and not PurePosixPath(target).suffix:
                    target += ".md"
                if not target.lower().endswith(".md"):
                    continue
                relative = posixpath.normpath(posixpath.join(posixpath.dirname(key[2]), target))
                candidates = [(key[0], key[1], p) for p in (relative, target)
                              if (key[0], key[1], p) in docs]
                candidates = list(dict.fromkeys(candidates))
                if not candidates and "/" not in target:
                    candidates = [k for k in docs if k[:2] == key[:2]
                                  and PurePosixPath(k[2]).name == target]
                status = "unresolved" if not candidates else "ambiguous" if len(candidates) > 1 else "resolved"
                dest = candidates[0] if status == "resolved" else None
                if dest is not None and dest not in seen:
                    if depth >= max_depth:
                        status = "depth-limit"
                    elif len(seen) >= max_documents:
                        status = "document-limit"
                    else:
                        seen.add(dest)
                        queue.append((dest, depth + 1))
                if len(edges) < 10000:
                    edges.append({"from": doc, "reference": target, "status": status,
                                  "to": docs[dest] if dest is not None else None})
                else:
                    omitted += 1
    return {"status": "unreviewed-cross-reference-inspection",
            "coverage": catalog.get("coverage", {}), "documents": visited,
            "references": edges, "omitted_reference_count": omitted,
            "max_depth": max_depth, "max_documents": max_documents}


def main(argv=None):
    """Trusted local referee CLI; JSON output contains private source material."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("owners", type=Path, help="Approved owner roots or connector exports JSON")
    parser.add_argument("revisions", type=Path, help="Owner IDs to full pinned commit SHA JSON")
    parser.add_argument("--prefix", action="append", default=[],
                        help="Optional owner-relative directory prefix (repeatable)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("discover")
    lookup = sub.add_parser("search")
    lookup.add_argument("query")
    lookup.add_argument("--limit", type=int, default=20)
    lookup.add_argument("--max-documents", type=int, default=10000)
    for command in ("inspect", "references"):
        reader = sub.add_parser(command)
        reader.add_argument("owner")
        reader.add_argument("path")
        reader.add_argument("--max-chars", type=int, default=12000)
        if command == "inspect":
            reader.add_argument("--heading")
        else:
            reader.add_argument("--max-depth", type=int, default=2)
            reader.add_argument("--max-documents", type=int, default=20)
    args = parser.parse_args(argv)
    try:
        owners = parse_json(args.owners.read_bytes())
        revisions = parse_json(args.revisions.read_bytes())
        catalog = discover(owners, revisions)
        if args.prefix:
            prefixes = [p.rstrip("/") + "/" for p in args.prefix]
            if any(p.startswith("/") or ".." in PurePosixPath(p).parts for p in prefixes):
                raise ValueError("invalid catalog prefix")
            catalog = {**catalog, "documents": [d for d in catalog["documents"]
                       if any(d["path"].startswith(p) for p in prefixes)],
                       "coverage": {k: v + ";prefix-filtered" for k, v in catalog["coverage"].items()}}
        if args.command == "discover":
            result = catalog
        elif args.command == "search":
            result = search_content(owners, catalog, args.query, limit=args.limit,
                                    max_documents=args.max_documents)
        else:
            doc = next((d for d in catalog["documents"]
                        if d["owner"] == args.owner and d["path"] == args.path), None)
            if doc is None:
                raise ValueError("source unavailable in selected catalog")
            if args.command == "inspect":
                result = inspect(owners, doc, heading=args.heading, max_chars=args.max_chars)
            else:
                result = cross_references(owners, catalog, [doc], max_depth=args.max_depth,
                                          max_documents=args.max_documents, max_chars=args.max_chars)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, TypeError, KeyError, OSError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

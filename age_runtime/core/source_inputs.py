"""Shared pinned source inputs; no scenario adjudication or runner imports."""
import base64
import binascii
from age_runtime.core.historical_dates import checked_date
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess

CLASSIFICATIONS = {"historical", "canonical", "derived", "estimated", "hypothetical"}


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("ambiguous duplicate JSON key: " + key)
        result[key] = value
    return result


def parse_json(raw):
    return json.loads(raw, object_pairs_hook=unique_pairs)


def git(root, *args):
    result = subprocess.run(["git", "-C", str(root), *args],
                            capture_output=True, check=False)
    if result.returncode:
        raise ValueError("local Git source unavailable")
    return result.stdout


def read_pinned_source(owners, owner, revision, path):
    """Read a Git blob or trusted connector export without changing provenance.

    Connector entries are operator-supplied assertions of repository identity
    and commit/path binding. Git blob SHA verifies the transferred bytes,
    not the authenticity of a fabricated manifest.
    """
    if owner not in owners or not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("unapproved or unpinned source")
    relative = PurePosixPath(path)
    if relative.is_absolute() or ".." in relative.parts or str(relative) != path or path == ".":
        raise ValueError("invalid source path")
    source = owners[owner]
    if not isinstance(source, dict):
        root = Path(source).resolve()
        if git(root, "cat-file", "-t", revision).strip() != b"commit":
            raise ValueError("source revision is not a commit")
        return git(root, "show", revision + ":" + path)
    if set(source) != {"kind", "files"} or source["kind"] != "connector-export-v1" or not isinstance(source["files"], list):
        raise ValueError("invalid connector source manifest")
    matches = []
    identities = set()
    for record in source["files"]:
        if not isinstance(record, dict) or set(record) != {"revision", "path", "blob_sha", "content_base64"} or not all(isinstance(v, str) for v in record.values()):
            raise ValueError("invalid connector source record")
        identity = (record["revision"], record["path"])
        if identity in identities:
            raise ValueError("duplicate connector source identity")
        identities.add(identity)
        if identity == (revision, path):
            matches.append(record)
    if len(matches) != 1:
        raise ValueError("pinned connector source unavailable")
    record = matches[0]
    try:
        raw = base64.b64decode(record["content_base64"], validate=True)
    except (ValueError, binascii.Error) as exc:
        raise ValueError("invalid connector source encoding") from exc
    blob = hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\x00" + raw).hexdigest()
    if blob != record["blob_sha"]:
        raise ValueError("connector source blob mismatch")
    return raw


def resolve_reference(ref, owners, effective_date):
    fields = {"owner", "revision", "path", "entity", "field", "effective_date", "classification"}
    if not isinstance(ref, dict) or set(ref) != fields or not all(
            isinstance(v, str) and v for v in ref.values()):
        raise ValueError("invalid reference")
    if ref["owner"] not in owners:
        raise ValueError("unapproved source owner")
    if not re.fullmatch(r"[0-9a-f]{40}", ref["revision"]):
        raise ValueError("source revision must be a full commit SHA")
    path = PurePosixPath(ref["path"])
    if path.is_absolute() or ".." in path.parts or path.suffix != ".json" or str(path) != ref["path"]:
        raise ValueError("source path must be a relative JSON path")
    if ref["classification"] not in CLASSIFICATIONS:
        raise ValueError("unresolved or invalid source classification")
    if checked_date(ref["effective_date"]) != effective_date:
        raise ValueError("reference effective date differs from scenario")
    raw = read_pinned_source(owners, ref["owner"], ref["revision"], str(path))
    data = parse_json(raw)
    try:
        entity = data["entities"][ref["entity"]]
        record = entity["fields"][ref["field"]]
        if set(record) != {"value", "effective_date", "classification"}:
            raise ValueError("invalid source record")
        if (record["effective_date"] != ref["effective_date"] or
                record["classification"] != ref["classification"]):
            raise ValueError("source metadata conflicts with reference")
        value = record["value"]
    except (KeyError, TypeError) as exc:
        raise ValueError("missing or malformed source selector") from exc
    if type(value) is not int or value < 0:
        raise ValueError("source must contain a nonnegative integer")
    return value, {**ref, "content_sha256": hashlib.sha256(raw).hexdigest(), "value": value}


def resolve_evidence(ref, owners):
    """Bind reviewed narrative evidence without treating prose as a numeric fact."""
    fields = {"owner", "revision", "path", "heading", "reviewed_for", "classification"}
    if not isinstance(ref, dict) or set(ref) != fields or not all(
            isinstance(v, str) and v for v in ref.values()):
        raise ValueError("invalid evidence reference")
    if ref["owner"] not in owners:
        raise ValueError("unapproved evidence owner")
    if not re.fullmatch(r"[0-9a-f]{40}", ref["revision"]):
        raise ValueError("evidence requires full commit SHA")
    path = PurePosixPath(ref["path"])
    if path.is_absolute() or ".." in path.parts or path.suffix != ".md" or str(path) != ref["path"]:
        raise ValueError("evidence must reference a relative Markdown path")
    if ref["classification"] not in {"canonical", "historical"}:
        raise ValueError("invalid evidence classification")
    checked_date(ref["reviewed_for"])
    raw = read_pinned_source(owners, ref["owner"], ref["revision"], str(path))
    lines = raw.decode("utf-8").splitlines()
    headings = []
    fence = None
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
    matches = [(i, level) for i, level, name in headings if name == ref["heading"]]
    if len(matches) != 1:
        raise ValueError("missing or ambiguous evidence heading")
    start, level = matches[0]
    end = next((i for i, depth, _ in headings if i > start and depth <= level), len(lines))
    section = "\n".join(lines[start:end])
    return {**ref, "content_sha256": hashlib.sha256(raw).hexdigest(),
            "section_sha256": hashlib.sha256(section.encode()).hexdigest()}

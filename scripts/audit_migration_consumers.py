"""Read-only R1b reference inventory; not a proof of dependency closure."""
import argparse
import ast
import json
import posixpath
import re
import subprocess
from pathlib import Path, PurePosixPath

RETIRED = {"_tombstone", "tombstone", "tombstoned_experiments"}
WRAPPERS = ("browser_play", "campaign", "chat_handoff", "comparison", "continuity",
            "demo", "game", "interpretation", "library_service", "play",
            "private_play", "runner", "source_compiler", "visualization")
TOOLS = re.compile(r"\b(?:masked_direction|run_e2)\b")
PLANS = re.compile(r"(?:PLAN_NARRATIVE|GOALS_NARRATIVE|PLAN_STRATEGIC|PLAN_ACTUALIZER)\.md|(?:narrative|strategic|actualizer)/(?:PLAN|GOALS)\.md")
CLI = re.compile(r"\b(?:" + "|".join(WRAPPERS) + r")\.py\b")
RESEARCH_PATH = re.compile(r"(?:_research/narrative|narrative/_research)(?:/|\b)")
MARKDOWN_LINK = re.compile(r"!?\[[^\]\n]*\]\(([^)\n]+)\)")
MARKDOWN_DEFINITION = re.compile(r"^\s{0,3}\[[^\]\n]+\]:\s+(\S+)")
RESEARCH_OLD = "_research/narrative"
RESEARCH_NEW = "narrative/_research"
TRACK_DOCS = re.compile(r"(?:strategic-experience-first|strategic-chat-play-qualification|strategic-scenario-authoring|great-war-experience)\.md")
NARRATIVE_DOCS = re.compile(r"narrative-(?:chat-play-qualification|gm-fiat|time-management|selective-simulation-fidelity|stakes-forewarning|character-portrayal|rule-of-fun-scene-role-context|spectacle)\.md")
SOURCE_PATHS = re.compile(r"\b(?:frameworks|campaigns)\b")
MYTHOS_FRAMEWORKS = re.compile(r"\b(?:CHARACTER_DESIGN\.md|character-system\.json|fear-metaphysical-sources\.json|fear-zoology\.json|framework\.json|professional-progression\.json|provenance\.json)\b")
SCENARIO_PATHS = re.compile(r"\bscenarios\b|docs/candidates|narrative/candidates|scenario-spec\.json|inventory\.json")
# Detect common literal forms of relocated Strategic scenario directories.
LEGACY_STRATEGIC_SCENARIO = re.compile(
    r"(?<!strategic/)\bscenarios/(?:(?:qualification|sh44ser|great-war)(?:/|(?=[\"']|$))"
    r"|(?:great-war-quarterly-boundary|quarterly-matrix-synthetic)\.json\b)"
    r"|\bdocs/candidates(?:/|(?=[\"']|$))")
EXECUTABLE_SUFFIXES = {".py", ".yaml", ".yml", ".sh", ".js", ".ps1", ".bat"}
DYNAMIC = re.compile(r"\b(?:__file__|importlib|run_module|run_path|glob|rglob)\b")
TEXT_SUFFIXES = {".py", ".md", ".json", ".txt", ".yaml", ".yml", ".toml",
                 ".ini", ".cfg", ".sh", ".ps1", ".bat", ".tsv", ".rst", ".js"}
TEXT_NAMES = {".gitignore", ".gitattributes", ".ignore", "Makefile"}


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def excluded(path):
    parts = [p.casefold() for p in PurePosixPath(path).parts]
    return bool(set(parts[:-1]) & (RETIRED | {"private"})) or any(
        parts[i:i+2] == ["tools", "simwar"] for i in range(len(parts)-1))


def text_kind(path):
    p = PurePosixPath(path)
    return p.suffix.casefold() in TEXT_SUFFIXES or p.name in TEXT_NAMES


def legacy_strategic_scenario_lines(source):
    # Normalize same-line quoted path component joins, not arbitrary code.
    return [number for number, line in enumerate(source.splitlines(), 1)
            if LEGACY_STRATEGIC_SCENARIO.search(re.sub(r"[\"']\s*/\s*[\"']", "/", line))]


def active_executable(path):
    parts = PurePosixPath(path).parts
    return (PurePosixPath(path).suffix.casefold() in EXECUTABLE_SUFFIXES
            and not set(parts[:-1]) & {"docs", "_research", "evidence", "candidates"}
            and path != "scripts/audit_migration_consumers.py")


def import_hits(source):
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [node.module or ""] + [a.name for a in node.names]
        else:
            continue
        for name in names:
            parts = name.split(".")
            if parts[0] in WRAPPERS or any(
                p in {"masked_direction", "run_e2"} for p in parts
            ):
                found.append({"line": node.lineno, "name": name})
    return sorted(found, key=lambda x: (x["line"], x["name"]))


def projected_path(path):
    if path == RESEARCH_OLD or path.startswith(RESEARCH_OLD + "/"):
        return RESEARCH_NEW + path[len(RESEARCH_OLD):]
    return path


def local_link(source_path, raw):
    # Simple inline/reference-definition destinations only. Ignore anchors,
    # external URLs, absolute paths and unsupported link syntax.
    raw = raw.strip()
    if raw.startswith("<") and ">" in raw:
        raw = raw[1:raw.index(">")]
    else:
        raw = raw.split(maxsplit=1)[0] if raw else ""
    if not raw or raw.startswith(("#", "/", "\\")) or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", raw):
        return None
    from urllib.parse import unquote
    target = unquote(raw.split("#", 1)[0].split("?", 1)[0])
    if not target:
        return None
    result = posixpath.normpath(posixpath.join(posixpath.dirname(source_path), target))
    if result == ".." or result.startswith("../"):
        return None
    return result


def research_links(path, source, paths, projected_paths):
    # Locate candidate links touching the move, not every Markdown link in
    # the repository. Keep paths/line numbers only, never surrounding prose.
    records = []
    for number, line in enumerate(source.splitlines(), 1):
        matches = list(MARKDOWN_LINK.finditer(line))
        definition = MARKDOWN_DEFINITION.match(line)
        if definition:
            matches.append(definition)
        for match in matches:
            raw = match.group(1)
            target = local_link(path, raw)
            if target is None:
                continue
            if projected_path(path) == path and projected_path(target) == target:
                continue
            if excluded(target + "/placeholder") or target == "private":
                continue
            projected_target = local_link(projected_path(path), raw)
            expected = projected_path(target)
            records.append({"line": number, "target": target,
                            "baseline_exists": target in paths,
                            "projected_source": projected_path(path),
                            "projected_target": projected_target,
                            "expected_target": expected,
                            "projected_exists": projected_target in projected_paths,
                            "needs_review": projected_target != expected})
    return records


def inspect(root):
    if subprocess.run(["git", "-C", str(root), "diff", "--quiet", "HEAD", "--"],
                      check=False).returncode != 0:
        raise SystemExit("Tracked checkout must match HEAD; use a clean checkout")
    report = {"revision": git(root, "rev-parse", "HEAD").decode().strip(),
              "counts": {}, "matches": [], "skipped": [], "parse_errors": [],
              "research_links": [], "legacy_strategic_scenario_refs": []}
    def count(k):
        report["counts"][k] = report["counts"].get(k, 0) + 1

    tree_records = git(root, "ls-tree", "-rz", "HEAD").split(b"\0")
    paths = set()
    for record in tree_records:
        if record:
            meta, raw_path = record.split(b"\t", 1)
            if meta.split()[1] != b"blob":
                continue
            path = raw_path.decode("utf-8", errors="surrogateescape")
            if excluded(path):
                continue
            paths.add(path)
            paths.update(str(p) for p in PurePosixPath(path).parents)
    projected_paths = {projected_path(p) for p in paths}
    for record in tree_records:
        if not record:
            continue
        meta, raw_path = record.split(b"\t", 1)
        mode, kind, blob = meta.decode("ascii").split()
        path = raw_path.decode("utf-8", errors="surrogateescape")
        count("tree_entries")
        # Before any content read: directory fences, regular blobs, text candidates.
        if excluded(path):
            count("excluded")
            continue
        if kind != "blob" or mode not in {"100644", "100755"} or not text_kind(path):
            count("non_text_or_nonregular")
            report["skipped"].append({"path": path, "reason": "non_text_or_nonregular"})
            continue
        # Read the exact committed blob rather than a worktree path or symlink.
        raw = git(root, "cat-file", "blob", blob)
        if b"\0" in raw:
            count("binary")
            report["skipped"].append({"path": path, "reason": "binary"})
            continue
        try:
            source = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            count("decode_error")
            report["skipped"].append({"path": path, "reason": "decode_error"})
            continue
        count("scanned")
        if active_executable(path):
            report["legacy_strategic_scenario_refs"].extend(
                {"path": path, "line": number}
                for number in legacy_strategic_scenario_lines(source))
        lines = {"tool_refs": [], "wrapper_cli_refs": [], "dynamic_path_refs": [], "track_plan_refs": [], "research_path_refs": [], "strategic_doc_refs": [], "narrative_doc_refs": [], "source_path_refs": [], "mythos_framework_refs": [], "scenario_candidate_refs": []}
        for number, line in enumerate(source.splitlines(), 1):
            for label, pattern in (("tool_refs", TOOLS), ("wrapper_cli_refs", CLI),
                                   ("dynamic_path_refs", DYNAMIC), ("track_plan_refs", PLANS),
                                   ("research_path_refs", RESEARCH_PATH), ("strategic_doc_refs", TRACK_DOCS), ("narrative_doc_refs", NARRATIVE_DOCS), ("source_path_refs", SOURCE_PATHS), ("mythos_framework_refs", MYTHOS_FRAMEWORKS), ("scenario_candidate_refs", SCENARIO_PATHS)):
                if pattern.search(line):
                    lines[label].append(number)
        if path.endswith(".md"):
            links = research_links(path, source, paths, projected_paths)
            if links:
                report["research_links"].append({"path": path, "links": links})
        imports = []
        if path.endswith(".py"):
            try:
                imports = import_hits(source)
            except (SyntaxError, ValueError) as exc:
                report["parse_errors"].append({"path": path, "line": getattr(exc, "lineno", None)})
        if any(lines.values()) or imports:
            # No matched content, private job data or archived directory names.
            report["matches"].append({"path": path, **lines, "imports": imports})
    return report


def self_test():
    assert excluded("x/Tombstone/bad.md")
    assert excluded("_tombstone/hidden.py")
    assert excluded("x/tombstoned_experiments/a.md")
    assert excluded("tools/simwar/input.json")
    assert excluded("private/jobs.json")
    assert not excluded("docs/tombstone-policy.md")
    assert not excluded("tools/masked_direction.py")
    assert TOOLS.search("python -m tools.masked_direction")
    assert TOOLS.search("from tools import run_e2")
    assert PLANS.search("../PLAN_NARRATIVE.md#anchor")
    assert PLANS.search("narrative/GOALS.md")
    assert SOURCE_PATHS.search('ROOT / "campaigns"')
    assert SOURCE_PATHS.search("frameworks/mythos/fear-zoology.json")
    assert MYTHOS_FRAMEWORKS.search('FRAMEWORK_ROOT / "fear-zoology.json"')
    assert SCENARIO_PATHS.search("scenarios/sh44ser/conflagration/inventory.json")
    assert SCENARIO_PATHS.search("docs/candidates/seal-story-candidate.json")
    assert legacy_strategic_scenario_lines('ROOT / "scenarios" / "qualification"') == [1]
    assert legacy_strategic_scenario_lines('"scenarios/qualification/inventory.json"') == [1]
    assert not legacy_strategic_scenario_lines('ROOT / "strategic" / "scenarios" / "qualification"')
    assert not legacy_strategic_scenario_lines('"strategic/scenarios/qualification/inventory.json"')
    assert legacy_strategic_scenario_lines('ROOT / "scenarios" / "sh44ser" / "conflagration"') == [1]
    assert legacy_strategic_scenario_lines('"scenarios/great-war/manafount/README.md"') == [1]
    assert not legacy_strategic_scenario_lines('"strategic/scenarios/sh44ser/conflagration/inventory.json"')
    assert legacy_strategic_scenario_lines('"scenarios/great-war-quarterly-boundary.json"') == [1]
    assert legacy_strategic_scenario_lines('ROOT / "scenarios" / "quarterly-matrix-synthetic.json"') == [1]
    assert legacy_strategic_scenario_lines('"docs/candidates/seal-story-candidate.json"') == [1]
    assert legacy_strategic_scenario_lines('ROOT / "docs" / "candidates"') == [1]
    assert not legacy_strategic_scenario_lines('"strategic/scenarios/great-war-quarterly-boundary.json"')
    assert not legacy_strategic_scenario_lines('"narrative/candidates/seal-story-candidate.json"')
    assert active_executable("age_runtime/interfaces/strategic_agent_pilot.py")
    assert not active_executable("narrative/_research/example/replay.js")
    assert NARRATIVE_DOCS.search("docs/narrative-gm-fiat.md#anchor")
    assert NARRATIVE_DOCS.search("narrative/docs/narrative-time-management.md")
    assert TRACK_DOCS.search("docs/strategic-experience-first.md#anchor")
    assert TRACK_DOCS.search("strategic/docs/great-war-experience.md")
    assert RESEARCH_PATH.search("../_research/narrative/file.md")
    assert RESEARCH_PATH.search("narrative/_research/file.md")
    paths = {"_research/narrative/a.md", "_research/narrative/b.md", "docs/x.md"}
    projected = {projected_path(p) for p in paths}
    incoming = research_links("docs/x.md", "[a](../_research/narrative/a.md#heading)", paths, projected)
    assert incoming[0]["baseline_exists"] and incoming[0]["needs_review"]
    assert not incoming[0]["projected_exists"]
    internal = research_links("_research/narrative/a.md", "[b](b.md)", paths, projected)
    assert internal[0]["projected_exists"] and not internal[0]["needs_review"]
    outgoing = research_links("_research/narrative/a.md", "[x](../../docs/x.md)", paths, projected)
    assert outgoing[0]["projected_exists"] and not outgoing[0]["needs_review"]
    assert local_link("a.md", "https://example.com/a") is None
    assert local_link("docs/x.md", "../_research/narrative/a.md#x") == "_research/narrative/a.md"
    assert CLI.search("python game.py list")
    assert not CLI.search("endgame.py")
    assert import_hits("from tools import masked_direction\nimport runner as r\n") == [
        {"line": 1, "name": "masked_direction"}, {"line": 2, "name": "runner"}]
    print("R1b scanner self-test passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--reject-legacy-strategic-scenario-paths", "--reject-legacy-qualification-paths", action="store_true",
                        help="Fail on detected obsolete Strategic scenario and Narrative candidate paths in active executable text")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if args.output is None:
        parser.error("--output is required")
    root = Path(git(Path.cwd(), "rev-parse", "--show-toplevel").decode().strip())
    report = inspect(root)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"revision": report["revision"], "counts": report["counts"],
                      "matching_files": len(report["matches"]),
                      "parse_errors": len(report["parse_errors"]),
                      "legacy_strategic_scenario_refs": len(report["legacy_strategic_scenario_refs"]),
                      "research_link_sources": len(report["research_links"]),
                      "research_links_needing_review": sum(
                          link["needs_review"] for item in report["research_links"]
                          for link in item["links"])}, sort_keys=True))
    if args.reject_legacy_strategic_scenario_paths and report["legacy_strategic_scenario_refs"]:
        raise SystemExit("Obsolete scenario or candidate paths: " +
                         json.dumps(report["legacy_strategic_scenario_refs"]))


if __name__ == "__main__":
    main()

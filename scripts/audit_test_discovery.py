"""Compare actual unittest discovery against a pinned baseline checkout.

Run from the candidate root with an extracted public baseline path.
No tests are executed by discovery; existing CI executes the full suites.
"""
import argparse
import ast
import csv
import hashlib
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys

DISCOVER = """
import json
import sys
import unittest
def ids(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from ids(item)
        else:
            yield item.id()
loader = unittest.TestLoader()
suite = loader.discover(sys.argv[1])
if loader.errors:
    raise SystemExit("\\n".join(loader.errors))
print("AGE_DISCOVERY_IDS=" + json.dumps(list(ids(suite))))
"""
OLD = "tests.test_actualizer.ActualizerTests."
NEW = "actualizer.tests.cases.ActualizerTests."


def discover(root, start):
    output = subprocess.check_output(
        [sys.executable, "-c", DISCOVER, start], cwd=root, text=True)
    matches = [line for line in output.splitlines()
               if line.startswith("AGE_DISCOVERY_IDS=")]
    if len(matches) != 1:
        raise SystemExit("Expected one discovery record")
    return json.loads(matches[0].split("=", 1)[1])


def normalize(test_id, mappings=()):
    for old, new in mappings:
        for prefix in (old, new, old.removeprefix("tests.")):
            if test_id.startswith(prefix + "."):
                return old + test_id[len(prefix):]
    # Also support unittest discover -s tests (no package prefix).
    for prefix in (NEW, OLD, "test_actualizer.ActualizerTests."):
        if test_id.startswith(prefix):
            return OLD + test_id[len(prefix):]
    return test_id


def compare(before, after, mappings=()):
    b, a = (Counter(normalize(i, mappings) for i in ids) for ids in (before, after))
    if b != a or any(n != 1 for n in a.values()):
        raise SystemExit(json.dumps({"removed": dict(b-a), "added": dict(a-b),
                                    "duplicates": {k:v for k,v in a.items() if v != 1}}))
    actualizer = sorted(k for k in a if k.startswith(OLD))
    if len(actualizer) != 9:
        raise SystemExit("Expected nine Actualizer test cases, found " + str(len(actualizer)))
    relocated = {}
    for old, new in mappings:
        previous = [i for i in before if normalize(i, mappings).startswith(old + ".")]
        current = [i for i in after if normalize(i, mappings).startswith(old + ".")]
        if not previous or any(not i.startswith(new + ".") for i in current):
            raise SystemExit("Missing or noncanonical relocated cases: " + old)
        relocated[old] = len(current)
    return {"count": len(after), "actualizer": actualizer, "relocated": relocated,
            "baseline_ids": before, "candidate_ids": after}


def read_map(path):
    if path is None:
        return []
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if reader.fieldnames != ["old_module", "new_module"]:
            raise ValueError("Invalid test migration map header")
        rows = [(r["old_module"], r["new_module"]) for r in reader]
    if (len({a for a, _ in rows}) != len(rows)
            or len({b for _, b in rows}) != len(rows)
            or any(not a.startswith("tests.test_") or not b.startswith(
                ("narrative.tests.cases_", "strategic.tests.cases_")) for a, b in rows)):
        raise ValueError("Invalid or duplicate test migration map entries")
    return rows


def inventory(root, mappings):
    """Public root test-module inventory; imports are evidence, not ownership."""
    result = []
    owners = dict(mappings)
    for path in sorted((root / "tests").glob("test_*.py")):
        raw = path.read_bytes()
        tree = ast.parse(raw, filename=path.name)
        imports = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.update(node.module + "." + alias.name for alias in node.names)
        module = "tests." + path.stem
        result.append({"path": path.relative_to(root).as_posix(),
                       "blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode()
                                                + b"\0" + raw).hexdigest(),
                       "project_imports": sorted(i for i in imports if i.startswith(
                           ("age_runtime.", "tests.", "actualizer.", "narrative.", "strategic."))),
                       "cross_test_imports": sorted(i for i in imports if i.startswith("tests.")),
                       "path_sensitive_lines": sorted({n.lineno for n in ast.walk(tree)
                           if isinstance(n, ast.Name) and n.id == "__file__"}),
                       "declared_test_methods": sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                           and n.name.startswith("test_") for n in ast.walk(tree)),
                       "disposition": owners.get(module, "actualizer_adapter" if module ==
                           "tests.test_actualizer" else "review_before_move")})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--map", type=Path, help="Explicit old/new module mapping TSV")
    parser.add_argument("--inventory", type=Path, help="Write baseline root-test dependency inventory")
    args = parser.parse_args()
    mappings = read_map(args.map)
    if args.inventory is not None:
        args.inventory.write_text(json.dumps(inventory(args.baseline.resolve(), mappings),
                                              indent=2, sort_keys=True) + "\n")
    report = {}
    for start in (".", "tests"):
        report[start] = compare(discover(args.baseline.resolve(), start),
                                discover(Path.cwd(), start), mappings)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: {"count": v["count"], "actualizer": len(v["actualizer"])}
                      for k, v in report.items()}, sort_keys=True))


if __name__ == "__main__":
    main()

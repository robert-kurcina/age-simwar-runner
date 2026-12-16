"""Compare actual unittest discovery against a pinned baseline checkout.

Run from the candidate root with an extracted public baseline path.
No tests are executed by discovery; existing CI executes the full suites.
"""
import argparse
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


def normalize(test_id):
    # Also support unittest discover -s tests (no package prefix).
    for prefix in (NEW, OLD, "test_actualizer.ActualizerTests."):
        if test_id.startswith(prefix):
            return OLD + test_id[len(prefix):]
    return test_id


def compare(before, after):
    b, a = Counter(map(normalize, before)), Counter(map(normalize, after))
    if b != a or any(n != 1 for n in a.values()):
        raise SystemExit(json.dumps({"removed": dict(b-a), "added": dict(a-b),
                                    "duplicates": {k:v for k,v in a.items() if v != 1}}))
    actualizer = sorted(k for k in a if k.startswith(OLD))
    if len(actualizer) != 9:
        raise SystemExit("Expected nine Actualizer test cases, found " + str(len(actualizer)))
    return {"count": len(after), "actualizer": actualizer,
            "baseline_ids": before, "candidate_ids": after}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    report = {}
    for start in (".", "tests"):
        report[start] = compare(discover(args.baseline.resolve(), start),
                                discover(Path.cwd(), start))
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: {"count": v["count"], "actualizer": len(v["actualizer"])}
                      for k, v in report.items()}, sort_keys=True))


if __name__ == "__main__":
    main()

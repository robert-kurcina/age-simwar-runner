"""Persistent R5d boundary guard for the static dependency audit.

The historical ownership ledger is a pinned snapshot, not a permanent cap on
module count. Explicitly review new shared-to-track dispatch edges.
"""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

SHARED_DISPATCH = {
    "age_runtime.core.scenario_profile": {"strategic.runtime", "strategic.runtime.great_war"},
    "age_runtime.examples.demo": {"strategic.runtime", "strategic.runtime.observations",
                                  "strategic.runtime.runner"},
    "age_runtime.interfaces.interpretation": {"strategic.runtime", "strategic.runtime.observations",
                                             "strategic.runtime.runner"},
}


def owner(name):
    if name == "actualizer" or name.startswith("actualizer."):
        return "actualizer"
    if name == "narrative.runtime" or name.startswith("narrative.runtime."):
        return "narrative"
    if name == "strategic.runtime" or name.startswith("strategic.runtime."):
        return "strategic"
    if name == "age_runtime" or name.startswith("age_runtime."):
        return "shared"
    raise ValueError("unclassified runtime module: " + name)


def verify(report):
    problems = []
    graph = report["runtime_edges"]
    runtime = {r["module"]: r["path"] for r in report["runtime"]}
    inventory = report["python_inventory"]
    aliases = {r["module"] for r in inventory.values() if r["category"] == "compatibility"}
    roots = {r["module"] for r in inventory.values() if r["category"] == "root_entry"}
    if set(graph) != set(runtime) or len(runtime) != len(report["runtime"]):
        problems.append("runtime inventory and graph disagree")
    if report["errors"] or report["missing_seeds"]:
        problems.append("audit errors or missing seeds")
    for name, path in runtime.items():
        src = owner(name)
        record = inventory[path]
        if record["unresolved_internal"]:
            problems.append("unresolved internal runtime imports: " + name)
        for edge in record["imports"]:
            if edge["target"] in aliases | roots:
                problems.append("canonical import through compatibility/command: " + name + " -> " + edge["target"])
        for target in graph[name]:
            dst = owner(target)
            if src == dst:
                continue
            if "actualizer" in (src, dst) or {src, dst} == {"narrative", "strategic"}:
                problems.append("unapproved track dependency: " + name + " -> " + target)
            elif src == "shared" and target not in SHARED_DISPATCH.get(name, set()):
                problems.append("unreviewed shared dispatch: " + name + " -> " + target)
    if problems:
        raise ValueError("\n".join(sorted(set(problems))))
    return Counter(owner(name) for name in runtime)


def self_test():
    import copy
    names = ["narrative.runtime.game", "strategic.runtime.runner", "age_runtime.core.persistence", "actualizer.engine"]
    report = {"runtime": [{"module": n, "path": n} for n in names],
              "runtime_edges": {n: [] for n in names},
              "python_inventory": {n: {"module": n, "category": "runtime", "imports": [],
                                       "unresolved_internal": []} for n in names},
              "errors": [], "missing_seeds": []}
    report["python_inventory"]["alias"] = {"module": "age_runtime.core.runner", "category": "compatibility"}
    report["runtime_edges"][names[0]] = [names[2]]
    assert verify(report) == {"narrative": 1, "strategic": 1, "shared": 1, "actualizer": 1}
    for src, dst in ((names[0], names[1]), (names[1], names[3]), (names[2], names[1])):
        bad = copy.deepcopy(report)
        bad["runtime_edges"][src] = [dst]
        try:
            verify(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("guard accepted invalid dependency")
    bad = copy.deepcopy(report)
    bad["python_inventory"][names[0]]["imports"] = [{"target": "age_runtime.core.runner"}]
    try:
        verify(bad)
    except ValueError:
        pass
    else:
        raise AssertionError("guard accepted compatibility dependency")
    print("R5d boundary guard self-test passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--baseline-ledger", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    if args.report:
        report = json.loads(args.report.read_text())
        counts = verify(report)
        if args.baseline_ledger:
            with args.baseline_ledger.open() as stream:
                rows = list(csv.DictReader(stream, delimiter="\t"))
            actual = {(r["module"], r["path"], owner(r["module"])) for r in report["runtime"]}
            expected = {(r["module"], r["path"], r["owner"]) for r in rows}
            assert len(rows) == len(expected) == len(actual) == 215
            assert expected == actual and all(r["rationale"].strip() for r in rows)
        print("Canonical runtime boundary:", dict(sorted(counts.items())))
    elif not args.self_test:
        parser.error("provide --report or --self-test")


if __name__ == "__main__":
    main()

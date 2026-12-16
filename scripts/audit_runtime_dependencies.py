"""R5a: deterministic, read-only static dependency evidence (not move authorization)."""
import argparse
import ast
from collections import Counter, defaultdict
import importlib.util
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import tokenize


EXCLUDED = {"_tombstone", "tombstone", "tombstoned_experiments", "private"}
PREFIXES = {"age_runtime", "actualizer", "narrative", "strategic"}
ROOT_WRAPPERS = {"browser_play", "campaign", "chat_handoff", "comparison",
                 "continuity", "demo", "game", "interpretation", "library_service",
                 "play", "private_play", "runner", "source_compiler", "visualization"}
# Include file/CLI/module references, even when not a resolvable import.
REFERENCE = re.compile(r"\b(?:age_runtime|actualizer|narrative|strategic)(?:[./][A-Za-z_][\w-]*)+"
                       r"|(?<![\w./])(?:" + "|".join(sorted(ROOT_WRAPPERS)) + r")\.py\b"
                       r"|\b(?:masked_direction|run_e2)\.py\b")
DYNAMIC_CALLS = {"import_module", "__import__", "run_module", "run_path",
                 "spec_from_file_location", "module_from_spec", "exec", "eval",
                 "glob", "rglob", "iter_modules", "walk_packages",
                 "subprocess.run", "subprocess.Popen", "subprocess.check_output",
                 "subprocess.check_call"}
STRATEGIC_ALIASES = {
    "age_runtime/core/actions.py",
    "age_runtime/core/actors.py",
    "age_runtime/core/campaign.py",
    "age_runtime/core/campaign_discovery.py",
    "age_runtime/core/canonical_batch.py",
    "age_runtime/core/causal_compiler.py",
    "age_runtime/core/chat_handoff.py",
    "age_runtime/core/communications.py",
    "age_runtime/core/comparison.py",
    "age_runtime/core/concern_exchange.py",
    "age_runtime/core/continuity.py",
    "age_runtime/core/decision_support.py",
    "age_runtime/core/diplomacy.py",
    "age_runtime/core/draft_compilation.py",
    "age_runtime/core/draft_rehearsal.py",
    "age_runtime/core/dynamic_developments.py",
    "age_runtime/core/economy.py",
    "age_runtime/core/establishment.py",
    "age_runtime/core/event_generator.py",
    "age_runtime/core/events.py",
    "age_runtime/core/faction_deliberation.py",
    "age_runtime/core/github_resources.py",
    "age_runtime/core/great_war.py",
    "age_runtime/core/historical_boundary.py",
    "age_runtime/core/inference_context.py",
    "age_runtime/core/institutional_memory.py",
    "age_runtime/core/matrix_effects.py",
    "age_runtime/core/matrix_qualification.py",
    "age_runtime/core/negotiation.py",
    "age_runtime/core/novel_interventions.py",
    "age_runtime/core/observations.py",
    "age_runtime/core/phase_memory.py",
    "age_runtime/core/play.py",
    "age_runtime/core/player_requests.py",
    "age_runtime/core/presets.py",
    "age_runtime/core/private_continuity.py",
    "age_runtime/core/private_openings.py",
    "age_runtime/core/private_play.py",
    "age_runtime/core/referee_exchange.py",
    "age_runtime/core/reserve_accounting.py",
    "age_runtime/core/resource_acquisition.py",
    "age_runtime/core/reviewed_delivery.py",
    "age_runtime/core/runner.py",
    "age_runtime/core/scenario_authoring.py",
    "age_runtime/core/scenario_preparation.py",
    "age_runtime/core/source_compiler.py",
    "age_runtime/core/staff_briefing.py",
    "age_runtime/core/stock_accounting.py",
    "age_runtime/core/strategic_attention.py",
    "age_runtime/core/strategic_configuration_review.py",
    "age_runtime/core/strategic_cycle.py",
    "age_runtime/core/strategic_direction.py",
    "age_runtime/core/strategic_interaction.py",
    "age_runtime/core/strategic_settlement.py",
    "age_runtime/core/terminal_debrief.py",
    "age_runtime/core/transition_preview.py",
    "age_runtime/interfaces/browser_play.py",
    "age_runtime/interfaces/interactive_play.py",
    "age_runtime/interfaces/local_model.py",
    "age_runtime/interfaces/narrative.py",
    "age_runtime/interfaces/strategic_agent_pilot.py",
    "age_runtime/interfaces/strategic_revelation_trial.py",
    "age_runtime/interfaces/strategic_trial.py",
    "age_runtime/interfaces/strategic_trial_cli.py",
    "age_runtime/interfaces/visualization.py",
}
SEEDS = {
    "narrative": ("narrative.runtime.mythos", "narrative.runtime.game", "narrative.runtime.crucible_local"),
    "strategic": ("strategic.runtime.runner", "strategic.runtime.private_play",
                  "strategic.runtime.play", "strategic.runtime.great_war"),
    "actualizer": ("actualizer.engine", "actualizer.report", "actualizer.__main__"),
}


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def excluded(path):
    parts = PurePosixPath(path).parts
    return bool(set(p.casefold() for p in parts) & EXCLUDED) or parts[:2] == ("tools", "simwar")


def category(path):
    p = PurePosixPath(path).parts
    if any(part in {"_research", "evidence", "docs", "candidates"} for part in p[:-1]):
        return "reference_or_evidence"
    if "tests" in p[:-1]:
        return "test"
    if p[:2] == ("age_runtime", "mythos") or path == "age_runtime/interfaces/crucible_local.py" or path in STRATEGIC_ALIASES:
        return "compatibility"
    if p[0] == "age_runtime":
        return "runtime"
    if p[0] == "actualizer" and len(p) == 2 and p[-1].endswith(".py"):
        return "runtime"
    if p[0] in {"narrative", "strategic"} and len(p) > 2 and p[1] == "runtime":
        return "runtime"
    if p[0] == ".github":
        return "workflow"
    if p[0] in {"scripts", "tools"} or "scripts" in p[:-1]:
        return "tool"
    if len(p) == 1 and p[-1].endswith(".py"):
        return "root_entry"
    return "other"


def module_name(path):
    p = PurePosixPath(path)
    parts = list(p.with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts) if parts and all(x.isidentifier() for x in parts) else None


def dotted(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        left = dotted(node.value)
        return left + "." + node.attr if left else node.attr
    return ""


def module_prefix(name, modules):
    # Do not silently treat an unknown child as its parent package.
    return name if name in modules else None


def scan_python(path, source, modules):
    tree = ast.parse(source, filename=path)
    name = module_name(path)
    package = name if path.endswith("/__init__.py") else (name or "").rpartition(".")[0]
    edges, unresolved, markers, references = [], [], [], []
    scopes = []

    def add(target, node, kind):
        if target == name:
            return
        if target in modules:
            edges.append({"target": target, "line": node.lineno, "kind": kind,
                          "scope": "deferred" if scopes else "module"})
        elif target.split(".")[0] in PREFIXES:
            unresolved.append({"name": target, "line": node.lineno, "kind": kind})

    def dynamic_name(value):
        if not isinstance(value, ast.Constant) or not isinstance(value.value, str):
            return None
        return value.value

    class Visitor(ast.NodeVisitor):
        def visit_FunctionDef(self, node):
            # Defaults/decorators are evaluated outside the function; inspect
            # them separately rather than treating them as deferred code.
            for item in [*node.decorator_list, node.args, node.returns, *getattr(node, "type_params", [])]:
                if item is not None:
                    self.visit(item)
            scopes.append(node.name)
            for item in node.body:
                self.visit(item)
            scopes.pop()

        visit_AsyncFunctionDef = visit_FunctionDef

        def visit_Import(self, node):
            for alias in node.names:
                add(alias.name, node, "import")

        def visit_ImportFrom(self, node):
            base = node.module or ""
            if node.level:
                try:
                    base = importlib.util.resolve_name("." * node.level + base, package)
                except (ImportError, ValueError):
                    unresolved.append({"name": "." * node.level + base,
                                       "line": node.lineno, "kind": "relative"})
                    return
            if base:
                add(base, node, "from_base")
            for alias in node.names:
                child = base + "." + alias.name if base else alias.name
                if module_prefix(child, modules):
                    add(child, node, "from_submodule")
                elif alias.name == "*":
                    markers.append({"line": node.lineno, "kind": "star_import"})

        def visit_Call(self, node):
            call = dotted(node.func)
            last = call.rsplit(".", 1)[-1]
            if call in DYNAMIC_CALLS or last in DYNAMIC_CALLS:
                value = dynamic_name(node.args[0]) if node.args else None
                markers.append({"line": node.lineno, "kind": call or last,
                                "literal_first_arg": value is not None})
                if last in {"import_module", "__import__", "run_module"} and value:
                    if value.startswith("."):
                        # A relative dynamic import may specify a different package.
                        # Record for review; never guess its target.
                        markers.append({"line": node.lineno, "kind": "relative_dynamic_import"})
                    else:
                        add(value, node, "literal_dynamic")
            self.generic_visit(node)

        def visit_Name(self, node):
            if node.id == "__file__":
                markers.append({"line": node.lineno, "kind": "__file__"})

        def visit_Constant(self, node):
            if isinstance(node.value, str):
                for match in REFERENCE.finditer(node.value):
                    references.append({"line": node.lineno, "reference": match.group(0)})

    Visitor().visit(tree)
    # Importing a package child also executes ancestor package initializers.
    # Keep that evidence separate from explicitly written imports.
    for edge in list(edges):
        parts = edge["target"].split(".")
        for i in range(1, len(parts)):
            parent = ".".join(parts[:i])
            if parent in modules and parent != name:
                edges.append({**edge, "target": parent, "kind": "package_initializer"})
    def unique(items):
        return [dict(item) for item in sorted({tuple(sorted(x.items())) for x in items})]
    return {"imports": unique(edges), "unresolved_internal": unique(unresolved),
            "review_markers": unique(markers), "literal_references": unique(references)}


def reachable(graph, seeds):
    pending = list(seeds)
    seen = set()
    while pending:
        node = pending.pop()
        if node in seen or node not in graph:
            continue
        seen.add(node)
        pending.extend(graph[node] - seen)
    return seen


def components(graph):
    # Iterative Kosaraju: no recursion depth dependency on repository size.
    order, seen = [], set()
    for start in sorted(graph):
        if start in seen:
            continue
        stack = [(start, False)]
        while stack:
            node, done = stack.pop()
            if done:
                order.append(node)
            elif node not in seen:
                seen.add(node)
                stack.append((node, True))
                stack.extend((child, False) for child in sorted(graph[node], reverse=True)
                             if child not in seen)
    reverse = {node: set() for node in graph}
    for src, targets in graph.items():
        for dst in targets:
            reverse[dst].add(src)
    result, seen = [], set()
    for node in reversed(order):
        if node not in seen:
            group = reachable(reverse, [node]) - seen
            seen.update(group)
            result.append(sorted(group))
    return sorted(result)


def audit(root):
    revision = git(root, "rev-parse", "HEAD").decode().strip()
    paths = [p for p in git(root, "ls-files", "-z").decode().split("\0") if p and not excluded(p)]
    python_paths = [p for p in paths if p.endswith(".py")]
    modules = {}
    for path in python_paths:
        name = module_name(path)
        if name and category(path) != "reference_or_evidence":
            if name in modules:
                raise ValueError("duplicate module: " + name)
            modules[name] = path
    inventory, errors, nonpython = {}, [], []
    for path in sorted(paths):
        kind = category(path)
        if path.endswith(".py"):
            # Historical experiment scripts remain searchable as reference-only
            # evidence, not live dependency roots. No retired/private content read.
            try:
                with tokenize.open(root / path) as stream:
                    source = stream.read()
                entry = scan_python(path, source, modules)
                inventory[path] = {"category": kind, "module": module_name(path), **entry}
            except (OSError, SyntaxError, UnicodeError) as exc:
                errors.append({"path": path, "category": kind, "error": type(exc).__name__,
                               "line": getattr(exc, "lineno", None)})
        elif PurePosixPath(path).suffix.lower() in {".md", ".json", ".yml", ".yaml", ".sh", ".toml", ".txt", ".ps1", ".bat", ".cfg", ".ini", ".js"}:
            try:
                source = (root / path).read_text(encoding="utf-8")
            except (OSError, UnicodeError) as exc:
                errors.append({"path": path, "category": kind, "error": type(exc).__name__, "line": None})
                continue
            hits = [{"line": number, "reference": match.group(0)}
                    for number, line in enumerate(source.splitlines(), 1)
                    for match in REFERENCE.finditer(line)]
            if hits:
                nonpython.append({"path": path, "category": kind, "references": hits})

    runtime = {name: path for name, path in modules.items() if category(path) == "runtime"}
    graph = {name: {e["target"] for e in inventory.get(path, {}).get("imports", [])
                    if e["target"] in runtime} for name, path in runtime.items()}
    # A module reached via any written import, including deferred/conditional
    # imports, is a candidate dependency, not necessarily an eager dependency.
    reach = {track: reachable(graph, seeds) for track, seeds in SEEDS.items()}
    inbound = defaultdict(list)
    for path, record in inventory.items():
        for edge in record["imports"]:
            if edge["target"] in runtime:
                inbound[edge["target"]].append({"path": path, "category": record["category"],
                                               "line": edge["line"], "kind": edge["kind"],
                                               "scope": edge["scope"]})
    rows = [{"module": name, "path": path,
             "seed_reachability": sorted(track for track, nodes in reach.items() if name in nodes),
             "direct_consumers": inbound[name],
             "path_sensitive": any(x["kind"] == "__file__" for x in inventory.get(path, {}).get("review_markers", []))}
            for name, path in sorted(runtime.items())]
    cycles = [group for group in components(graph) if len(group) > 1]
    return {
        "revision": revision,
        "scope": "tracked files; private and retired paths excluded; static evidence only",
        "counts": {"tracked_python": len(python_paths), "runtime_modules": len(runtime),
                   "runtime_by_package": dict(sorted(Counter(
                       ".".join(name.split(".")[:2]) if name.startswith("age_runtime.") else name.split(".")[0]
                       for name in runtime).items())),
                   "seed_reachability": {track: len(nodes) for track, nodes in reach.items()},
                   "runtime_cycle_groups": len(cycles), "errors": len(errors)},
        "seeds": SEEDS,
        "missing_seeds": [seed for seeds in SEEDS.values() for seed in seeds if seed not in graph],
        "runtime": rows,
        "runtime_edges": {key: sorted(value) for key, value in sorted(graph.items())},
        "runtime_cycle_groups": cycles,
        "python_inventory": inventory,
        "nonpython_references": nonpython,
        "errors": errors,
        "limitations": [
            "Static AST includes conditional and deferred imports; cycles are not proof of an import-time failure.",
            "Computed imports, alias calls, namespace/package semantics, arbitrary Python strings and filesystem paths require review.",
            "Seed reachability is a lower-bound candidate inventory, not an ownership decision or proof of exclusivity.",
            "Text references may be historical, false positives, or incomplete; external consumers are not observable.",
        ],
    }


def self_test():
    modules = {"age_runtime": "age_runtime/__init__.py",
               "age_runtime.core": "age_runtime/core/__init__.py",
               "age_runtime.core.a": "age_runtime/core/a.py",
               "age_runtime.core.b": "age_runtime/core/b.py",
               "narrative": "narrative/__init__.py"}
    source = """from . import b
from age_runtime.core.b import thing
def lazy():
    from age_runtime import core
    importlib.import_module("age_runtime.core.b")
    importlib.import_module(name)
    return Path(__file__)
"""
    report = scan_python("age_runtime/core/a.py", source, modules)
    assert any(x["target"] == "age_runtime.core.b" and x["kind"] == "from_submodule" for x in report["imports"])
    assert any(x["target"] == "age_runtime.core.b" and x["kind"] == "literal_dynamic" and x["scope"] == "deferred" for x in report["imports"])
    assert any(x["kind"] == "__file__" for x in report["review_markers"])
    assert any(x["kind"] == "importlib.import_module" and not x["literal_first_arg"] for x in report["review_markers"])
    assert not report["unresolved_internal"]
    missing = scan_python("age_runtime/core/a.py", "import age_runtime.missing", modules)
    assert missing["unresolved_internal"][0]["name"] == "age_runtime.missing"
    graph = {"a": {"b"}, "b": {"a", "c"}, "c": set(), "d": {"c"}}
    assert components(graph) == [["a", "b"], ["c"], ["d"]]
    assert reachable(graph, ["a"]) == {"a", "b", "c"}
    assert excluded("private/example.py") and excluded("tools/simwar/secret.py")
    assert category("narrative/tests/cases_a.py") == "test"
    print("R5a static dependency audit self-test passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    if args.output:
        report = audit(args.root.resolve())
        args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(report["counts"], sort_keys=True))
        # Historical/evidence parse failures are reported but not live blockers.
        active_errors = [e for e in report["errors"] if e["category"] != "reference_or_evidence"]
        if active_errors or report["missing_seeds"]:
            raise SystemExit("Active scan errors or missing runtime seeds; inspect audit artifact")
    elif not args.self_test:
        parser.error("provide --output or --self-test")


if __name__ == "__main__":
    main()

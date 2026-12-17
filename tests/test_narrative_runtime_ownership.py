"""Runtime location, identity and source-provenance compatibility."""
import csv
import hashlib
import importlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "narrative" / "runtime"


class NarrativeRuntimeOwnershipTests(unittest.TestCase):
    def test_all_legacy_submodules_alias_canonical_modules(self):
        # The move map identifies historical aliases, not every future runtime module.
        with (ROOT / "docs/migration/r5c1-runtime-moves.tsv").open() as stream:
            names = sorted(Path(row["new_path"]).stem for row in csv.DictReader(stream, delimiter="\t")
                           if row["new_path"].endswith(".py") and
                           Path(row["new_path"]).stem != "__init__")
        self.assertEqual(len(names), 103)  # pinned historical map, not runtime size
        self.assertEqual(len(set(names)), len(names))
        code = """import importlib, sys
names = sys.argv[2:]
for name in names:
    old = ('age_runtime.interfaces.' if name == 'crucible_local' else 'age_runtime.mythos.') + name
    new = 'narrative.runtime.' + name
    first, second = (old, new) if sys.argv[1] == 'old' else (new, old)
    a = importlib.import_module(first)
    b = importlib.import_module(second)
    assert a is b, (old, new)
    assert a.__name__ == new, a.__name__
    assert sys.modules[old] is sys.modules[new]
"""
        for order in ("old", "new"):
            subprocess.run([sys.executable, "-c", code, order, *names], cwd=ROOT, check=True)

    def test_entry_points_match(self):
        outputs = [subprocess.check_output([sys.executable, *args, "list"], cwd=ROOT)
                   for args in (("game.py",), ("-m", "age_runtime.mythos.game"),
                                ("-m", "narrative.runtime.game"))]
        self.assertTrue(all(value == outputs[0] for value in outputs))
        for module in ("age_runtime.mythos.admission", "narrative.runtime.admission"):
            subprocess.run([sys.executable, "-m", module, "--help"], cwd=ROOT,
                           stdout=subprocess.DEVNULL, check=True)

    def test_source_fingerprint_includes_canonical_runtime_and_compatibility(self):
        from narrative.runtime import admission
        shared = ROOT / "age_runtime"
        manifest = {p.relative_to(shared).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in shared.rglob("*.py") if p.is_file()}
        manifest.update({p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                         for runtime in (RUNTIME, ROOT / "strategic" / "runtime")
                         for p in runtime.rglob("*.py") if p.is_file()})
        self.assertIn("narrative/runtime/mythos.py", manifest)
        self.assertIn("mythos/mythos.py", manifest)
        self.assertIn("strategic/runtime/runner.py", manifest)
        self.assertEqual(admission.engine_source(), hashlib.sha256(admission.canonical(manifest)).hexdigest())

    def test_canonical_entry_import_isolation(self):
        code = """import sys
from narrative.runtime import game, crucible_local
assert not any(m.startswith('age_runtime.mythos') for m in sys.modules)
assert 'age_runtime.interfaces.crucible_local' not in sys.modules
assert not any(m in sys.modules for m in ('age_runtime.core.runner', 'age_runtime.core.campaign',
    'age_runtime.core.private_play', 'age_runtime.core.player_requests', 'age_runtime.interfaces.local_model'))
"""
        subprocess.run([sys.executable, "-c", code], cwd=ROOT, check=True)

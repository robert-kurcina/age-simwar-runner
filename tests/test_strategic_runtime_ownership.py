"""Strategic implementation ownership and compatibility contracts."""
import csv
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / "docs/migration/r5c2-runtime-moves.tsv"


class StrategicRuntimeOwnershipTests(unittest.TestCase):
    def test_all_legacy_modules_alias_canonical_modules(self):
        code = """import csv, importlib, sys
from pathlib import Path
rows = list(csv.DictReader(Path(sys.argv[1]).open(), delimiter='\\t'))
assert len(rows) == 65
for row in rows:
    old, new = (row[k][:-3].replace('/', '.') for k in ('old_path', 'new_path'))
    first, second = (old, new) if sys.argv[2] == 'old' else (new, old)
    a, b = importlib.import_module(first), importlib.import_module(second)
    assert a is b and a.__name__ == new, (old, new)
    assert sys.modules[old] is sys.modules[new]
"""
        for order in ("old", "new"):
            subprocess.run([sys.executable, "-c", code, str(MAP), order], cwd=ROOT, check=True)

    def test_cli_help_parity(self):
        with MAP.open() as stream:
            rows = list(csv.DictReader(stream, delimiter="\t"))
        cli = [row for row in rows if row["cli"] == "true"]
        self.assertEqual(len(cli), 22)
        for row in cli:
            with self.subTest(path=row["old_path"]):
                outputs = [subprocess.run([sys.executable, "-m", row[k][:-3].replace("/", "."), "--help"],
                                          cwd=ROOT, capture_output=True, check=True).stdout
                           for k in ("old_path", "new_path")]
                # Same basename and parser implementation; help is unchanged.
                self.assertEqual(*outputs)

    def test_canonical_import_isolation(self):
        code = """import sys
from strategic.runtime import runner, private_play, play, great_war, local_model
from pathlib import Path
import csv
with Path(sys.argv[1]).open() as stream:
    old = {row['old_path'][:-3].replace('/', '.') for row in csv.DictReader(stream, delimiter='\\t')}
assert not old.intersection(sys.modules), old.intersection(sys.modules)
assert not any(m.startswith(('narrative.runtime', 'age_runtime.mythos')) for m in sys.modules)
"""
        subprocess.run([sys.executable, "-c", code, str(MAP)], cwd=ROOT, check=True)

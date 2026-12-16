"""Shared persistence contract; preserve the legacy runner and Mythos formats."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from age_runtime.core import persistence, runner
from age_runtime.mythos import mythos


class PersistenceTests(unittest.TestCase):
    def test_legacy_exports_and_distinct_digest_contracts(self):
        import runner as legacy
        self.assertIs(legacy, runner)
        self.assertIs(runner.save, persistence.save)
        self.assertIs(runner.digest, persistence.digest)
        value = {"z": [1, None], "a": "\u00e9"}
        canonical = b'{"a": "\\u00e9", "z": [1, null]}'
        compact = b'{"a":"\\u00e9","z":[1,null]}'
        self.assertEqual(persistence.digest(value), hashlib.sha256(canonical).hexdigest())
        self.assertEqual(mythos.digest(value), hashlib.sha256(compact).hexdigest())
        self.assertNotEqual(persistence.digest(value), mythos.digest(value))
        with self.assertRaises(ValueError):
            persistence.digest(float("nan"))
        self.assertEqual(mythos.digest(float("nan")), hashlib.sha256(b"NaN").hexdigest())

    def test_write_bytes_overwrite_and_nested_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nested" / "checkpoint.json"
            persistence.save(path, {"z": 1, "a": "\u00e9"})
            self.assertEqual(path.read_bytes(), b'{\n  "z": 1,\n  "a": "\\u00e9"\n}')
            persistence.save(str(path), {"done": True})
            self.assertEqual(json.loads(path.read_bytes()), {"done": True})
            self.assertEqual(list(path.parent.iterdir()), [path])

    def test_invalid_json_preserves_existing_checkpoint(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "checkpoint.json"
            persistence.save(path, {"old": 1})
            before = path.read_bytes()
            for value, error in ((float("inf"), ValueError), (object(), TypeError)):
                with self.subTest(error=error), self.assertRaises(error):
                    persistence.save(path, {"bad": value})
                self.assertEqual(path.read_bytes(), before)
                self.assertEqual(list(path.parent.iterdir()), [path])

    def test_failed_replace_cleans_temporary_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "checkpoint.json"
            persistence.save(path, {"old": 1})
            before = path.read_bytes()
            with patch.object(persistence.os, "replace", side_effect=OSError("fixture")):
                with self.assertRaises(OSError):
                    persistence.save(path, {"new": 2})
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(list(path.parent.iterdir()), [path])

    def test_import_isolation(self):
        subprocess.run([sys.executable, "-c", "import sys; "
                        "from age_runtime.core.persistence import digest, save; "
                        "assert 'age_runtime.core.runner' not in sys.modules; "
                        "assert not any(m.startswith('age_runtime.mythos') for m in sys.modules)"],
                       check=True, cwd=Path(__file__).resolve().parents[1])

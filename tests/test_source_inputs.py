"""Shared pinned-source seam and legacy compiler compatibility."""
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

from age_runtime.core import source_compiler, source_inputs


class SourceInputsTests(unittest.TestCase):
    def test_legacy_exports(self):
        import source_compiler as legacy
        self.assertIs(legacy, source_compiler)
        for name in ("CLASSIFICATIONS", "unique_pairs", "parse_json", "git",
                     "read_pinned_source", "resolve_reference", "resolve_evidence", "checked_date"):
            self.assertIs(getattr(source_compiler, name), getattr(source_inputs, name))

    def test_strict_json_behavior(self):
        self.assertEqual(source_inputs.parse_json(b'{"x": [1, null]}'), {"x": [1, None]})
        with self.assertRaisesRegex(ValueError, "ambiguous duplicate JSON key: x"):
            source_inputs.parse_json(b'{"outer": {"x": 1, "x": 2}}')

    def test_connector_bytes_and_provenance(self):
        raw = b'{"entities":{"e":{"fields":{"f":{"value":2,"effective_date":"2003-04-01","classification":"canonical"}}}}}'
        revision = "a" * 40
        record = {"revision": revision, "path": "facts.json",
                  "blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\x00" + raw).hexdigest(),
                  "content_base64": base64.b64encode(raw).decode("ascii")}
        owners = {"fixture": {"kind": "connector-export-v1", "files": [record]}}
        ref = {"owner": "fixture", "revision": revision, "path": "facts.json", "entity": "e",
               "field": "f", "effective_date": "2003-04-01", "classification": "canonical"}
        self.assertEqual(source_inputs.read_pinned_source(owners, "fixture", revision, "facts.json"), raw)
        self.assertEqual(source_inputs.resolve_reference(ref, owners, source_inputs.checked_date("2003-04-01")),
                         (2, {**ref, "content_sha256": hashlib.sha256(raw).hexdigest(), "value": 2}))
        record["blob_sha"] = "0" * 40
        with self.assertRaisesRegex(ValueError, "connector source blob mismatch"):
            source_inputs.read_pinned_source(owners, "fixture", revision, "facts.json")

    def test_shared_import_isolation(self):
        subprocess.run([sys.executable, "-c", "import sys; "
                        "from age_runtime.core import source_inputs, participants, configuration_evidence, setting_intelligence; "
                        "assert 'age_runtime.core.runner' not in sys.modules; "
                        "assert 'age_runtime.core.source_compiler' not in sys.modules; "
                        "assert not any(m.startswith('age_runtime.mythos') for m in sys.modules)"],
                       check=True, cwd=Path(__file__).resolve().parents[1])

"""Bounded local admission, pinned source and legacy catalog compatibility."""
import copy
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from age_runtime.mythos import admission, mythos


class AdmissionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        env = patch.dict(os.environ, {"AGE_ADMITTED_SCENARIOS": str(self.root / "admitted")})
        env.start()
        self.addCleanup(env.stop)
        self.candidate = {"version": 1, "base": "boothbay-integrated",
                          "opening": "A different opening account of the harbor."}

    def test_admitted_source_independent_of_catalog_and_atomic_commit(self):
        sid = admission.admit(self.candidate)
        self.assertEqual(admission.admit(self.candidate), sid)
        path = self.root / "session.json"
        with patch.object(mythos, "_load_catalog", side_effect=AssertionError("catalog drift")):
            public = mythos.start(sid, path, 42)
            state = mythos.read(path)
            self.assertEqual(mythos.load(sid)[1]["opening"], self.candidate["opening"])
            mythos.verify(state)
            self.assertEqual(mythos.inspect(path)["revision"], public["revision"])
            action = next(a["id"] for a in public["choices"] if a["id"].startswith("move:"))
            result = mythos.act(path, action, public["revision"])
            before = path.read_bytes()
            with self.assertRaisesRegex(ValueError, "stale"):
                mythos.act(path, action, public["revision"])
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(mythos.inspect(path)["revision"], result["revision"])
            mythos.verify(mythos.read(path))

    def test_missing_tampered_and_unapproved_reject(self):
        candidate = dict(self.candidate, rules={"resolution": "other"})
        with self.assertRaises(ValueError):
            admission.admit(candidate)
        with self.assertRaises(ValueError):
            admission.admit(dict(self.candidate, base="../../outside"))
        with self.assertRaises(ValueError):
            mythos.initial("admitted:" + "0"*64, 42)
        sid = admission.admit(self.candidate)
        path = self.root / "session.json"
        public = mythos.start(sid, path, 42)
        before = path.read_bytes()
        source = admission.path_for(sid)
        package = json.loads(source.read_text())
        package["rules"]["opening"] = "Changed"
        source.write_text(json.dumps(package))
        with self.assertRaises(ValueError):
            mythos.inspect(path)
        with self.assertRaises(ValueError):
            mythos.act(path, "depart", public["revision"])
        self.assertEqual(path.read_bytes(), before)
        source.unlink()
        with self.assertRaises(ValueError):
            mythos.inspect(path)

    def test_source_binding_isolation_and_legacy(self):
        sid = admission.admit(self.candidate)
        with admission.bind(sid):
            story, rules = admission.load(sid)
            rules["opening"] = "private working copy"
            self.assertEqual(admission.load(sid)[1]["opening"], self.candidate["opening"])
            admission.path_for(sid).unlink()
            self.assertEqual(admission.load(sid)[1]["opening"], self.candidate["opening"])
        with self.assertRaises(ValueError):
            admission.load(sid)
        legacy = mythos.initial("boothbay-integrated", 42)
        mythos.verify(legacy)

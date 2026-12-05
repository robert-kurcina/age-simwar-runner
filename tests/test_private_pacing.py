"""Private duration qualification with an isolated verified-snapshot fixture."""
import copy
import sqlite3
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

from age_runtime.mythos import private_pacing as pacing, mythos


class PrivatePacingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        contexts = ExitStack()
        self.addCleanup(contexts.close)
        self.checkpoint = Path(self.tmp.name) / "session.json"
        self.db = Path(self.tmp.name) / "duration.sqlite"
        self.state = {"scenario": "the-unflooded-dxd-private-pacing", "source": "source", "seed": 7,
                      "pacing": {"private": True, "spotlights": []}, "ending": None,
                      "history": [], "dxd": {"memory_edits": []}}
        contexts.enter_context(patch.object(pacing.native, "_snapshot", side_effect=self.snapshot))

    def snapshot(self, _path):
        state = copy.deepcopy(self.state)
        return state, {}, mythos.digest(state)

    def configure(self, target=None):
        pacing.provision(self.checkpoint, self.db, target=target)

    def status(self):
        return pacing.completion_status(self.checkpoint, self.db)

    def advance(self, count, status="completed"):
        for i in range(count):
            self.state["pacing"]["spotlights"].append({"status": status})
            self.state["history"].append({"spotlight": status})

    def test_finite_boundaries_and_read_only(self):
        self.configure(24)
        original = self.db.read_bytes()
        self.assertEqual(self.status(), pacing.NO)
        self.advance(17)
        self.advance(4, "abandoned")
        self.assertEqual(self.status(), pacing.NO)
        self.advance(1)
        self.assertEqual(self.status(), pacing.ALMOST)
        self.advance(5)
        self.assertEqual(self.status(), pacing.ALMOST)
        self.advance(1)
        self.assertEqual(self.status(), pacing.YES)
        self.advance(4)
        self.assertEqual(self.status(), pacing.YES)
        self.assertIsNone(self.state["ending"])
        self.assertEqual(self.db.read_bytes(), original)

    def test_open_ended_and_host_cue(self):
        self.configure()
        self.advance(120)
        self.assertEqual(self.status(), pacing.NO)
        pacing.set_finale_cue(self.checkpoint, self.db, "almost")
        self.assertEqual(self.status(), pacing.ALMOST)
        self.advance(2)
        self.assertEqual(self.status(), pacing.ALMOST)
        pacing.set_finale_cue(self.checkpoint, self.db, "no")
        self.assertEqual(self.status(), pacing.NO)
        pacing.set_finale_cue(self.checkpoint, self.db, "yes")
        self.assertEqual(self.status(), pacing.YES)
        self.assertIsNone(self.state["ending"])

    def test_terminal_overrides_advisory_horizon(self):
        self.configure(100)
        self.state["ending"] = {"reason": "voluntary_departure"}
        self.assertEqual(self.status(), pacing.YES)

    def test_invalid_target_legacy_and_exclusive_creation(self):
        for value in (False, 0, -1, 2.5, "24", 2**63):
            with self.assertRaises(ValueError):
                self.configure(value)
            self.assertFalse(self.db.exists())
        self.state["pacing"] = {"target": 12, "spotlights": []}
        with self.assertRaises(ValueError):
            self.configure(12)
        self.state["pacing"] = {"private": True, "spotlights": []}
        self.configure(12)
        with self.assertRaises(FileExistsError):
            self.configure(24)
        with self.assertRaises(ValueError):
            pacing.set_finale_cue(self.checkpoint, self.db, "yes")

    def test_missing_or_wrong_session(self):
        with self.assertRaises(sqlite3.OperationalError):
            self.status()
        self.assertFalse(self.db.exists())
        self.configure(12)
        with self.assertRaises(ValueError):
            pacing.completion_status(self.checkpoint.with_name("other.json"), self.db)
        self.state["source"] = "changed"
        with self.assertRaises(ValueError):
            self.status()

    def test_prefix_binding_and_matching_restore(self):
        self.advance(1)
        self.configure()
        self.advance(2)
        pacing.set_finale_cue(self.checkpoint, self.db, "almost")
        saved = copy.deepcopy(self.state)
        backup = self.db.with_name("backup.sqlite")
        with sqlite3.connect(self.db) as source, sqlite3.connect(backup) as destination:
            source.backup(destination)
        self.state["history"][1] = {"different": True}
        with self.assertRaises(ValueError):
            self.status()
        self.state = saved
        backup.replace(self.db)
        self.assertEqual(self.status(), pacing.ALMOST)
        self.state["history"][0] = {"different": True}
        with self.assertRaises(ValueError):
            self.status()

    def test_memory_edit_prefix(self):
        self.state["dxd"]["memory_edits"] = [{"memory": "original"}]
        self.configure(12)
        self.state["dxd"]["memory_edits"][0]["memory"] = "different"
        with self.assertRaises(ValueError):
            self.status()


if __name__ == "__main__":
    unittest.main()

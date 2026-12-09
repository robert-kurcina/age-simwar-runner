"""Trusted host scope, reset, revision journal and paired fork probes."""
import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import mythos, role_history


class RoleHistoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.cp = self.root / "native.json"
        self.db = self.root / "role.sqlite"
        mythos.start("boothbay-expanded", self.cp, 17)
        self.host = role_history.RoleHistory(self.cp, self.db)
        self.host.create()

    def send(self, role, exchange, visible, response):
        p = self.host.prepare(role, exchange, visible)
        self.host.accept(role, exchange, mythos.digest(p), response)
        return p

    def operation(self, name="canary"):
        return {"details": [{"id": "inc:" + name, "kind": "object", "label": name,
                             "description": name, "basis": "Synthetic probe"}]}

    def test_reset_scope_and_exact_retry(self):
        before = self.cp.read_bytes()
        gm = self.send("gm", "one", {"secret": "GM-CANARY"}, {"proposal": "GM-OUTPUT"})
        p = self.host.prepare("player", "one", {"tn": 13, "stakes": "window closes"})
        self.assertNotIn("GM-CANARY", str(p))
        self.assertNotIn("GM-OUTPUT", str(p))
        self.assertEqual(p["history"], [])
        self.host = role_history.RoleHistory(self.cp, self.db)
        self.assertEqual(p, self.host.prepare("player", "one", p["visible"]))
        with self.assertRaises(ValueError):
            self.host.prepare("player", "one", {"tn": 7})
        with self.assertRaises(ValueError):
            self.host.prepare("gm", "two", {})
        with self.assertRaises(ValueError):
            self.host.accept("player", "one", mythos.digest(gm), {})
        choice = {"choice": "PLAYER-PRIVATE", "roll": True}
        for _ in range(2):
            self.host.accept("player", "one", mythos.digest(p), choice)
        with self.assertRaises(ValueError):
            self.host.accept("player", "one", mythos.digest(p), {})
        g = self.send("gm", "two", {"intent": "accepted"}, {})
        self.assertNotIn("PLAYER-PRIVATE", str(g))
        self.assertIn("GM-OUTPUT", str(g["history"]))
        q = self.send("player", "two", {"fiction": "visible result"}, {})
        self.assertEqual(q["history"][0]["response"], choice)
        self.assertEqual(self.cp.read_bytes(), before)

    def test_native_interruption_and_pair_fork(self):
        self.send("player", "one", {"tn": 13}, {"roll": True})
        before = mythos.digest(mythos.read(self.cp))
        req = self.operation()
        self.host.stage_native({"establish": req})
        self.assertEqual(self.host.reconcile(), "pending")
        with self.assertRaises(ValueError):
            self.host.prepare("gm", "next", {})
        mythos.establish(self.cp, req, before)
        self.host = role_history.RoleHistory(self.cp, self.db)
        self.assertEqual(self.host.reconcile(), "committed")
        self.assertEqual(self.host.reconcile(), "settled")
        with self.assertRaises(ValueError):
            self.host.prepare("player", "one", {"tn": 13})
        pair = self.root / "pair"
        self.host.backup(pair)
        branch = role_history.RoleHistory(self.root / "fork.json", self.root / "fork.sqlite")
        branch.fork(pair)
        p = branch.prepare("player", "fork", {})
        self.assertEqual(len(p["history"]), 1)
        branch.accept("player", "fork", mythos.digest(p), {"private": "FORK-CANARY"})
        self.assertNotIn("FORK-CANARY", str(self.host.prepare("player", "original", {})))
        with self.assertRaises(ValueError):
            role_history.RoleHistory(branch.checkpoint, self.db).reconcile()
        mythos.verify(mythos.read(branch.checkpoint))

    def test_abort_and_unexpected_native_change(self):
        req = self.operation()
        self.host.stage_native({"establish": req})
        self.assertEqual(self.host.reconcile(abort=True), "aborted")
        self.host.stage_native({"establish": req})
        mythos.establish(self.cp, self.operation("different"), mythos.digest(mythos.read(self.cp)))
        with self.assertRaisesRegex(ValueError, "unexpected native transition"):
            self.host.reconcile()
        with self.assertRaises(ValueError):
            self.host.prepare("player", "new", {})

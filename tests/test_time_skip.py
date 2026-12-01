"""Bounded orchestration preserves native constituent action semantics."""
import copy
import tempfile
import unittest
from pathlib import Path

from age_runtime.core import dxd_hitpoints
from age_runtime.mythos import mythos


class TimeSkipTests(unittest.TestCase):
    def request(self, mode="waiting", minutes=30):
        return {"mode": mode, "minutes": minutes, "accepted_wait": mode == "waiting"}

    def test_wait_equivalence_and_replay(self):
        original = mythos.initial("boothbay-integrated", 42)
        saved = copy.deepcopy(original)
        result, report = mythos.time_skip_step(original, self.request())
        self.assertEqual(original, saved)
        self.assertGreater(report["operations"], 0)
        self.assertLessEqual(report["elapsed_seconds"], 1800)
        manual = original
        for action in result["history"][len(original["history"]):]:
            self.assertTrue(action.startswith("wait:"))
            manual = mythos.step(manual, action)
        self.assertEqual(result, manual)
        mythos.verify(result)

    def test_invalid_requests_and_atomic_checkpoint(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "session.json"
            public = mythos.start("boothbay-integrated", path, 42)
            before = path.read_bytes()
            for request in (self.request(minutes=1), self.request(minutes=721),
                            dict(self.request(), accepted_wait=False), self.request("sleep"),
                            self.request("incapacitated")):
                with self.assertRaises(ValueError):
                    mythos.time_skip(path, request, public["revision"])
                self.assertEqual(path.read_bytes(), before)
            with self.assertRaisesRegex(ValueError, "stale"):
                mythos.time_skip(path, self.request(), "invalid")
            self.assertEqual(path.read_bytes(), before)
            result = mythos.time_skip(path, self.request(), public["revision"])
            report = result.pop("time_skip")
            self.assertEqual(result, mythos.inspect(path))
            self.assertGreater(report["elapsed_seconds"], 0)

    def test_incapacitated_native_awakening(self):
        state = mythos.initial("boothbay", 42)
        pc = state["dxd"]
        dxd_hitpoints.subdue(pc, pc["hitpoints"]["capacity"])
        original = copy.deepcopy(state)
        result, report = mythos.time_skip_step(state, self.request("incapacitated", 60))
        self.assertEqual(state, original)
        self.assertFalse(dxd_hitpoints.incapacitated(result["dxd"]))
        self.assertLess(report["elapsed_seconds"], 3600)
        self.assertEqual(result, mythos.step(state, "await_assistance"))

    def test_pending_and_terminal_rejected(self):
        state = mythos.initial("boothbay-integrated", 42)
        pending = copy.deepcopy(state)
        pending["pending_morale"] = {"fixture": True}
        with self.assertRaises(ValueError):
            mythos.time_skip_step(pending, self.request())
        terminal = copy.deepcopy(state)
        terminal["ending"] = {"reason": "fixture"}
        with self.assertRaises(ValueError):
            mythos.time_skip_step(terminal, self.request())

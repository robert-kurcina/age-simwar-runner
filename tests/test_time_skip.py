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


class AbstractElapsedTests(unittest.TestCase):
    def request(self, minutes=1):
        return {"kind": "abstract_elapsed", "minutes": minutes,
                "basis": "Accepted quiet interval", "accepted": True}

    def test_single_transition_and_replay(self):
        state = mythos.initial("boothbay-integrated", 42)
        before = copy.deepcopy(state)
        result = mythos.narrative_step(state, self.request())
        self.assertEqual(state, before)
        self.assertEqual(result["location"], state["location"])
        self.assertEqual(result["turn"], state["turn"] + 1)
        self.assertEqual(result["last_result"]["elapsed_seconds"], 60)
        self.assertEqual(result["history"], state["history"] + [
            {"narrative": self.request()}])
        self.assertEqual(result["dxd"]["tests"], state["dxd"]["tests"])
        self.assertEqual(result["resources"], state["resources"])
        self.assertNotIn("abstract_elapsed_authority", mythos.view(result))
        mythos.verify(result)

    def test_interrupting_dated_event_at_native_boundary(self):
        from datetime import datetime, timedelta
        state = mythos.initial("boothbay-integrated", 42)
        _, rules = mythos.load("boothbay-integrated")
        rules = copy.deepcopy(rules)
        at = (datetime.fromisoformat(state["time"]) +
              timedelta(minutes=2)).isoformat()
        rules["events"] = list(rules.get("events", [])) + [{
            "id": "test_abstract_elapsed_interrupt", "at": at,
            "interrupt_activity": True, "observation": "A visitor calls."}]
        mythos._abstract_elapsed(state, rules, self.request(10))
        self.assertEqual(state["time"], at)
        self.assertEqual(state["last_result"]["elapsed_seconds"], 120)
        self.assertEqual(state["last_result"]["interrupted"], "event")
        self.assertIn("A visitor calls.", state["observations"])

    def test_rejection_and_atomic_checkpoint(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "session.json"
            public = mythos.start("boothbay-integrated", path, 42)
            before = path.read_bytes()
            for request in (self.request(0), self.request(721),
                            dict(self.request(), accepted=False),
                            dict(self.request(), basis=""),
                            dict(self.request(), extra=True)):
                with self.assertRaises(ValueError):
                    mythos.narrative(path, request, public["revision"])
                self.assertEqual(path.read_bytes(), before)
            with self.assertRaisesRegex(ValueError, "stale"):
                mythos.narrative(path, self.request(), "invalid")
            self.assertEqual(path.read_bytes(), before)
            result = mythos.narrative(path, self.request(), public["revision"])
            self.assertEqual(result, mythos.inspect(path))

    def test_active_spotlight_and_terminal_rejected(self):
        state = mythos.initial("boothbay-integrated", 42)
        active = mythos.narrative_step(state, {
            "kind": "open", "id": "test", "label": "Pending decision"})
        with self.assertRaises(ValueError):
            mythos.narrative_step(active, self.request())
        terminal = mythos.step(state, "depart")
        with self.assertRaises(ValueError):
            mythos.narrative_step(terminal, self.request())


class RoutineLivingTests(unittest.TestCase):
    def request(self, *steps):
        return {"basis": "Accepted ordinary town routine with food and water available",
                "accepted": True, "provisioned": True, "steps": list(steps)}

    def test_town_itinerary_native_cost_and_replay(self):
        state = mythos.initial("boothbay-integrated", 42)
        before = copy.deepcopy(state)
        result, report = mythos.routine_living_step(state, self.request(
            {"kind": "move", "destination": "Harbor Diner"},
            {"kind": "meal"}, {"kind": "elapsed", "minutes": 60},
            {"kind": "move", "destination": "Sailor's Rest Boarding House"},
            {"kind": "rest"}, {"kind": "sleep"}))
        self.assertEqual(state, before)
        self.assertEqual(report["executed_steps"], 6)
        self.assertEqual(result["location"], "Sailor's Rest Boarding House")
        self.assertEqual(report["resource_changes"], {"cash_cents": -375})
        self.assertEqual(result["dxd"]["activity"]["status"], "awake")
        self.assertEqual(result["dxd"]["tests"], state["dxd"]["tests"])
        self.assertEqual(result["pacing"]["spotlights"], state["pacing"]["spotlights"])
        mythos.verify(result)

    def test_deprivation_invalid_and_nonlocal_atomic(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "session.json"
            public = mythos.start("boothbay-integrated", path, 42)
            before = path.read_bytes()
            valid = self.request({"kind": "elapsed", "minutes": 1})
            for request in (dict(valid, provisioned=False), dict(valid, accepted=False),
                            self.request({"kind": "move", "destination": "Creek Inlet South"}),
                            self.request({"kind": "meal"}),
                            self.request({"kind": "elapsed", "minutes": 1}, {"kind": "depart"})):
                with self.assertRaises(ValueError):
                    mythos.routine_living(path, request, public["revision"])
                self.assertEqual(path.read_bytes(), before)
            with self.assertRaisesRegex(ValueError, "stale"):
                mythos.routine_living(path, valid, "invalid")
            self.assertEqual(path.read_bytes(), before)
            response = mythos.routine_living(path, valid, public["revision"])
            response.pop("routine_living")
            self.assertEqual(response, mythos.inspect(path))

    def test_partial_itinerary_does_not_invent_service(self):
        state = mythos.initial("boothbay-integrated", 42)
        result, report = mythos.routine_living_step(state, self.request(
            {"kind": "elapsed", "minutes": 1}, {"kind": "meal"}))
        self.assertEqual(report["executed_steps"], 1)
        self.assertEqual(report["stop"], "local_service_required")
        self.assertEqual(result["resources"], state["resources"])
        mythos.verify(result)

    def test_active_spotlight_and_pending_decision(self):
        state = mythos.initial("boothbay-integrated", 42)
        active = mythos.narrative_step(state, {
            "kind": "open", "id": "test", "label": "Unresolved decision"})
        request = self.request({"kind": "elapsed", "minutes": 1})
        with self.assertRaises(ValueError):
            mythos.routine_living_step(active, request)
        state["pending_morale"] = {"fixture": True}
        with self.assertRaises(ValueError):
            mythos.routine_living_step(state, request)

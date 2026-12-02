import copy
import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import mythos, punctuated_time


SID = "boothbay-integrated-s36"


def request(minutes=95):
    return {"kind": "punctuate", "minutes": minutes, "basis": "Ordinary quiet interval."}


class PunctuatedTimeTests(unittest.TestCase):
    def test_one_transition_without_menu_waits(self):
        state = mythos.initial(SID, 27)
        result = mythos.narrative_step(state, request())
        self.assertEqual(result["time"], "1927-10-13T09:35:00")
        self.assertEqual(result["turn"], state["turn"])
        self.assertEqual(result["history"], state["history"] + [{"narrative": request()}])
        self.assertEqual(result["pacing"], state["pacing"])
        self.assertEqual(result["punctuated_intervals"][0]["elapsed_seconds"], 5700)
        self.assertEqual(result["punctuated_intervals"][0]["stop"], "duration_reached")
        self.assertNotIn("punctuated_intervals", state)
        mythos.verify(result)

    def test_actual_dated_development_not_menu_boundary(self):
        state = mythos.initial(SID, 27)
        result = mythos.narrative_step(state, request(200))
        self.assertEqual(result["time"], "1927-10-13T11:20:00")
        self.assertIn("fouled_landing", result["flags"])
        self.assertEqual(result["punctuated_intervals"][0]["elapsed_seconds"], 12000)
        mythos.verify(result)

    def test_explicit_event_interruption(self):
        state = mythos.initial(SID, 27)
        _, rules = mythos.load(SID)
        rules = copy.deepcopy(rules)
        rules["events"].append({"id": "test_interruption", "at": "1927-10-13T08:37:00",
                                "observation": "An urgent summons arrives.",
                                "locations": [state["location"]], "interrupt_activity": True})
        punctuated_time.execute(state, rules, request(95), mythos.activity_segment, mythos.ending_projection)
        self.assertEqual(state["time"], "1927-10-13T08:37:00")
        self.assertEqual(state["punctuated_intervals"][0]["stop"], "event")
        self.assertIn("An urgent summons arrives.", state["observations"])

    def test_checkpoint_and_private_basis(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "session.json"
            view = mythos.start(SID, path, 27)
            before = path.read_bytes()
            for invalid in (request(0), request(1441), request(True), dict(request(), basis="")):
                with self.assertRaises(ValueError):
                    mythos.narrative(path, invalid, view["revision"])
                self.assertEqual(path.read_bytes(), before)
            with self.assertRaises(ValueError):
                mythos.narrative(path, request(), "stale")
            self.assertEqual(path.read_bytes(), before)
            view = mythos.narrative(path, request(), view["revision"])
            self.assertNotIn("basis", view["punctuated_intervals"][0])
            self.assertEqual(mythos.inspect(path), view)
            context = mythos.inspect_gm(path, compact=True)
            self.assertEqual(context["referee"]["punctuated_intervals"][0]["basis"], request()["basis"])

    def test_open_spotlight_pending_and_terminal_rejected(self):
        state = mythos.initial(SID, 27)
        active = mythos.narrative_step(state, {"kind": "open", "id": "focus", "label": "Inquiry"})
        with self.assertRaises(ValueError):
            mythos.narrative_step(active, request())
        for key, value in (("pending_morale", {"fixture": True}), ("ending", {"reason": "fixture"})):
            altered = copy.deepcopy(state)
            altered[key] = value
            with self.assertRaises(ValueError):
                mythos.narrative_step(altered, request())

    def test_hard_horizon_and_native_sleep_remain_binding(self):
        state = mythos.initial(SID, 27)
        _, rules = mythos.load(SID)
        rules = copy.deepcopy(rules)
        rules["end"] = "1927-10-13T08:47:00"
        punctuated_time.execute(state, rules, request(95), mythos.activity_segment, mythos.ending_projection)
        self.assertEqual(state["time"], rules["end"])
        self.assertEqual(state["ending"]["reason"], "limit")
        state = mythos.initial(SID, 27)
        result = mythos.narrative_step(state, request(1440))
        self.assertLessEqual(result["punctuated_intervals"][0]["elapsed_seconds"], 86400)
        mythos.verify(result)

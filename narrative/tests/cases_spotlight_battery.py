import copy
import unittest

from age_runtime.mythos import mythos, pacing


PROFILES = (
    ("boothbay-integrated", 12),
    ("boothbay-integrated", 24),
    ("boothbay-integrated", 36),
    ("ram-island-revised", 24),
    ("castine-revised", 24),
    ("last-dry-road", 24),
    ("last-dry-road-relief", 24),
    ("seal-beneath-city", 24),
)


class SpotlightBatteryTests(unittest.TestCase):
    def test_profiles_change_only_budget(self):
        for base, target in PROFILES:
            with self.subTest(base=base, target=target):
                sid = f"{base}-s{target}"
                story, rules = mythos.load(base)
                expected = copy.deepcopy(rules)
                expected["pacing"]["target_spotlights"] = target
                self.assertEqual(mythos.load(sid), (story, expected))
                state = mythos.initial(sid, 42)
                self.assertEqual(state["pacing"]["target"], target)
                mythos.verify(state)

    def test_target_is_advisory_and_legacy_is_unchanged(self):
        self.assertEqual(pacing.RECOMMENDED_BUDGETS, (12, 24, 36))
        self.assertEqual(pacing.DEFAULT_BUDGET, 24)
        base = mythos.initial("boothbay-integrated", 42)
        state = mythos.initial("boothbay-integrated-s36", 42)
        self.assertEqual(base["pacing"]["target"], 24)
        start_time = state["time"]
        state = mythos.narrative_step(state, {"kind": "open", "id": "withdraw", "label": "Leave the harbor"})
        self.assertEqual(state["time"], start_time)
        state = mythos.step(state, "depart")
        state = mythos.narrative_step(state, {"kind": "complete", "id": "withdraw"})
        self.assertEqual(mythos.view(state)["pacing"]["completed_spotlights"], 1)
        self.assertEqual(state["ending"]["reason"], "depart")
        self.assertEqual(mythos.view(state)["choices"], [])
        mythos.verify(state)


class ExtendedStoryTests(unittest.TestCase):
    SID = "boothbay-integrated-s36-extended"

    def test_profile_preserves_dated_authority_and_pins(self):
        story, base = mythos.load("boothbay-integrated-s36")
        expected = copy.deepcopy(base)
        expected["story_horizon"] = {"advisory_end": base["end"],
                                     "execution_end": "1927-10-27T08:00:00"}
        expected["end"] = expected["story_horizon"]["execution_end"]
        expected["ending_text"]["limit"] = (
            "This experimental Story has reached its execution limit; "
            "unresolved events remain unresolved.")
        self.assertEqual(mythos.load(self.SID), (story, expected))
        old = mythos.initial("boothbay-integrated-s36", 42)
        extended = mythos.initial(self.SID, 42)
        self.assertNotEqual(old["source"], extended["source"])
        self.assertEqual(old["dxd"], extended["dxd"])
        for compact in (False, True):
            packet = mythos.gm_context(extended, compact=compact)
            self.assertEqual(packet["referee"]["story_horizon"]["advisory_end"], base["end"])
            self.assertNotIn("story_horizon", packet["player_surface"])
        mythos.verify(old)
        mythos.verify(extended)

    def test_week_of_routine_and_same_location_scene(self):
        from datetime import datetime, timedelta
        state = mythos.initial(self.SID, 42)
        start = datetime.fromisoformat(state["time"])
        resources = copy.deepcopy(state["dxd"]["drama"])
        favor = state["dxd"]["favor"]
        original_awards = copy.deepcopy(state["dxd"].get("emphasis_awards", []))
        for day in range(8):
            state, report = mythos.routine_living_step(state, {
                "basis": "Controlled routine fixture with adequate provision and accepted expenses",
                "accepted": True, "provisioned": True,
                "steps": [{"kind": "move", "destination": "Harbor Diner"},
                          {"kind": "meal"}, {"kind": "elapsed", "minutes": 720},
                          {"kind": "move", "destination": "Sailor's Rest Boarding House"},
                          {"kind": "sleep"}]})
            self.assertEqual(report["stop"], "completed")
            self.assertIsNone(state["ending"])
            if day == 3:
                self.assertGreaterEqual(datetime.fromisoformat(state["time"]) - start,
                                        timedelta(days=3))
            if day == 0:
                frame = state["pacing"]["scene"]
                location = state["location"]
                previous = pacing.scene_instance(state)
                state = mythos.narrative_step(state, {
                    "kind": "new_scene", "id": frame, "basis": "New morning in the same room"})
                self.assertEqual(state["location"], location)
                self.assertEqual(pacing.scene_instance(state), previous + 1)
        self.assertGreaterEqual(datetime.fromisoformat(state["time"]) - start,
                                timedelta(days=7))
        self.assertEqual(state["resources"]["cash_cents"], 2200 - 8 * 225)
        self.assertEqual(state["dxd"]["drama"], resources)
        self.assertEqual(state["dxd"]["favor"], favor)
        self.assertEqual(state["dxd"].get("emphasis_awards", []), original_awards)
        self.assertEqual(state["pacing"]["spotlights"], [])
        self.assertIn("midnight_patrols", state["events_seen"])
        self.assertEqual(state["events_seen"].count("midnight_patrols"), 1)
        mythos.verify(state)

    def test_early_closure_and_execution_cap(self):
        from datetime import datetime, timedelta
        state = mythos.initial(self.SID, 42)
        closed = mythos.step(state, "depart")
        request = {"kind": "abstract_elapsed", "minutes": 10,
                   "basis": "Accepted routine", "accepted": True}
        with self.assertRaises(ValueError):
            mythos.narrative_step(closed, request)
        mythos.verify(closed)
        # Detached boundary fixture: not an actual played trajectory.
        _, rules = mythos.load(self.SID)
        state["time"] = (datetime.fromisoformat(rules["end"]) - timedelta(minutes=1)).isoformat()
        mythos._abstract_elapsed(state, rules, request)
        self.assertEqual(state["time"], rules["end"])
        self.assertEqual(state["ending"]["reason"], "limit")
        self.assertEqual(state["last_result"]["elapsed_seconds"], 60)

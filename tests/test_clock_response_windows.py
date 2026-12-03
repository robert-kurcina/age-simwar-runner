"""R1: reviewed local timed consequences return control without rewriting history."""
import copy
import unittest
from age_runtime.mythos import mythos, events

LEGACY = "boothbay-integrated-s36-extended"
CURRENT = "boothbay-integrated-s36-dxd-responsive"
CUMULATIVE = "boothbay-integrated-s36-dxd-cumulative"


def prefix(sid=CURRENT):
    # Actual sequence preceding the lost response window in the retained run.
    state = mythos.initial(sid, 42)
    for action in ("inspect_returning_catch", "document_returning_catch"):
        state = mythos.step(state, action)
    state = mythos.narrative_step(state, {"kind": "resolve_morale", "dice": {"favor": 1, "drama": 0}})
    for action in ("persuade_vane_hold", "observe_contact_object"):
        state = mythos.step(state, action)
    state = mythos.establish_step(state, {"gm_fact": {
        "id": "fact:limited_catch_claim", "location": "Harbor Docks",
        "description": "The reporter told Vane that he would not claim the other fish were contaminated without evidence.",
        "basis": "Player explicitly stated this limitation during the catch-hold discussion; renewed in iteration 6.",
        "known_by": ["pc", "vane"]}})
    for action in ("ask_vane_contact", "discuss_contact_hale", "move:Harbor Diner", "buy_meal", "talk_eleanor", "follow_eleanor"):
        state = mythos.step(state, action)
    return state


class ClockResponseWindowsTests(unittest.TestCase):
    def test_real_collapse_and_independent_progress(self):
        prior = prefix()
        before = copy.deepcopy(prior)
        state = mythos.step(prior, "inspect_docks")
        self.assertEqual(prior, before)
        self.assertEqual(state["time"], "1927-10-13T13:00:00")
        self.assertEqual(state["last_result"]["interrupted"], "event")
        self.assertFalse(state["last_result"]["success"])
        self.assertEqual(state["dxd"]["tests"], prior["dxd"]["tests"])
        self.assertNotIn("badge", state["flags"])
        self.assertNotIn("inspect_docks", state["used"])
        self.assertIn("lower_landing_failed", state["flags"])
        self.assertNotIn("passenger_gangway_destroyed", state["flags"])
        self.assertIn("assess_landing_rescue", [a["id"] for a in mythos.view(state)["choices"]])
        mythos.verify(state)
        # The player may assess and act, or elect to keep waiting; no rescue guaranteed.
        state = mythos.step(state, "assess_landing_rescue")
        self.assertEqual(state["time"], "1927-10-13T13:01:00")
        for moment in ("13:05", "13:06", "13:20", "13:21", "13:30", "13:36"):
            state = mythos.step(state, "wait:60")
            self.assertEqual(state["time"], f"1927-10-13T{moment}:00")
            self.assertEqual(state["last_result"]["interrupted"], "event")
            mythos.verify(state)
        self.assertIn("passenger_child_safe", state["flags"])
        self.assertIn("passenger_child_injured", state["flags"])
        self.assertIn("landing_worker_dead", state["flags"])
        legacy = mythos.step(prefix(LEGACY), "inspect_docks")
        self.assertEqual(legacy["time"], "1927-10-13T13:50:00")
        self.assertTrue(legacy["last_result"]["success"])
        mythos.verify(legacy)

    def test_actual_player_rescue_prevents_later_injury(self):
        state = mythos.step(prefix(), "inspect_docks")
        for action in ("assess_landing_rescue", "wait:60", "wait:60",
                       "assess_passenger_rescue", "coordinate_passenger_rescue"):
            state = mythos.step(state, action)
        self.assertEqual(state["time"], "1927-10-13T13:18:00")
        self.assertTrue(state["last_result"]["success"])
        self.assertIn("passenger_rescue_assisted", state["flags"])
        self.assertIn("passenger_child_safe", state["flags"])
        for _ in range(3):
            state = mythos.step(state, "wait:60")
        self.assertGreater(state["time"], "1927-10-13T13:36:00")
        self.assertNotIn("passenger_child_injured", state["flags"])
        self.assertIn("landing_worker_dead", state["flags"])
        mythos.verify(state)

    def test_scope_and_source_equivalence(self):
        story, rules = mythos.load(CURRENT)
        base_story, base_rules = mythos.load(CUMULATIVE)
        self.assertEqual(story, base_story)
        self.assertEqual(len(rules.pop("clock_response_windows")), 7)
        self.assertEqual(rules, base_rules)
        # Offscreen collapse still resolves, but no clock observation or stop.
        state = prefix()
        prior = len(state["observations"])
        state = mythos.narrative_step(state, {"kind": "abstract_elapsed", "minutes": 60,
                                             "basis": "Accepted wait in the diner", "accepted": True})
        self.assertEqual(state["time"], "1927-10-13T13:45:00")
        self.assertTrue(state["last_result"]["success"])
        self.assertIn("lower_landing_failed", state["flags"])
        self.assertNotIn(base_rules["event_clocks"]["lower_landing_failure"]["observation"], state["observations"][prior:])
        mythos.verify(state)

    def test_exact_completion_tie_stops_composite_not_completed_work(self):
        state = mythos.step(prefix(), "move:Harbor Docks")
        self.assertEqual(state["time"], "1927-10-13T12:50:00")
        result, report = mythos.routine_living_step(state, {"accepted": True, "provisioned": True,
            "basis": "Accepted quiet wait on the upper steps", "steps": [{"kind": "elapsed", "minutes": 10},
                                                                      {"kind": "elapsed", "minutes": 20}]})
        self.assertEqual(result["time"], "1927-10-13T13:00:00")
        self.assertTrue(result["last_result"]["success"])
        self.assertEqual(report["executed_steps"], 1)
        self.assertEqual(report["stop"], "observation")
        mythos.verify(result)

    def test_prevention_and_same_boundary_effects(self):
        # Fixture: independently resolved consequences at the same boundary;
        # one marked visible, one mundane, one hidden and one prevented.
        base = {"name": "fixture", "source": "fixture", "segments": 1, "interval_seconds": 60,
                "visibility": {"locations": ["docks"]}, "observation": "Collapse"}
        rules = {"locations": ["docks", "town"], "actions": [], "event_clocks": {
            "collapse": {**base, "grant": ["failed"], "excludes_flags": ["secured"]},
            "mundane": {**base, "grant": ["mundane"], "observation": "Bell rings"},
            "hidden": {**base, "grant": ["hidden"], "visibility": {"locations": ["town"]}}},
            "clock_response_windows": ["collapse", "hidden"]}
        for prevent in (False, True):
            state = {"location": "docks", "flags": ["secured"] if prevent else [], "observations": [],
                     "time": "1927-10-13T13:00:00", "narrative_events": events.initial(rules)}
            self.assertEqual(events.advance_time(state, rules, 60), not prevent)
            self.assertIn("hidden", state["flags"])
            self.assertIn("mundane", state["flags"])
            self.assertEqual("failed" in state["flags"], not prevent)
            self.assertEqual(state["observations"], ["Bell rings"] if prevent else ["Collapse", "Bell rings"])
        for bad in (["missing"], ["collapse", "collapse"], [], "collapse"):
            with self.assertRaises(ValueError):
                events.initial({**rules, "clock_response_windows": bad})

    def test_native_interrupted_elapsed_strain(self):
        state = mythos.step(prefix(), "move:Harbor Docks")
        state = mythos.narrative_step(state, {"kind": "abstract_elapsed", "minutes": 9,
                                             "basis": "Accepted preparation", "accepted": True})
        state = mythos.establish_step(state, {"gm_fact": {"id": "fact:work", "location": "Harbor Docks",
            "description": "Accepted strenuous work on the upper steps.", "basis": "Controlled fixture", "known_by": ["pc"]}})
        result = mythos.narrative_step(state, {"kind": "native_adjudication", "fact": "fact:work",
            "basis": "Accepted effort in dangerous surroundings", "stakes": "Strain and interruption",
            "seconds": 120, "resolution": "certain", "exposure": {"injury": 1},
            "strain": {"exertion": True, "stress_interval_seconds": 60}})
        self.assertEqual(result["last_result"]["interrupted"], "event")
        self.assertEqual(result["last_result"]["elapsed_seconds"], 60)
        self.assertEqual(len(result["last_result"]["strain"]["fatigue_dice"]), 6)
        self.assertEqual(result["last_result"]["strain"]["stress"], 1)
        self.assertEqual(result["dxd"]["injury"], state["dxd"]["injury"])
        mythos.verify(result)

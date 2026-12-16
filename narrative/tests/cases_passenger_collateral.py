"""Real registered Boothbay trajectories, not injected casualty flags."""
import unittest
from age_runtime.mythos import mythos


class PassengerCollateralTests(unittest.TestCase):
    def act(self, state, action, proposal=None):
        state = mythos.step(state, action, proposal)
        if state.get("pending_morale"):
            state = mythos.narrative_step(state, {
                "kind": "resolve_morale", "dice": {"favor": 0, "drama": 0}})
        return state

    def journey(self, seed, *actions):
        state = mythos.initial("boothbay-integrated", seed)
        for action in actions:
            state = self.act(state, action)
        return state

    def test_prevention_and_evacuation_are_distinct(self):
        for seed in range(1, 41):
            base = self.journey(seed, "meet_passenger_family", "wait:120", "wait:60")
            protected = self.act(base, "examine_fouled_landing")
            if "landing_pattern" not in protected["flags"]:
                continue
            protected = self.act(protected, "advise_vane_landing")
            if "landing_crew_warned" in protected["flags"]:
                break
        else:
            self.fail("No successful landing precaution")
        evacuated = self.act(base, "escort_passenger_family")
        for action in ("wait:120", "wait:60"):
            protected = self.act(protected, action)
            evacuated = self.act(evacuated, action)
        self.assertIn("crew_clear_landing", protected["flags"])
        self.assertNotIn("passenger_gangway_destroyed", protected["flags"])
        self.assertIn("lower_landing_failed", evacuated["flags"])
        self.assertIn("passenger_gangway_destroyed", evacuated["flags"])
        for state in (protected, evacuated):
            for flag in ("passenger_child_cut_off", "passenger_child_injured", "passenger_child_safe"):
                self.assertNotIn(flag, state["flags"])
            mythos.verify(state)

    def test_early_and_late_rescue_tradeoffs(self):
        early = self.journey(42, "meet_passenger_family", "wait:240", "wait:60",
                             "assess_landing_rescue", "assess_passenger_rescue",
                             "coordinate_passenger_rescue")
        self.assertIn("passenger_child_safe", early["flags"])
        self.assertNotIn("passenger_child_injured", early["flags"])
        # Reach the same late situation with an attainable fast rescue and
        # an actual severe failure across reproducible seeds.
        common = {}
        for seed in range(1, 41):
            base = self.journey(seed, "meet_passenger_family", "wait:240", "wait:60",
                                "wait:10", "assess_passenger_rescue")
            action = "beat:passenger_rescue"
            quick = self.act(base, action, {"action": action, "approach": "cross",
                "intent": "Reach the child and porter immediately", "dice": {"favor": 0}})
            if quick["last_result"]["success"]:
                common.setdefault("success", (base, quick))
            elif quick["dxd"]["injury"]["injury"] == 6:
                common.setdefault("injury", (base, quick))
            if len(common) == 2:
                break
        self.assertEqual(set(common), {"success", "injury"})
        base, quick = common["success"]
        self.assertIn("passenger_child_safe", quick["flags"])
        self.assertNotIn("passenger_child_injured", quick["flags"])
        slow = self.act(base, "coordinate_passenger_rescue")
        self.assertIn("passenger_child_injured", slow["flags"])
        _, hurt = common["injury"]
        self.assertNotIn("passenger_child_safe", hurt["flags"])
        hurt = self.act(hurt, "wait:60")
        self.assertIn("passenger_child_safe", hurt["flags"])
        self.assertIn("passenger_child_injured", hurt["flags"])
        self.assertNotIn("passenger_rescue_assisted", hurt["flags"])
        self.assertEqual(hurt["dxd"]["injury"]["injury"], 6)
        hurt = self.act(hurt, "learn_passenger_injury")
        self.assertIn("passenger_injury_known", hurt["flags"])
        for state in (early, quick, slow, hurt):
            after = self.act(state, "wait:60")
            if "passenger_rescue_assisted" in state["flags"]:
                self.assertFalse(after["narrative_events"]["clocks"]["passenger_independent_rescue"]["resolved"])
            mythos.verify(after)
            ending = self.act(after, "depart")
            facts = {x["thread"]: x["summary"] for x in ending["ending"]["aftermath"]["known_consequences"]}
            self.assertIn("harbor", facts)
            self.assertIn("passenger_family", facts)
            if "passenger_child_injured" in after["flags"]:
                self.assertIn("passenger_injury", facts)
            if "passenger_rescue_assisted" in after["flags"]:
                self.assertIn("Your assistance", facts["passenger_family"])
            if after["dxd"]["injury"]["injury"] == 6:
                self.assertLess(ending["ending"]["scores"]["Self Preserved"], 10.0)
                self.assertEqual(ending["ending"]["aftermath"]["physical_injury"]["injury"], 6)
                self.assertIn("harbor crew rescued", facts["passenger_family"])
            self.assertFalse(mythos.view(ending)["choices"])
            for compact in (False, True):
                self.assertEqual(mythos.gm_context(ending, compact=compact)["player_surface"]["ending"], ending["ending"])
            mythos.verify(ending)

    def test_offscreen_world_advances_without_remote_offer(self):
        state = self.journey(42, "move:Harbor Diner", "wait:240", "wait:60", "wait:10")
        self.assertIn("passenger_child_cut_off", state["flags"])
        self.assertNotIn("assess_passenger_rescue", {a["id"] for a in mythos.view(state)["choices"]})
        self.assertFalse(any("gangway" in x for x in state["observations"]))
        with self.assertRaises(ValueError):
            self.act(state, "assess_passenger_rescue")
        state = self.act(state, "move:Harbor Docks")
        self.assertIn("assess_passenger_rescue", {a["id"] for a in mythos.view(state)["choices"]})
        mythos.verify(state)

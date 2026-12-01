"""Registered scenario trajectory; no injected flags, rolls or Injury."""
import unittest

from age_runtime.core import dxd_conditions, dxd_injury
from age_runtime.mythos import mythos


class NativeAttritionTrajectory(unittest.TestCase):
    SID = "boothbay-integrated"
    ACTION = "beat:pack_warning"

    def act(self, state, action, proposal=None):
        state = mythos.step(state, action, proposal)
        if state.get("pending_morale"):
            state = mythos.narrative_step(state, {
                "kind": "resolve_morale", "dice": {"favor": 0, "drama": 0}})
        return state

    def approach(self, state, method):
        return self.act(state, self.ACTION, {
            "action": self.ACTION, "approach": method,
            "intent": "Drive back the nearest animal" if method == "drive_off"
                      else "Retreat along the open approach",
            "dice": {"favor": 0}})

    def test_actual_injury_withdrawal_and_recovery(self):
        # Reach the independently developing inland danger in ordinary play.
        for seed in range(1, 41):
            common = mythos.initial(self.SID, seed)
            for action in ("wait:480", "wait:60", "move:Creek Inlet South",
                           "move:The Hollow Crown", "document_pack_warning"):
                common = self.act(common, action)
            if "pack_warning_known" not in common["flags"]:
                continue
            exposed = self.approach(common, "drive_off")
            if exposed["dxd"]["injury"]["injury"] == 6 and not exposed["ending"]:
                break
        else:
            self.fail("No actual warning encounter with native Injury in bounded seeds")
        withdrawn = self.approach(common, "withdraw")
        self.assertEqual(withdrawn["dxd"]["injury"]["injury"], 0)
        self.assertEqual(exposed["dxd"]["injury"]["injury"], 6)
        self.assertEqual(dxd_injury.penalty_dice(exposed["dxd"]["injury"]), 1)
        for state in (exposed, withdrawn):
            mythos.verify(state)

        # A subsequent native decision Test must carry the Injury penalty.
        continued = self.act(exposed, "study_pack_inland")
        record = next(t for t in reversed(continued["dxd"]["tests"])
                      if t["action"] == "study_pack_inland")
        self.assertGreaterEqual(record["components"]["condition_penalty_dice"], 1)
        self.assertEqual(continued["dxd"]["injury"]["injury"], 6)
        mythos.verify(continued)

        # Alternative: leave the site and pay for ordinary safe rest.
        resting = exposed
        for action in ("move:Creek Inlet South", "move:Harbor Docks",
                       "move:Harbor Diner", "move:Sailor's Rest Boarding House"):
            resting = self.act(resting, action)
        before = resting
        resting = self.act(resting, "rest_room")
        self.assertGreater(resting["time"], before["time"])
        self.assertEqual(resting["resources"]["cash_cents"],
                         before["resources"]["cash_cents"] - 150)
        self.assertLess(resting["dxd"]["concerns"]["stress"],
                        before["dxd"]["concerns"]["stress"])
        self.assertEqual(resting["dxd"]["injury"]["injury"], 6)
        mythos.verify(resting)

    def test_interpersonal_recovery_and_cumulative_stress(self):
        # Select a reproducible reachable trajectory, not a distribution estimate.
        for seed in range(1, 81):
            state = mythos.initial(self.SID, seed)
            state = self.act(state, "inspect_returning_catch")
            if "catch_access" not in state["flags"]:
                continue
            for action in ("document_returning_catch", "wait:240", "wait:60", "wait:60", "learn_landing_casualties",
                           "move:Creek Inlet South", "visit_elias"):
                state = self.act(state, action)
            if "journal" not in state["flags"]:
                continue
            for action in ("wait:60", "observe_ravelhounds", "wait:60",
                           "move:The Hollow Crown", "observe_stone_reflection", "document_pack_warning"):
                state = self.act(state, action)
            if "pack_warning_known" not in state["flags"]:
                continue
            state = self.approach(state, "drive_off")
            if state["ending"] or state["dxd"]["injury"]["injury"] != 6:
                continue
            state = self.act(state, "move:Creek Inlet South")
            if "accept_elias_encouragement" not in {x["id"] for x in mythos.view(state)["choices"]}:
                continue
            before = state["dxd"]["concerns"]
            if dxd_conditions.degrees(before)["stress"] < 1:
                continue
            break
        else:
            self.fail("No reachable injured and stressed Pivoton with available Elias")
        # The player accepts a bounded episode, not an automatic emotional state.
        after = self.act(state, "accept_elias_encouragement")
        self.assertTrue(after["last_result"]["success"])
        support = after["last_result"]["ameliorative"]
        self.assertEqual(support["source"], "elias")
        self.assertEqual(support["skill"], "Discipline")
        self.assertGreater(support["stress_removed"], 0)
        self.assertLess(after["dxd"]["concerns"]["stress"], before["stress"])
        self.assertLess(dxd_conditions.degrees(after["dxd"]["concerns"])["stress"],
                        dxd_conditions.degrees(before)["stress"])
        self.assertEqual(after["dxd"]["injury"], state["dxd"]["injury"])
        self.assertGreater(after["time"], state["time"])
        self.assertNotIn("accept_elias_encouragement", {x["id"] for x in mythos.view(after)["choices"]})
        mythos.verify(after)

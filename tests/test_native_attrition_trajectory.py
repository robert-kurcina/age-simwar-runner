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

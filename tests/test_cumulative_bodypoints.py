"""Current Core Book VII cumulative Bodypoint loss; historical source replay."""
import copy
import unittest

from age_runtime.core import dxd_injury, dxd_hitpoints
from age_runtime.mythos import mythos, npc_injury

LEGACY = "boothbay-integrated-s36-extended"
CURRENT = "boothbay-integrated-s36-dxd-cumulative"


class CumulativeBodypointTests(unittest.TestCase):
    def test_source_and_profile_coverage(self):
        story, rules = mythos.load(LEGACY)
        new_story, new_rules = mythos.load(CURRENT)
        self.assertEqual(story, new_story)
        self.assertEqual(new_rules.pop("injury_accounting"), "cumulative_v1")
        self.assertEqual(rules, new_rules)
        state = mythos.initial(CURRENT, 42)
        self.assertEqual(state["dxd"]["injury"]["accounting"], "cumulative_v1")
        # The reviewed Boothbay profile currently enables Injury only for PC.
        self.assertFalse(any("injury" in actor for actor in state["npcs"].values()))
        self.assertNotIn("accounting", mythos.initial(LEGACY, 42)["dxd"]["injury"])
        mythos.verify(state)

    def test_cumulative_loss_lifecycle_and_recovery(self):
        state = dxd_injury.initial(12, 12, 6, accounting="cumulative_v1")
        for loss, remaining, status in ((4, 8, "injured"), (6, 2, "severely_injured"),
                                        (3, -1, "coma"), (11, -12, "dying")):
            dxd_injury.apply(state, loss)
            view = dxd_injury.projection(state)
            self.assertEqual((view["bodypoints"], view["status"]), (remaining, status))
        dxd_injury.advance(state, 12 * 360)
        self.assertEqual(dxd_injury.projection(state)["status"], "dead")
        with self.assertRaises(ValueError):
            dxd_injury.apply(state, 1)
        state = dxd_injury.initial(12, 12, 6, accounting="cumulative_v1")
        dxd_injury.apply(state, 4)
        dxd_injury.apply(state, 2)
        self.assertEqual(dxd_injury.penalty_dice(state), 1)
        self.assertEqual(dxd_injury.recuperate(state, 30 * 86400, regime="general", eligible=True), 6)
        self.assertEqual(dxd_injury.projection(state)["bodypoints"], 12)
        self.assertEqual(state["accounting"], "cumulative_v1")
        for kwargs in ({"accounting": "unknown"}, {"accounting": "cumulative_v1"}):
            with self.assertRaises(ValueError):
                dxd_injury.initial(12, **kwargs)

    def test_same_resolved_injuries_different_source_pinned_replay(self):
        for sid, expected in ((LEGACY, 7), (CURRENT, 13)):
            state = mythos.initial(sid, 42)
            for n, loss in enumerate((4, 6, 3)):
                fid = f"fact:loss_{n}"
                state = mythos.establish_step(state, {"gm_fact": {
                    "id": fid, "description": "An established physical impact.",
                    "basis": "Regression fixture", "location": state["location"], "known_by": ["pc"]}})
                before = copy.deepcopy(state)
                result = mythos.narrative_step(state, {"kind": "native_adjudication", "fact": fid,
                    "basis": "Already resolved Bodypoint loss", "stakes": "Physical harm",
                    "seconds": 1, "resolution": "certain", "exposure": {"injury": loss}})
                self.assertEqual(state, before)
                state = result
                mythos.verify(state)
            self.assertEqual(state["dxd"]["injury"]["injury"], expected)
            self.assertEqual(dxd_hitpoints.incapacitated(state["dxd"]), sid == CURRENT)
            if sid == CURRENT:
                with self.assertRaises(ValueError):
                    mythos.step(state, "observe")

    def test_npc_explicit_opt_in_uses_same_accounting(self):
        # Synthetic authorized NPC body configuration, not a shipped NPC profile.
        story, rules = mythos.load(CURRENT)
        rules["native_npc_injury"] = ["vane"]
        rules["dxd"]["body_profiles"]["vane"]["bodypoint_adjustment"] = 0
        state = mythos._initial(CURRENT, 42, story, rules)
        pool = state["npcs"]["vane"]["injury"]
        self.assertEqual(pool["accounting"], "cumulative_v1")
        capacity = pool["capacity"]
        for amount in (2, 3):
            npc_injury.apply_beat(state, {"location": state["location"]},
                {"npc_injury_on_dof": {"npc": "vane", "injury": amount}},
                {"passed": False, "dof": 1})
        self.assertEqual(dxd_injury.projection(pool)["bodypoints"], capacity - 5)

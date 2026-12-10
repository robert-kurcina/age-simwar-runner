import unittest
from age_runtime.core import dxd_conditions as c

class DXDConcernTests(unittest.TestCase):
    def setUp(self):
        from age_runtime.core.dxd import ATTRIBUTES
        self.s = c.initial(dict.fromkeys(ATTRIBUTES, 7))

    def test_thresholds_and_weariness(self):
        self.assertEqual(self.s["capacity"], {"endurance": 10, "resilience": 7, "recovery_rate": 4})
        c.add(self.s, fatigue=9, stress=6)
        self.assertEqual(self.s["weariness"], 0)
        c.add(self.s, fatigue=11, stress=1)
        self.assertEqual(self.s["weariness"], 3)
        self.assertEqual(c.penalty_dice(self.s), 2)
        self.assertEqual(c.penalty_dice(self.s, decision=True), 3)

    def test_signed_concern_capacity_floors(self):
        from age_runtime.core.dxd import ATTRIBUTES
        attrs = dict(dict.fromkeys(ATTRIBUTES, 7), FOR=-4, POW=-6)
        state = c.initial(attrs)
        self.assertEqual(state["capacity"]["endurance"], 1)
        self.assertEqual(state["capacity"]["resilience"], 1)
        c.add(state, fatigue=1, stress=1)
        self.assertEqual(c.degrees(state), {"fatigue": 1, "stress": 1, "weariness": 2})

    def test_recovery_and_no_duplicate_degrees(self):
        c.add(self.s, fatigue=10, stress=7)
        c.add(self.s)
        self.assertEqual(self.s["weariness"], 2)
        c.recover(self.s, 10, restful=True, safe=False)
        self.assertEqual(self.s["fatigue"], 6)
        self.assertEqual(self.s["stress"], 7)
        c.recover(self.s, 60, restful=True, safe=True)
        self.assertEqual(c.degrees(self.s), {"fatigue": 0, "stress": 0, "weariness": 0})
        self.assertEqual(self.s["weariness"], 0)

    def test_sleep_limit_index_and_floor(self):
        from age_runtime.core.dxd_character import sleep_limit_hours
        self.assertEqual([sleep_limit_hours(7, w) for w in range(8)], [45, 35, 25, 20, 15, 10, 7, 7])
        self.assertEqual(sleep_limit_hours(11, 1), 95)
        self.assertEqual(sleep_limit_hours(7, 1, 2), 20)
        self.assertEqual(sleep_limit_hours(7, 0, 6), 7)

    def test_sleep_limit_no_retroactive_deprivation(self):
        from age_runtime.core.dxd import ATTRIBUTES
        attrs = dict.fromkeys(ATTRIBUTES, 7)
        clock = c.activity_initial(attrs, awake_seconds=40 * 3600)
        c.add(self.s, weariness=0, stress=21)
        c.refresh_sleep_limit(self.s, clock, attrs)
        self.assertEqual(clock["limit_seconds"], 20 * 3600)
        self.assertEqual(clock["overdue_seconds"], 0)
        c.advance_activity(self.s, clock, 3599, "active", attributes=attrs)
        self.assertEqual(self.s["weariness"], 3)
        c.advance_activity(self.s, clock, 1, "active", attributes=attrs)
        self.assertEqual(self.s["weariness"], 4)
        self.assertEqual(clock["limit_seconds"], 20 * 3600)
        self.assertEqual(clock["overdue_seconds"], 0)

    def test_recovery_recalculates_limit_and_resets_overdue(self):
        from age_runtime.core.dxd import ATTRIBUTES
        attrs = dict.fromkeys(ATTRIBUTES, 7)
        c.add(self.s, weariness=12)
        clock = c.activity_initial(attrs, awake_seconds=40 * 3600)
        c.advance_activity(self.s, clock, 1800, "rest", attributes=attrs)
        self.assertEqual(clock["overdue_seconds"], 1800)
        c.advance_activity(self.s, clock, 1800, "rest", attributes=attrs)
        # Simultaneous full overdue hour and rest recovery: recovery first,
        # then the one elapsed hour penalty; no retroactive penalties.
        self.assertEqual(self.s["weariness"], 9)
        self.assertEqual(clock["limit_seconds"], 45 * 3600)
        self.assertEqual(clock["overdue_seconds"], 0)

    def test_sleep_limit_split_invariance(self):
        import copy
        from age_runtime.core.dxd import ATTRIBUTES
        attrs = dict.fromkeys(ATTRIBUTES, 7)
        c.add(self.s, weariness=2, stress=14)
        clock = c.activity_initial(attrs, awake_seconds=30 * 3600)
        other, other_clock = copy.deepcopy(self.s), copy.deepcopy(clock)
        c.advance_activity(self.s, clock, 7200, "active", attributes=attrs)
        for seconds in (1200, 2000, 4000):
            c.advance_activity(other, other_clock, seconds, "active", attributes=attrs)
        self.assertEqual(self.s, other)
        self.assertEqual(clock, other_clock)

    def test_subdegree_concerns_do_not_reduce_limit(self):
        from age_runtime.core.dxd import ATTRIBUTES
        attrs = dict.fromkeys(ATTRIBUTES, 7)
        clock = c.activity_initial(attrs)
        c.add(self.s, weariness=9, stress=6)
        c.refresh_sleep_limit(self.s, clock, attrs)
        self.assertEqual(clock["limit_seconds"], 45 * 3600)

    def test_stress_recovery_mid_interval_restores_limit(self):
        from age_runtime.core.dxd import ATTRIBUTES
        attrs = dict.fromkeys(ATTRIBUTES, 7)
        c.add(self.s, stress=7)
        clock = c.activity_initial(attrs, awake_seconds=40 * 3600)
        c.advance_activity(self.s, clock, 1800, "quiet", safe=True, attributes=attrs)
        self.assertEqual(clock["limit_seconds"], 45 * 3600)
        self.assertEqual(clock["overdue_seconds"], 0)
        self.assertEqual(self.s["weariness"], 1)


class DXDBlockRecoveryTests(unittest.TestCase):
    def setUp(self):
        from age_runtime.core.dxd import ATTRIBUTES
        self.attrs = dict.fromkeys(ATTRIBUTES, 7)
        self.s = c.initial(self.attrs, weariness_recovery=c.BLOCK_RECOVERY)

    def test_waking_recovery_boundaries(self):
        for minutes, recovered in ((60, 0), (359, 0), (360, 4), (720, 8)):
            with self.subTest(minutes=minutes):
                state = c.initial(self.attrs, weariness_recovery=c.BLOCK_RECOVERY)
                c.add(state, weariness=20, fatigue=8, stress=6)
                c.recover(state, minutes, restful=True, safe=True)
                self.assertEqual(state["weariness"], 20 - recovered)
                self.assertEqual((state["fatigue"], state["stress"]), (0, 0))
        c.add(self.s, weariness=2)
        c.recover(self.s, 360, restful=True)
        self.assertEqual(self.s["weariness"], 0)

    def test_abstract_overlap_exactly_once(self):
        c.add(self.s, weariness=20)
        for before, after, expected in ((0, 3600, 20), (3600, 21599, 20),
                                        (21599, 21600, 16), (21600, 21600, 16),
                                        (21600, 43200, 12)):
            c.recover_rest_overlap(self.s, before, after, safe=True)
            self.assertEqual(self.s["weariness"], expected)

    def test_activity_split_and_rate(self):
        import copy
        for mode, expected in (("rest", 12), ("quiet", 12),
                               ("low_energy", 18), ("restorative", 18)):
            with self.subTest(mode=mode):
                state = c.initial(self.attrs, weariness_recovery=c.BLOCK_RECOVERY)
                c.add(state, weariness=20)
                clock = c.activity_initial(self.attrs, property_rules=c.CURRENT_HUMAN_RULES)
                other, other_clock = copy.deepcopy(state), copy.deepcopy(clock)
                self.assertEqual(c.advance_activity(state, clock, 43200, mode,
                                  attributes=self.attrs), 43200)
                for span in (3600, 17999, 1, 21600):
                    self.assertEqual(c.advance_activity(other, other_clock, span, mode,
                                      attributes=self.attrs), span)
                    if span == 17999:
                        self.assertEqual(other["weariness"], 20)
                self.assertEqual(state["weariness"], expected)
                self.assertEqual((state, clock), (other, other_clock))

    def test_activity_interruption_and_equivalent_rest(self):
        c.add(self.s, weariness=20)
        clock = c.activity_initial(self.attrs)
        for seconds, mode in ((10800, "rest"), (1, "active"), (10800, "quiet")):
            c.advance_activity(self.s, clock, seconds, mode, attributes=self.attrs)
        self.assertEqual(self.s["weariness"], 20)
        c.advance_activity(self.s, clock, 10800, "rest", attributes=self.attrs)
        self.assertEqual(self.s["weariness"], 16)

    def test_sleep_remains_hourly_and_not_stacked(self):
        from random import Random
        attrs = dict(self.attrs, INT=-5)
        state = c.initial(attrs, weariness_recovery=c.BLOCK_RECOVERY)
        c.add(state, weariness=40)
        clock = c.activity_initial(attrs)
        c.advance_activity(state, clock, 21599, "rest", attributes=attrs)
        self.assertEqual(state["weariness"], 40)
        c.begin_sleep(state, clock, attrs)
        self.assertEqual(clock["required_sleep_seconds"], 21600)
        c.advance_activity(state, clock, 21600, "sleep", attributes=attrs)
        self.assertEqual(state["weariness"], 40)
        rng = Random("fixture:wake:1:21600")
        recovered = sum(rng.randint(1, 6) for _ in range(6))
        self.assertTrue(c.wake(state, clock, attrs, seed="fixture"))
        self.assertEqual(state["weariness"], 40 - recovered)
        c.advance_activity(state, clock, 1, "rest", attributes=attrs)
        self.assertEqual(state["weariness"], 40 - recovered)

    def test_overdue_hour_is_not_a_recovery_block(self):
        c.add(self.s, weariness=3)
        clock = c.activity_initial(self.attrs, awake_seconds=16 * 3600,
                                   property_rules=c.CURRENT_HUMAN_RULES)
        c.advance_activity(self.s, clock, 3600, "rest", attributes=self.attrs)
        self.assertEqual(self.s["weariness"], 4)

    def test_legacy_hourly_recovery_preserved(self):
        state = c.initial(self.attrs)
        self.assertNotIn("weariness_recovery", state)
        c.add(state, weariness=10)
        c.recover(state, 60, restful=True)
        self.assertEqual(state["weariness"], 6)


    def test_admission_pins_pc_and_npc_recovery_without_rebinding(self):
        import tempfile
        from unittest.mock import patch
        from age_runtime.mythos import admission, mythos
        candidate = {"version": 2, "base": "those-we-trust-dxd-trial",
                     "opening": "A fresh Adventure."}
        with tempfile.TemporaryDirectory() as directory, patch.dict(
                "os.environ", {"AGE_ADMITTED_SCENARIOS": directory}):
            old = mythos.initial(admission.admit(candidate), 11)
            new = mythos.initial(admission.admit(dict(candidate,
                                 weariness_recovery=c.BLOCK_RECOVERY)), 11)
            self.assertNotEqual(old["source"], new["source"])
            self.assertNotIn("weariness_recovery", old["dxd"]["concerns"])
            self.assertEqual(new["dxd"]["concerns"]["weariness_recovery"], c.BLOCK_RECOVERY)
            npc_concerns = [npc["concerns"] for npc in new["npcs"].values() if "concerns" in npc]
            self.assertTrue(npc_concerns)
            for concerns in npc_concerns:
                self.assertEqual(concerns["weariness_recovery"], c.BLOCK_RECOVERY)
            for state in (old, new):
                mythos.verify(state)
            for invalid in (None, True, "unknown"):
                with self.assertRaisesRegex(ValueError, "invalid reviewed Weariness recovery activation"):
                    admission.admit(dict(candidate, weariness_recovery=invalid))
            with self.assertRaisesRegex(ValueError, "invalid reviewed Weariness recovery activation"):
                admission.admit(dict(candidate, version=1, weariness_recovery=c.BLOCK_RECOVERY))

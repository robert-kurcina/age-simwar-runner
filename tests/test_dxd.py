import unittest
from fractions import Fraction
from age_runtime.core import dxd, dxd_inspiration

class DXDTests(unittest.TestCase):
    def test_attributes(self):
        self.assertEqual([dxd.attribute_dm(n) for n in range(4, 13)],
                         [-2, -1, -1, 0, 1, 1, 2, 2, 3])

    def test_signed_unbounded_attribute_domain(self):
        values = (-20, -5, 0, 7, 30, 31, 40, 60)
        expected = (-14, -6, -4, 0, 12, 12, 17, 27)
        for raw, dm in zip(values, expected):
            with self.subTest(raw=raw):
                self.assertEqual(dxd.attribute_dm(raw), dm)
                self.assertEqual(dxd.denizen_attribute_dm(raw), dm)
                self.assertEqual(dxd.denizen_attribute_dm(raw + 6, bracketed=True, combat=False), dm)
                dxd.validate_attributes(dict.fromkeys(dxd.ATTRIBUTES, raw))
        for invalid in (True, 1.5, "7", None):
            with self.assertRaises(ValueError):
                dxd.attribute_dm(invalid)
            with self.assertRaises(ValueError):
                dxd.validate_attributes(dict.fromkeys(dxd.ATTRIBUTES, invalid))
        self.assertEqual(dxd.opposed(42, active_raw=40, target_raw=-5),
                         dxd.opposed(42, active_raw=7, target_raw=7, active_dm=17, target_dm=-6))

    def test_fixed_seed_and_flattening(self):
        a = dxd.test(42, dm=2, bonus=2, penalty=2)
        self.assertEqual(a, dxd.test(42, dm=2))
        self.assertEqual(len(a["active"]["kept"]), 2)

    def test_bonus_penalty_favor(self):
        normal = dxd.test(42)
        bonus = dxd.test(42, bonus=1)
        penalty = dxd.test(42, penalty=1)
        favor = dxd.test(42, favor=1)
        self.assertGreaterEqual(bonus["active"]["score"], normal["active"]["score"])
        self.assertLessEqual(penalty["active"]["score"], normal["active"]["score"])
        self.assertEqual(len(favor["active"]["kept"]), 3)

    def test_narrative_adversity(self):
        a = dxd.test(42, dm=2, narrative=True, adversity=1, adversity_dice=1, npc_dm=2)
        self.assertEqual(a["tn"], 13)
        self.assertEqual(a["active"], dxd.test(42, dm=2)["active"])
        with self.assertRaises(ValueError):
            dxd.test(42, narrative=True, penalty=1)

    def test_degrees(self):
        a = dxd.test(42, tn=1, dm=20)
        self.assertEqual(a["dos"], a["margin"] // 5)
        b = dxd.test(42, tn=40)
        self.assertEqual(b["dof"], -b["margin"] // 5)

    def test_opposed_tie_and_cancellation(self):
        for seed in range(100):
            a = dxd.opposed(seed, active_raw=7, target_raw=8, active_dm=1,
                            active_is_pc=True, target_is_pc=True)
            if a["margin"] == 0:
                self.assertFalse(a["passed"])
                break
        else:
            self.fail("no tie")
        self.assertEqual(dxd.opposed(42, active_raw=7, target_raw=7,
                                     active_bonus=1, target_bonus=1),
                         dxd.opposed(42, active_raw=7, target_raw=7))

    def test_opposed_base_flattening_and_probability(self):
        args = dict(active_raw=7, target_raw=7, active_is_pc=True)
        # Extra Base dice cancel in equal numbers; never remove either
        # participant's two default Base dice.
        for extra in (0, 1, 2, 3):
            with self.subTest(extra=extra):
                equal = dict(args, active_favor=extra, target_favor=extra)
                self.assertEqual(dxd.opposed(42, **equal), dxd.opposed(42, **args))
                self.assertEqual(dxd_inspiration.opposed_probability(**equal),
                                 Fraction(721, 1296))
        unflattened = dict(args, active_favor=2, active_drama=1,
                           target_favor=2, active_bonus=3,
                           active_penalty=1, target_bonus=1)
        equivalent = dict(args, active_favor=1, active_bonus=1)
        self.assertEqual(dxd.opposed(42, **unflattened),
                         dxd.opposed(42, **equivalent))
        self.assertEqual(dxd_inspiration.opposed_probability(**unflattened),
                         dxd_inspiration.opposed_probability(**equivalent))

    def test_optional_flattening_and_npc_dice(self):
        args = dict(active_raw=7, target_raw=7, active_favor=2,
                    target_favor=2, active_bonus=1, target_bonus=1)
        kept = dxd.opposed(42, **args, flatten=False)
        self.assertEqual(len(kept["active"]["kept"]), 4)
        self.assertEqual(len(kept["opponent"]["kept"]), 4)
        self.assertEqual(len(kept["active"]["dice"]), 5)
        self.assertEqual(len(dxd.opposed(42, **args)["active"]["kept"]), 2)
        narrative = dict(narrative=True, npc_dm=2, npc_extra_base=1,
                         npc_bonus=2, npc_penalty=1, adversity_dice=1)
        self.assertEqual(dxd.test(42, **narrative)["tn"], 18)
        self.assertEqual(dxd_inspiration.probability(**narrative),
                         dxd_inspiration.probability(tn=18))

    def test_opposed_role_ties_and_probabilities(self):
        # Equal fixed totals produce identical 2D score distributions.
        cases = [(True, True, False), (True, False, True),
                 (False, True, False), (False, False, True)]
        for active_pc, target_pc, wins in cases:
            args = dict(active_raw=7, target_raw=8, active_dm=1,
                        active_is_pc=active_pc, target_is_pc=target_pc)
            with self.subTest(roles=(active_pc, target_pc)):
                tied = next(r for seed in range(100)
                            if (r := dxd.opposed(seed, **args))["margin"] == 0)
                self.assertEqual(tied["passed"], wins)
                self.assertEqual(dxd_inspiration.opposed_probability(**args),
                                 Fraction(721 if wins else 575, 1296))
        self.assertTrue(dxd.active_wins_tie(active_raw=8, target_raw=7,
                                            active_is_pc=True, target_is_pc=True))
        self.assertTrue(dxd.active_wins_tie(active_raw=7, target_raw=7,
                                            active_is_pc=True, target_is_pc=True))

    def test_control_overrides_character_identity(self):
        args = dict(active_raw=7, target_raw=8, active_dm=1)
        cases = [(True, True, False), (True, False, True),
                 (False, True, False), (False, False, True)]
        for active_control, target_control, wins in cases:
            # Both are nominal NPCs; either may be entrusted to a player.
            controlled = dict(args, active_is_pc=False, target_is_pc=False,
                              active_player_controlled=active_control,
                              target_player_controlled=target_control)
            with self.subTest(control=(active_control, target_control)):
                tied = next(r for seed in range(100)
                            if (r := dxd.opposed(seed, **controlled))["margin"] == 0)
                self.assertEqual(tied["passed"], wins)
                self.assertEqual(dxd_inspiration.opposed_probability(**controlled),
                                 Fraction(721 if wins else 575, 1296))
        self.assertTrue(dxd.active_wins_tie(active_raw=7, target_raw=7,
                                            active_player_controlled=True,
                                            target_player_controlled=True))
        with self.assertRaises(ValueError):
            dxd.opposed(42, active_raw=7, target_raw=7, active_player_controlled=1)

    def test_favor_policy(self):
        self.assertEqual(dxd.automatic_favor(available=1, maximum=2,
                         significance="critical", desired={"critical": 3}), 1)
        self.assertEqual(dxd.automatic_favor(available=4, maximum=2,
                         significance="routine", desired={"critical": 3}), 0)

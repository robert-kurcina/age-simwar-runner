"""Exact arithmetic fixture, not a confirmed-Hit or full combat simulator."""
import unittest
from age_runtime.core import dxd, dxd_damage


def damage(seed=150, **changes):
    inputs = dict(rating_dice=1, rating_dm=2, armor_rating=3, impact=1,
                  flex=False, energy=False, muscle_powered=False, str_dm=3)
    inputs.update(changes)
    return dxd_damage.unopposed(seed, **inputs)


class DamageTests(unittest.TestCase):
    def test_d05_exact_dice_and_hp(self):
        r = damage()
        self.assertEqual(r["result"]["active"]["dice"], [3, 4, 2])
        self.assertEqual(r["inputs"]["base"], 3)
        self.assertEqual(r["effective_armor"], 2)
        self.assertEqual(r["strength_dm"], 0)
        self.assertEqual(r["result"]["active"]["score"], 11)
        self.assertEqual(r["result"]["tn"], 9)
        self.assertEqual(r["damage"], 2)
        self.assertEqual(r["carry_over_injury"], 0)
        a = dxd_damage.ordinary_allocation(damage=r["damage"],
            carry_over_injury=r["carry_over_injury"], remaining_hp=10, for_dm=0)
        self.assertEqual((a["remaining_hitpoints"], a["bodypoint_loss"]), (8, 0))

    def test_impact_strength_and_energy(self):
        self.assertEqual(damage(impact=-2)["effective_armor"], 5)
        self.assertEqual(damage(impact=-2, flex=True)["effective_armor"], 3)
        self.assertEqual(damage(impact=-2, armor_rating=0)["effective_armor"], 0)
        self.assertEqual(damage(impact=99)["effective_armor"], 0)
        self.assertEqual(damage(energy=True, impact=-2)["effective_armor"], 0)
        self.assertEqual(damage(muscle_powered=True)["damage"], 5)
        self.assertEqual(damage(muscle_powered=True, str_dm=-2)["damage"], 0)
        self.assertEqual(damage(defender_fixed=1, attacker_fixed=2)["damage"], 3)
        self.assertFalse(damage(armor_rating=20)["result"]["passed"])

    def test_carryover_base_not_modifier_and_for_once(self):
        # Base six discarded by a genuine non-Concern Penalty die,
        # still generates carry-over on a passing unarmored Damage Test.
        r = damage(42, rating_dice=0, rating_dm=10, armor_rating=0,
                   nonconcern_penalty=1)
        self.assertEqual(r["result"]["active"]["dice"], [6, 1, 1])
        self.assertNotIn(0, r["result"]["active"]["kept"])
        self.assertEqual(r["carry_over_injury"], 1)
        r = damage(165, rating_dice=0, rating_dm=10, armor_rating=0, bonus=1)
        self.assertEqual(r["result"]["active"]["dice"], [1, 1, 6])
        self.assertEqual(r["carry_over_injury"], 0)
        self.assertEqual(damage(42, rating_dice=0, armor_rating=0,
                                rating_dm=-9)["carry_over_injury"], 0)
        self.assertEqual(damage(376, armor_rating=3)["carry_over_injury"], 0)
        self.assertEqual(damage(376, armor_rating=0)["carry_over_injury"], 3)
        a = dxd_damage.ordinary_allocation(damage=7, carry_over_injury=2,
                                             remaining_hp=5, for_dm=2)
        self.assertEqual((a["overflow_injury"], a["half_hp_injury"],
                          a["for_reduction"], a["bodypoint_loss"]), (2, 1, 2, 3))
        self.assertEqual(a["remaining_hitpoints"], 0)
        # Half of remaining HP, minimum 3 Damage; no original-HP assumption.
        for received, hp, expected in ((2, 2, 0), (3, 6, 1), (3, 7, 0)):
            a = dxd_damage.ordinary_allocation(damage=received, carry_over_injury=0,
                                                 remaining_hp=hp, for_dm=-2)
            self.assertEqual(a["half_hp_injury"], expected)
            self.assertEqual(a["for_reduction"], 0)

    def test_invalid_inputs_and_no_concern_parameter(self):
        for changes in ({"rating_dice": -1}, {"armor_rating": -1},
                        {"rating_dice": True}, {"flex": "yes"},
                        {"muscle_powered": 1}, {"nonconcern_penalty": -1}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                damage(**changes)
        with self.assertRaises(TypeError):
            damage(concern_penalty=1)
        with self.assertRaises(ValueError):
            dxd_damage.ordinary_allocation(damage=-1, carry_over_injury=0,
                                             remaining_hp=10, for_dm=1)

    def test_d04_player_facing_exact_reference(self):
        r = dxd.test(4, narrative=True, dm=4, npc_dm=3)
        self.assertEqual(r["active"]["dice"], [2, 3])
        self.assertIsNone(r["opponent"])
        self.assertEqual((r["tn"], r["active"]["score"], r["margin"], r["dof"]),
                         (10, 9, -1, 0))
        self.assertFalse(r["passed"])
        # Signed NPC DMs and converted PC penalties affect TN once.
        r = dxd.test(4, narrative=True, dm=4, npc_dm=-2,
                     npc_extra_base=1, npc_bonus=1, npc_penalty=1,
                     adversity=1, adversity_dice=1)
        self.assertEqual(r["tn"], 12)
        self.assertEqual(r["active"]["dice"], [2, 3])

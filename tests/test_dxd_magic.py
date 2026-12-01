import copy
import json
import unittest
from pathlib import Path
from age_runtime.core import dxd_character, dxd_magic, capability_book


class NativeMagicFoundationTests(unittest.TestCase):
    def setUp(self):
        self.pc = json.loads((Path(__file__).resolve().parents[1] /
                              "docs/candidates/seal-graen-character.json").read_text())["profiles"]["pc"]
        a = dxd_character.derive(self.pc["attributes"], self.pc["body"])["attributes"]
        self.pool = dxd_magic.initial_manapool(a)

    def test_graen_pool_and_read_only_quote(self):
        self.assertEqual(self.pool, {"maximum": 14, "current": 14})
        dead = {"stick": {"maximum": 10, "current": 10}}
        before = copy.deepcopy((self.pool, dead))
        quote = dxd_magic.quote_use(self.pool, dead, living_cost=1, dead_costs={"stick": 5})
        self.assertEqual((quote["available"], quote["fatigue"], quote["living_after"]), (14, 6, 13))
        self.assertEqual(quote["dead_after"], {"stick": 5})
        self.assertFalse(quote["execution_supported"])
        self.assertEqual((self.pool, dead), before)
        for args in ({"living_cost": 0}, {"living_cost": 2},
                     {"living_cost": 1, "can_exhale": False},
                     {"living_cost": 5, "vse": True, "dead_costs": {"stick": 10}},
                     {"living_cost": 1, "dead_costs": {"unknown": 1}},
                     {"living_cost": 1, "dead_costs": {"stick": 1}, "living_only": True}):
            with self.assertRaises(ValueError):
                dxd_magic.quote_use(self.pool, dead, **args)
        self.assertEqual(dxd_magic.quote_use(self.pool, {}, living_cost=7,
                                             vse=True, zedsurge=4)["cellburn"], 2)

    def test_recovery_boundaries(self):
        pool = {"maximum": 14, "current": 1}
        self.assertEqual(dxd_magic.recovery_quote(pool, 12, 0, 599), 1)
        self.assertEqual(dxd_magic.recovery_quote(pool, 12, 599, 600), 13)
        self.assertEqual(dxd_magic.recovery_quote(pool, 12, 600, 1199), 1)
        self.assertEqual(dxd_magic.recovery_quote(pool, 12, 0, 1200), 14)

    def test_capability_projection_not_execution(self):
        p = self.pc["profile"]
        before = copy.deepcopy(p)
        book = capability_book.project(p, living=self.pool)
        self.assertEqual(len([e for e in book["entries"] if e["kind"] == "spell"]), 6)
        self.assertTrue(all(not e["execution_supported"] for e in book["entries"]))
        book["living_mana"]["current"] = 0
        book["entries"].clear()
        self.assertEqual(p, before)
        self.assertEqual(self.pool["current"], 14)
        revised = copy.deepcopy(p)
        revised["utilities"]["spells"].pop()
        self.assertEqual(len(capability_book.project(revised)["entries"]),
                         len(capability_book.project(p)["entries"]) - 1)

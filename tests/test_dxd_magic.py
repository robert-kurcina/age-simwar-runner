import copy
import json
import unittest
from pathlib import Path
from age_runtime.core import dxd_character, dxd_magic, capability_book


class NativeMagicFoundationTests(unittest.TestCase):
    def setUp(self):
        self.pc = json.loads((Path(__file__).resolve().parents[1] /
                              "narrative/candidates/seal-graen-character.json").read_text())["profiles"]["pc"]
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

    def test_d11_ordinary_flow_with_connected_dead_source(self):
        # D11 arithmetic fixture; not an actual connected source or cast.
        from age_runtime.core import dxd_conditions
        attrs = dxd_character.derive(self.pc["attributes"], self.pc["body"])["attributes"]
        concerns = dxd_conditions.initial(attrs)
        living = {"maximum": 14, "current": 4}
        dead = {"reviewed_store": {"maximum": 6, "current": 6}}
        before = copy.deepcopy((living, dead, concerns))
        result = dxd_magic.invoke_ordinary(living, dead, concerns, 0,
            base_ap=2, spell_level=1, flow=1, living_cost=1,
            dead_costs={"reviewed_store": 1})
        self.assertEqual(result["payment"], {"living": 1, "dead": {"reviewed_store": 1},
            "total": 2, "fatigue": 2, "rads": 1, "cellburn": 0})
        self.assertEqual((result["living"]["current"], result["dead"]["reviewed_store"]["current"],
                          result["concerns"]["fatigue"], result["rads"], result["ap"]),
                         (3, 5, 2, 1, 1))
        self.assertFalse(result["delay"])
        self.assertFalse(result["effect_resolved"])
        self.assertEqual((living, dead, concerns), before)
        # The sources contain ten points together, but the available index is six.
        with self.assertRaisesRegex(ValueError, "Available Mana Index"):
            dxd_magic.quote_use(living, dead, living_cost=1,
                                dead_costs={"reviewed_store": 6})
        self.assertEqual((living, dead, concerns), before)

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


    def test_ordinary_invocation_transition_and_repeat(self):
        from age_runtime.core import dxd_conditions
        a = dxd_character.derive(self.pc["attributes"], self.pc["body"])["attributes"]
        concerns = dxd_conditions.initial(a)
        dead = {"stick": {"maximum": 10, "current": 10}}
        before = copy.deepcopy((self.pool, dead, concerns))
        args = dict(base_ap=3, spell_level=2, flow=2, living_cost=1,
                    dead_costs={"stick": 2}, zedsurge=4)
        first = dxd_magic.invoke_ordinary(self.pool, dead, concerns, 0, **args)
        second = dxd_magic.invoke_ordinary(first["living"], first["dead"],
                                           first["concerns"], first["rads"], **args)
        self.assertEqual(first["payment"], second["payment"])
        self.assertEqual((second["living"]["current"], second["dead"]["stick"]["current"],
                          second["concerns"]["fatigue"], second["rads"]), (12, 6, 6, 2))
        self.assertEqual(first["ap"], 1)
        self.assertFalse(first["delay"])
        self.assertFalse(first["effect_resolved"])
        self.assertEqual((self.pool, dead, concerns), before)

    def test_invocation_rejection_and_delay(self):
        from age_runtime.core import dxd_conditions
        a = dxd_character.derive(self.pc["attributes"], self.pc["body"])["attributes"]
        concerns = dxd_conditions.initial(a)
        before = copy.deepcopy((self.pool, concerns))
        for args in (dict(base_ap=3, spell_level=2, flow=3, living_cost=4, vse=True),
                     dict(base_ap=3, spell_level=2, flow=1, living_cost=1),
                     dict(base_ap=3, spell_level=2, flow=2, living_cost=3, vse=True, zedsurge=0)):
            with self.assertRaises(ValueError):
                dxd_magic.invoke_ordinary(self.pool, {}, concerns, 0, **args)
        self.assertEqual((self.pool, concerns), before)
        result = dxd_magic.invoke_ordinary(self.pool, {}, concerns, 0,
                                           base_ap=2, spell_level=2, flow=2,
                                           living_cost=3, vse=True, zedsurge=4)
        self.assertEqual(result["ap"], 0)
        self.assertTrue(result["delay"])

    def test_nonuse_transition_partition_invariance(self):
        pool = {"maximum": 14, "current": 1}
        first = dxd_magic.advance_nonuse(pool, 12, 0, 599)
        second = dxd_magic.advance_nonuse(first["living"], 12, first["nonuse_seconds"], 1)
        self.assertEqual(second, dxd_magic.advance_nonuse(pool, 12, 0, 600))
        self.assertEqual(second["living"]["current"], 13)
        self.assertEqual(pool["current"], 1)


    def test_opt_in_session_mana_and_projection_replay(self):
        from unittest.mock import patch
        from age_runtime.mythos import mythos, projections
        story, rules = mythos.load("boothbay")
        # Synthetic integration fixture only, not a registered Sarna Len adventure.
        # Retain existing reviewed activity/actions to exercise shared clock.
        story, rules = copy.deepcopy(story), copy.deepcopy(rules)
        baseline = mythos._initial("boothbay", 42, story, rules)
        self.assertNotIn("magic", baseline["dxd"])
        rules["native_magic"] = True
        with self.assertRaises(ValueError):
            mythos._initial("boothbay", 42, story, rules)
        rules["setting"] = "Sarna Len"
        pc = rules["dxd"]["character_profiles"]["pc"]
        pc["utilities"]["spells"] = copy.deepcopy(self.pc["profile"]["utilities"]["spells"])
        # Use an actual eligible affinity, never a neutral compatibility ZED.
        body = rules["dxd"]["body_profiles"]["pc"]
        body["affinity"] = max(dxd_character.CRITICAL[body["trade"]],
                               key=lambda k: body["attribute_rolls"][k])
        with patch.object(mythos, "load", side_effect=lambda sid: (copy.deepcopy(story), copy.deepcopy(rules))):
            state = mythos.initial("boothbay", 42)
            self.assertEqual(state["dxd"]["magic"]["living"],
                             dxd_magic.initial_manapool(state["dxd"]["attributes"]))
            mythos.verify(state)
            public = mythos.view(state)
            self.assertEqual(len([e for e in public["capability_book"]["entries"]
                                  if e["kind"] == "spell"]), 6)
            self.assertEqual(public["capability_book"]["living_mana"],
                             state["dxd"]["magic"]["living"])
            before = copy.deepcopy(state)
            public["capability_book"]["entries"].clear()
            self.assertEqual(state, before)
            # Advance a legal ordinary action and replay the same elapsed interval.
            action = next(a["id"] for a in mythos.options(state, rules)
                          if a["duration_seconds"] > 0 and not a.get("test"))
            advanced = mythos.step(state, action)
            self.assertGreater(advanced["dxd"]["magic"]["nonuse_seconds"], 0)
            mythos.verify(advanced)
            corrupted = copy.deepcopy(advanced)
            corrupted["dxd"]["magic"]["living"]["current"] -= 1
            with self.assertRaises(ValueError):
                mythos.verify(corrupted)
            # A deliberately depleted unit fixture exercises recovery only;
            # it is not presented as a replayable magical expenditure.
            depleted = copy.deepcopy(before)
            depleted["dxd"]["magic"]["living"]["current"] = 0
            mythos.activity_segment(depleted, rules, 600, "active")
            self.assertEqual(depleted["dxd"]["magic"]["living"]["current"],
                             min(depleted["dxd"]["attributes"]["SIZ"],
                                 depleted["dxd"]["magic"]["living"]["maximum"]))
            self.assertNotIn("magic", baseline["dxd"])

import unittest
import copy
from age_runtime.mythos import mythos
from age_runtime.core import dxd_character as c

class DXDCharacterTests(unittest.TestCase):
    def test_table_and_derived_values(self):
        raw = dict.fromkeys(c.ROLLED, 7)
        body = {"stature": 50, "build": 50, "trade": "Service",
                "affinity": "INT", "attribute_rolls": dict(raw, INT=10)}
        p = c.derive(raw, body)
        self.assertEqual((p["height_inches"], p["weight_pounds"], p["attributes"]["SIZ"]), (71, 166, 12))
        self.assertEqual((p["walk"], p["jog"], p["run"]), (6, 9, 10))
        self.assertEqual(p["attributes"]["ZED"], 10)
        self.assertEqual(p["resistance"], 19)
        self.assertEqual(c.HEIGHT_WEIGHT[52], (74, 191, 13))
        with self.assertRaises(ValueError):
            c.derive(dict(raw, MOV=7), body)
        with self.assertRaises(ValueError):
            c.derive(raw, dict(body, affinity="POW"))

    def test_physical_properties(self):
        raw = dict.fromkeys(c.ROLLED, 7)
        p = c.derive(raw, {"stature": 50, "build": 50, "trade": "Service",
                            "affinity": "INT", "attribute_rolls": raw})
        physical = p["physical"]
        self.assertEqual(physical["basic_burden"], {"lift": 6, "shoulder": 3, "carry": 0})
        self.assertEqual(physical["maximum_burden"], {"lift": 11, "shoulder": 8, "carry": 5})
        self.assertEqual(physical["gasp_limit_turns"], 40)
        self.assertEqual(physical["sleep_limit_hours"], 45)
        self.assertEqual(physical["base_hitpoints"], 12)
        self.assertIsNone(physical["bodypoints"])


    def test_bound_sheet_and_executable_values_cannot_disagree(self):
        story, rules = mythos.load("boothbay")
        c.validate_profile_bindings(rules["dxd"])
        for edit in (
            lambda d: d["skills"].update(Investigate=99),
            lambda d: d["character_profiles"]["pc"]["intrinsics"].update(attribute_profile="eleanor"),
            lambda d: d["character_profiles"]["eleanor"]["intrinsics"].update(trade="Warrior"),
            lambda d: d["character_profiles"]["pc"]["proficiencies"]["skill_sources"].pop("Grit"),
            lambda d: d["character_profiles"]["pc"]["intrinsics"].update(professional_rank=10),
        ):
            bad = copy.deepcopy(rules)
            edit(bad["dxd"])
            with self.assertRaises(ValueError):
                mythos._initial("boothbay", 42, story, bad)

    def test_native_context_private_scoped_and_current(self):
        for sid in ("boothbay", "castine", "ram-island"):
            with self.subTest(sid=sid):
                state = mythos.initial(sid, 42)
                before = copy.deepcopy(state)
                gm = mythos.gm_context(state)["referee"]
                context = gm["native_character_context"]
                self.assertEqual(context["pc"]["skills"], state["dxd"]["skills"])
                self.assertEqual(context["pc"]["attributes"], state["dxd"]["attributes"])
                self.assertEqual(context["pc"]["profile_status"],
                                 "curated-bound" if sid == "boothbay" else "authored-mechanical-only")
                self.assertEqual(set(context["participants"]), {n["id"] for n in gm["participants"]})
                self.assertEqual(context, mythos.gm_context(state, compact=True)["referee"]["native_character_context"])
                self.assertNotIn("native_character_context", mythos.view(state))
                self.assertEqual(before, state)
                context["pc"]["skills"].clear()
                self.assertEqual(before, state)

import unittest
import copy
from age_runtime.mythos import mythos
from age_runtime.core import dxd_character as c

class DXDCharacterTests(unittest.TestCase):
    def test_last_dry_road_candidate_native_bindings_and_floors(self):
        import json
        from pathlib import Path
        from age_runtime.core import dxd_conditions, dxd_psychology
        path = Path(__file__).resolve().parents[1] / "narrative/candidates/last-dry-road-characters.json"
        candidate = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(candidate["date"], "1927-10-24")
        self.assertTrue(candidate["intrinsic_psychology"])
        self.assertTrue(candidate["voluntary_emphasis"])
        for pivoton in ("maintenance", "relief"):
            selected = {"pc": copy.deepcopy(candidate["profiles"][pivoton])}
            selected.update({k: copy.deepcopy(candidate["profiles"][k])
                             for k in ("foreperson", "assistant", "resident")})
            for ident, item in selected.items():
                item["profile"]["intrinsics"]["attribute_profile"] = ident
                item["profile"]["properties"]["body_profile"] = ident
            cfg = {"character_profiles": {k: v["profile"] for k, v in selected.items()},
                   "body_profiles": {k: v["body"] for k, v in selected.items()},
                   "skills": selected["pc"]["profile"]["proficiencies"]["skills"],
                   "traits": selected["pc"]["profile"]["proficiencies"]["traits"]}
            c.validate_profile_bindings(cfg)
            for ident, item in selected.items():
                with self.subTest(pivoton=pivoton, actor=ident):
                    body = c.derive(item["attributes"], item["body"])
                    concerns = dxd_conditions.initial(body["attributes"])
                    dxd_psychology.initialize_intrinsic(
                        concerns, item["profile"]["proficiencies"]["traits"])
                    self.assertEqual(concerns["min_stress"], item["expected_intrinsic_min_stress"])
                    self.assertEqual(concerns["stress"], concerns["min_stress"])
                    dxd_conditions.add(concerns, stress=10)
                    dxd_conditions.recover(concerns, 180, safe=True, restful=True)
                    self.assertEqual(concerns["stress"], concerns["min_stress"])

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

    def test_current_human_signed_final_attributes_and_original_rolls(self):
        raw = dict.fromkeys(c.ROLLED, 7)
        raw.update(INT=10, KNO=9)
        adjusted = dict(raw, INT=-5, KNO=40, FOR=-4, POW=-6)
        body = {"stature": 50, "build": 50, "trade": "Academic",
                "affinity": "INT", "attribute_rolls": raw, "zed_adjustment": -15}
        p = c.derive(adjusted, body, property_rules=c.CURRENT_HUMAN_RULES)
        self.assertEqual(p["attributes"]["ZED"], -5)
        self.assertEqual(p["attributes"]["KNO"], 40)
        self.assertEqual(p["affinity"], "INT")
        self.assertEqual(p["attribute_rolls"], raw)
        self.assertEqual(p["physical"]["gasp_limit_turns"], 1)
        self.assertEqual(p["physical"]["sleep_limit_hours"], 10)
        with self.assertRaises(ValueError):
            c.derive(adjusted, body)
        with self.assertRaises(ValueError):
            c.derive(adjusted, dict(body, attribute_rolls=dict(raw, POW=-1)),
                     property_rules=c.CURRENT_HUMAN_RULES)
        with self.assertRaises(ValueError):
            c.derive(adjusted, dict(body, affinity="KNO"), property_rules=c.CURRENT_HUMAN_RULES)
        self.assertEqual(c.current_human_gasp_limit_turns(40), 6000)
        self.assertEqual(c.current_human_sleep_limit_hours(40), 33)

    def test_current_zed_all_age_groups_and_independent_adjustments(self):
        raw = dict.fromkeys(c.ROLLED, 7)
        raw.update(INT=10, KNO=9)
        adjusted = dict(raw, INT=-5, KNO=40)
        body = {"stature": 50, "build": 50, "trade": "Academic",
                "attribute_rolls": raw, "zed_rules": c.CURRENT_ZED_RULES,
                "zed_purchased_increase": 2, "zed_other_adjustment": -1}
        expected = {"Infant": -15, "Toddler": -12, "Child": -9, "Youth": -6,
                    "Early Teen": -3, "Teenager": -2, "Young Adult": -1,
                    "Adult": 0, "Mature": 0, "Middle Age": 0, "Elder": 1,
                    "Aged": 2, "Venerable": 3}
        self.assertEqual(c.ZED_AGE_MODIFIERS, expected)
        for group, modifier in expected.items():
            with self.subTest(group=group):
                source = dict(body, age_group=group)
                before = copy.deepcopy(source)
                result = c.derive(adjusted, source, affinity_optional=True,
                                  property_rules=c.CURRENT_HUMAN_RULES)
                self.assertEqual(result["affinity"], "INT")
                self.assertEqual(result["attributes"]["ZED"], 11 + modifier)
                self.assertEqual(result["zed_rules"], c.CURRENT_ZED_RULES)
                self.assertEqual(result["zed_provenance"], {
                    "critical_trade": "Academic", "attribute_roll": 10,
                    "age_group": group, "age_modifier": modifier,
                    "purchased_increase": 2, "other_adjustment": -1})
                self.assertEqual(result["attribute_rolls"], raw)
                self.assertEqual(source, before)

    def test_current_zed_trade_reroll_and_tie_choice(self):
        raw = dict.fromkeys(c.ROLLED, 7)
        raw.update(INT=10, KNO=9, REF=12, STR=11)
        body = {"stature": 50, "build": 50, "trade": "Academic",
                "attribute_rolls": raw, "age_group": "Elder",
                "zed_rules": c.CURRENT_ZED_RULES, "zed_purchased_increase": 2,
                "zed_other_adjustment": -1}
        def derive(**changes):
            return c.derive(raw, dict(body, **changes), affinity_optional=True,
                            property_rules=c.CURRENT_HUMAN_RULES)
        first = derive(affinity="INT")
        self.assertEqual(first["attributes"]["ZED"], 12)
        self.assertEqual(derive(trade=None)["affinity"], "REF")
        self.assertEqual(derive(trade="Default")["attributes"]["ZED"], 14)
        self.assertEqual(derive(trade="Warrior")["affinity"], "STR")
        rerolled = derive(attribute_rolls=dict(raw, KNO=13))
        self.assertEqual(rerolled["affinity"], "KNO")
        self.assertEqual(rerolled["attributes"]["ZED"], 15)
        self.assertEqual(rerolled["zed_provenance"]["purchased_increase"], 2)
        tied = dict(raw, KNO=10)
        with self.assertRaises(ValueError):
            derive(attribute_rolls=tied)
        for choice in ("INT", "KNO"):
            selected = derive(attribute_rolls=tied, affinity=choice)
            self.assertEqual(selected["affinity"], choice)
            self.assertEqual(selected["attributes"]["ZED"], 12)
        with self.assertRaises(ValueError):
            derive(affinity="INT", trade="Warrior")
        with self.assertRaises(ValueError):
            derive(affinity="INT", attribute_rolls=dict(raw, KNO=13))

    def test_current_zed_validation_and_legacy_record_shape(self):
        raw = dict.fromkeys(c.ROLLED, 7)
        legacy = {"stature": 50, "build": 50, "trade": "Service",
                  "attribute_rolls": raw}
        before = c.derive(raw, legacy, affinity_optional=True)
        self.assertEqual(before["attributes"]["ZED"], 7)
        self.assertIsNone(before["affinity"])
        self.assertNotIn("zed_rules", before)
        self.assertNotIn("zed_provenance", before)
        current = dict(legacy, zed_rules=c.CURRENT_ZED_RULES,
                       age_group="Adult", affinity="INT")
        for changes in (
                {"zed_rules": None}, {"zed_rules": "unknown"},
                {"age_group": None}, {"age_group": "unknown"},
                {"trade": "unknown"}, {"affinity": None},
                {"zed_purchased_increase": -1}, {"zed_purchased_increase": True},
                {"zed_other_adjustment": 1.5}, {"zed_adjustment": 0}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                c.derive(raw, dict(current, **changes), affinity_optional=True,
                         property_rules=c.CURRENT_HUMAN_RULES)
        with self.assertRaises(ValueError):
            c.derive(raw, current)
        with self.assertRaises(ValueError):
            c.derive(raw, dict(legacy, zed_purchased_increase=1), affinity_optional=True)
        self.assertEqual(c.derive(raw, legacy, affinity_optional=True), before)

    def test_current_zed_initialization_preserves_legacy_scenario(self):
        story, rules = mythos.load("boothbay")
        baseline = mythos._initial("boothbay", 42, story, rules)
        revised = copy.deepcopy(rules)
        cfg = revised["dxd"]
        body = cfg["body_profiles"]["pc"]
        body.pop("zed_adjustment", None)
        background = cfg["character_profiles"]["pc"]["background"]
        group = background.get("age_group", "Adult")
        critical = c.CRITICAL[body["trade"]]
        rolls = body["attribute_rolls"]
        affinity = max(critical, key=rolls.__getitem__)
        body.update(zed_rules=c.CURRENT_ZED_RULES, age_group=group,
                    property_rules=c.CURRENT_HUMAN_RULES, affinity=affinity,
                    zed_purchased_increase=1)
        state = mythos._initial("boothbay", 42, story, revised)
        expected = rolls[affinity] + c.ZED_AGE_MODIFIERS[group] + 1
        self.assertEqual(state["dxd"]["attributes"]["ZED"], expected)
        self.assertEqual(state["dxd"]["body"]["zed_provenance"]["purchased_increase"], 1)
        self.assertEqual(state["dxd"]["body"]["affinity"], affinity)
        self.assertNotEqual(state["source"], baseline["source"])
        self.assertEqual(mythos._initial("boothbay", 42, story, rules), baseline)
        background["age_group"] = "Infant" if group != "Infant" else "Adult"
        with self.assertRaisesRegex(ValueError, "Age Group/body mismatch"):
            c.validate_profile_bindings(cfg)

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


    def test_optional_fear_affinity_and_approved_trade_sets(self):
        raw = dict.fromkeys(c.ROLLED, 7)
        raw.update(INT=9, KNO=10, PRE=12)
        for trade in ("Academic", "Artisan", "Bureaucrat", "Politician", "Service"):
            with self.subTest(trade=trade):
                self.assertEqual(c.CRITICAL[trade], ("INT", "KNO", "POW"))
                body = {"stature": 50, "build": 50, "trade": trade,
                        "attribute_rolls": raw}
                p = c.derive(raw, body, affinity_optional=True)
                self.assertIsNone(p["affinity"])
                self.assertEqual(p["attributes"]["ZED"], 7)
                with self.assertRaises(ValueError):
                    c.derive(raw, body)
                explicit = dict(body, affinity="KNO")
                self.assertEqual(c.derive(raw, explicit),
                                 c.derive(raw, explicit, affinity_optional=True))
                self.assertEqual(c.derive(raw, explicit)["attributes"]["ZED"], 10)
                with self.assertRaises(ValueError):
                    c.derive(raw, dict(body, affinity="PRE"), affinity_optional=True)

    def test_fear_initialization_accepts_missing_affinity_without_changing_legacy(self):
        story, rules = mythos.load("castine")
        self.assertEqual(rules["setting"], "Fear!")
        baseline = mythos._initial("castine", 42, story, rules)
        revised = copy.deepcopy(rules)
        for body in revised["dxd"]["body_profiles"].values():
            body.pop("affinity", None)
        state = mythos._initial("castine", 42, story, revised)
        self.assertIsNone(state["dxd"]["body"]["affinity"])
        self.assertEqual(state["dxd"]["attributes"]["ZED"], 7)
        for key, value in baseline["dxd"]["attributes"].items():
            if key != "ZED":
                self.assertEqual(state["dxd"]["attributes"][key], value)
        for profile in state["npcs"].values():
            self.assertIsNone(profile["body"]["affinity"])
            self.assertEqual(profile["dxd_attributes"]["ZED"], 7)
        self.assertEqual(baseline, mythos._initial("castine", 42, story, rules))
        with self.assertRaises(ValueError):
            mythos._initial("castine", 42, story, dict(revised, setting="Sarna Len"))


    def test_versioned_human_properties_and_legacy_replay(self):
        from age_runtime.core import dxd_conditions
        raw = dict.fromkeys(c.ROLLED, 7)
        body = {"stature": 50, "build": 50, "trade": "Wizard",
                "affinity": "INT", "attribute_rolls": raw, "pml": 1}
        current = c.derive(raw, body, property_rules="human-2026-11-30")
        legacy = c.derive(raw, body)
        self.assertEqual(current["physical"]["sleep_limit_hours"], 16)
        self.assertEqual(current["physical"]["gasp_limit_turns"], 38)
        self.assertEqual(legacy["physical"]["sleep_limit_hours"], 45)
        self.assertEqual(legacy["physical"]["gasp_limit_turns"], 40)
        self.assertEqual(c.human_sleep_limit_hours(19, 2, 1), 19)
        self.assertEqual(c.human_gasp_limit_turns(1), 1)
        self.assertEqual(c.manapool_index(7, 12), 10)
        attrs = current["attributes"]
        concerns = dxd_conditions.initial(attrs)
        clock = dxd_conditions.activity_initial(attrs, 16 * 3600,
                                                 property_rules="human-2026-11-30")
        dxd_conditions.advance_activity(concerns, clock, 3599, "active", attributes=attrs)
        self.assertEqual(concerns["weariness"], 0)
        dxd_conditions.advance_activity(concerns, clock, 1, "active", attributes=attrs)
        self.assertEqual(concerns["weariness"], 1)
        story, rules = mythos.load("boothbay")
        original = mythos.initial("boothbay", 42)
        self.assertNotIn("property_rules", original["dxd"]["activity"])
        mythos.verify(original)
        revised = copy.deepcopy(rules)
        revised["dxd"]["body_profiles"]["pc"]["property_rules"] = "human-2026-11-30"
        state = mythos._initial("boothbay", 42, story, revised)
        self.assertNotEqual(original["source"], state["source"])
        self.assertEqual(state["dxd"]["body"]["physical"]["sleep_limit_hours"],
                         c.human_sleep_limit_hours(state["dxd"]["attributes"]["FOR"]))
        self.assertEqual(state["dxd"]["activity"]["property_rules"], "human-2026-11-30")
        self.assertEqual(original, mythos.initial("boothbay", 42))

    def test_explicit_zed_adjustment_preserves_original_affinity(self):
        raw = dict.fromkeys(c.ROLLED, 7)
        raw.update(INT=11, KNO=10)
        adjusted = dict(raw, INT=16, KNO=13)
        body = {"stature": 50, "build": 50, "trade": "Wizard",
                "affinity": "INT", "attribute_rolls": raw, "pml": 4}
        baseline = c.derive(adjusted, body)
        self.assertEqual(baseline["attributes"]["ZED"], 11)
        for offset in (-1, 0, 2):
            derived = c.derive(adjusted, dict(body, zed_adjustment=offset))
            self.assertEqual(derived["attributes"]["ZED"], 11 + offset)
            self.assertEqual(derived["attribute_rolls"], raw)
            self.assertEqual(derived["affinity"], "INT")
            self.assertEqual(c.manapool_index(derived["attributes"]["ZED"],
                                             derived["attributes"]["SIZ"]), 14 + offset)
        for offset in (True, 1.5, -11):
            with self.assertRaises(ValueError):
                c.derive(adjusted, dict(body, zed_adjustment=offset))
        with self.assertRaises(ValueError):
            c.derive(adjusted, dict(body, affinity=None, zed_adjustment=1), affinity_optional=True)
        self.assertEqual(c.derive(adjusted, body), baseline)

    def test_seal_graen_candidate_binding_and_creation_arithmetic(self):
        import json
        from pathlib import Path
        from age_runtime.core import dxd
        candidate = json.loads((Path(__file__).resolve().parents[1] /
                                "narrative/candidates/seal-graen-character.json").read_text())
        pc = candidate["profiles"]["pc"]
        profile = pc["profile"]
        proficiency = profile["proficiencies"]
        cfg = {"character_profiles": {"pc": profile}, "body_profiles": {"pc": pc["body"]},
               "skills": proficiency["skills"], "traits": proficiency["traits"]}
        c.validate_profile_bindings(cfg)
        self.assertEqual(sorted(pc["body"]["attribute_rolls"].values()), [5, 6, 7, 8, 8, 9, 10, 11, 11])
        derived = c.derive(pc["attributes"], pc["body"], property_rules=pc["body"]["property_rules"])
        self.assertEqual(derived["attributes"]["ZED"], 11)
        self.assertEqual(c.manapool_index(11, derived["attributes"]["SIZ"]), 14)
        self.assertEqual(derived["physical"]["bodypoints"], 11)
        self.assertEqual(derived["physical"]["base_hitpoints"], 30)
        spells = profile["utilities"]["spells"]
        self.assertEqual(len({spell["name"] for spell in spells}), 6)
        self.assertEqual(sum(spell["level"] for spell in spells),
                         dxd.attribute_dm(pc["attributes"]["INT"]) + 3)
        review = candidate["review"]
        self.assertEqual(sum(p["im"] * p["level"] for p in review["purchases"]), 65)
        for purchase in review["purchases"]:
            self.assertEqual(proficiency["skills"][purchase["skill"]], purchase["level"])
        self.assertGreaterEqual(proficiency["skills"]["Investigate"], 2)
        self.assertGreaterEqual(proficiency["skills"]["Lore > Magic"], 2)
        self.assertTrue(review["unresolved"])


    def test_seal_native_profile_and_opt_in_pml_concerns(self):
        import json
        from pathlib import Path
        from age_runtime.core import dxd_conditions
        root = Path(__file__).resolve().parents[1] / "narrative/candidates"
        candidate = json.loads((root / "seal-graen-character.json").read_text())["profiles"]["pc"]
        rules = json.loads((root / "seal-rules-candidate.json").read_text())
        story = json.loads((root / "seal-story-candidate.json").read_text())["story_config"]
        self.assertEqual(candidate["attributes"], rules["dxd"]["attributes"])
        self.assertEqual(candidate["body"], rules["dxd"]["body_profiles"]["pc"])
        self.assertEqual(candidate["profile"], rules["dxd"]["character_profiles"]["pc"])
        state = mythos._initial("seal-candidate", 42, story, rules)
        pc = state["dxd"]
        base = dxd_conditions.capacities(pc["attributes"])
        self.assertEqual(pc["concerns"]["capacity"], dict(base,
            endurance=base["endurance"]+2, resilience=base["resilience"]+2,
            recovery_rate=base["recovery_rate"]+1))
        self.assertIn("drama", pc)
        self.assertEqual(pc["favor"], rules["dxd"]["favor"]["initial"])

    def test_current_ordered_gaits_and_sprint(self):
        self.assertEqual(c.movement_gaits(60, 1), (8, 11, 14))
        self.assertEqual(c.movement_gaits(30, 2), (6, 9, 13))
        self.assertEqual(c.movement_gaits(50, 0, sprint=3), (7, 10, 16))
        self.assertEqual(c.movement_gaits(50, -3, mov_adjustment=-2), (7, 8, 9))
        self.assertEqual(c.movement_gaits(50, 0, somaform_move=2), (9, 12, 15))
        self.assertEqual(c.movement_gaits(50, -8, mov_adjustment=-5), (4, 5, 6))
        raw = dict.fromkeys(c.ROLLED, 7)
        body = {"stature": 50, "build": 50, "trade": "Service",
                "affinity": "INT", "attribute_rolls": raw}
        legacy = c.derive(raw, body)
        prof = {"skills": {"Sprint": 3}, "traits": {"Sprint X > Bipedal": 3}}
        derived = c.derive(raw, body, property_rules=c.CURRENT_HUMAN_RULES,
                           proficiencies=prof)
        self.assertEqual((derived["walk"], derived["jog"], derived["run"]), (7, 10, 14))
        self.assertEqual(derived["attributes"]["MOV"], 14)
        self.assertEqual(c.derive(raw, body, proficiencies=prof), legacy)
        with self.assertRaises(ValueError):
            c.derive(raw, body, property_rules=c.CURRENT_HUMAN_RULES,
                     proficiencies={"traits": {"Sprint": 10}})

    def test_current_human_limits_and_activity_clock(self):
        from age_runtime.core import dxd_conditions
        for fort, turns in ((1, 1), (4, 1), (7, 3), (10, 6),
                            (13, 12), (16, 25), (19, 50)):
            self.assertEqual(c.current_human_gasp_limit_turns(fort), turns)
        self.assertEqual(c.human_gasp_limit_turns(7), 38)
        raw = dict.fromkeys(c.ROLLED, 7)
        body = {"stature": 50, "build": 50, "trade": "Wizard",
                "affinity": "INT", "attribute_rolls": raw}
        current = c.derive(raw, body, property_rules=c.CURRENT_HUMAN_RULES,
                           proficiencies={"traits": {"v-Infatigible": 3}})
        self.assertEqual(current["physical"]["gasp_limit_turns"], 3)
        self.assertEqual(current["physical"]["sleep_limit_hours"], 26)
        attrs = current["attributes"]
        concerns = dxd_conditions.initial(attrs)
        clock = dxd_conditions.activity_initial(attrs, property_rules=c.CURRENT_HUMAN_RULES,
                                                infatigible=3)
        self.assertEqual(clock["limit_seconds"], 26 * 3600)
        concerns["stress"] = concerns["capacity"]["resilience"]
        concerns["weariness"] = concerns["capacity"]["endurance"]
        dxd_conditions.refresh_sleep_limit(concerns, clock, attrs)
        self.assertEqual(clock["limit_seconds"], 24 * 3600)
        with self.assertRaises(ValueError):
            c.current_human_sleep_limit_hours(7, infatigible=10)

    def test_current_profile_initialization_preserves_historical_selection(self):
        story, rules = mythos.load("boothbay")
        baseline = mythos.initial("boothbay", 42)
        revised = copy.deepcopy(rules)
        revised["dxd"]["body_profiles"]["pc"]["property_rules"] = c.CURRENT_HUMAN_RULES
        state = mythos._initial("boothbay", 42, story, revised)
        self.assertNotEqual(baseline["source"], state["source"])
        pc = state["dxd"]
        self.assertEqual(pc["attributes"]["MOV"], pc["body"]["run"])
        self.assertLess(pc["body"]["walk"], pc["body"]["jog"])
        self.assertLess(pc["body"]["jog"], pc["body"]["run"])
        self.assertEqual(pc["body"]["physical"]["gasp_limit_turns"],
                         c.current_human_gasp_limit_turns(pc["attributes"]["FOR"]))
        self.assertEqual(pc["activity"]["property_rules"], c.CURRENT_HUMAN_RULES)
        self.assertEqual(pc["activity"]["limit_seconds"],
                         pc["body"]["physical"]["sleep_limit_hours"] * 3600)
        self.assertEqual(mythos.initial("boothbay", 42), baseline)
        mythos.verify(baseline)

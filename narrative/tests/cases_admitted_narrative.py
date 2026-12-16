"""Admission: actual catalog and loader, no patched scenario source."""
import copy
import json
import unittest
from pathlib import Path
from age_runtime.mythos import mythos, game
from age_runtime.core.scenario_profile import profile


class AdmittedNarrativeTests(unittest.TestCase):
    def test_actual_catalog_and_replay(self):
        catalog = {x["id"]: x for x in game.catalog()}
        fear = {x["id"] for x in catalog["mythos"]["scenarios"]}
        self.assertTrue({"boothbay-integrated","ram-island-revised","castine-revised",
                         "last-dry-road","last-dry-road-relief"} <= fear)
        self.assertFalse({"ram-island","castine","boothbay"} & fear)
        for sid in ("boothbay-integrated","ram-island-revised","castine-revised",
                    "last-dry-road","last-dry-road-relief","seal-beneath-city"):
            with self.subTest(sid=sid):
                state = mythos.initial(sid,17)
                mythos.verify(state)
                before = copy.deepcopy(state)
                mythos.gm_context(state,compact=True)
                self.assertEqual(state,before)
        for sid in ("ram-island","castine","boothbay"):
            mythos.verify(mythos.initial(sid,17))
        self.assertEqual(profile("sarna-len","seal-beneath-city")["conclusion"]["metrics"],[])

    def test_materialization_matches_reviewed_inputs(self):
        root = Path(__file__).resolve().parents[2] / "narrative/candidates"
        for sid, name in (("ram-island-revised","ram-island-displacement.json"),
                          ("castine-revised","castine-institutional-displacement.json")):
            candidate = json.loads((root/name).read_text())
            story,rules = mythos.load(sid)
            self.assertEqual(story,candidate["story"]["story_config"])
            self.assertEqual(rules,candidate["rules"])
        candidate = json.loads((root/"last-dry-road-configuration.json").read_text())
        for a in candidate["rules"]["actions"]:
            if a["id"] == "accept_mercer_support":
                a.pop("ameliorative",None)
        # Reviewed Phase III Walter-only repair; retain frozen candidate and Ruth.
        action = next(a for a in candidate["rules"]["actions"] if a["id"] == "assist_household")
        action["test"]["skill"] = "Discipline"
        action["label"] = "Discuss manageable departure arrangements with Edith calmly"
        self.assertEqual(mythos.load("last-dry-road"),(candidate["story"]["story_config"],candidate["rules"]))
        from tests.test_last_dry_road_candidate import relief_candidate
        self.assertEqual(mythos.load("last-dry-road-relief"),relief_candidate())
        self.assertEqual(mythos.load("seal-beneath-city"),(
            json.loads((root/"seal-story-candidate.json").read_text())["story_config"],
            json.loads((root/"seal-rules-candidate.json").read_text())))

    def test_registered_terminal_paths(self):
        for sid in ("ram-island-revised","castine-revised","last-dry-road","last-dry-road-relief"):
            with self.subTest(sid=sid):
                state = mythos.step(mythos.initial(sid,17),"depart")
                self.assertEqual(state["ending"]["reason"],"depart")
                mythos.verify(state)
        state = mythos.initial("seal-beneath-city",42)
        for action in ("accept_survey","inspect_seal","inspect_gallery","complete_survey"):
            state = mythos.step(state,action)
        self.assertEqual(state["resources"]["silver_pieces"],10)
        mythos.verify(state)


    def test_walter_household_reassurance_uses_owned_skill(self):
        successes = failures = 0
        for seed in range(1, 41):
            state = mythos.initial("last-dry-road", seed)
            state = mythos.step(state, "ask_edith")
            self.assertNotIn("Persuade", state["dxd"]["skills"])
            self.assertEqual(state["dxd"]["skills"]["Discipline"], 1)
            before = copy.deepcopy(state)
            with self.assertRaises(ValueError):
                mythos.step(state, "assist_household", {"action": "assist_household",
                    "approach": "invented_skill", "intent": "Invent a proficiency"})
            self.assertEqual(state, before)
            state = mythos.step(state, "assist_household")
            self.assertNotIn("edith_arrival_confirmed", state["flags"])
            if "household_departure_agreed" in state["flags"]:
                successes += 1
                state = mythos.step(state, "help_edith_prepare")
                self.assertIn("edith_belongings_prepared", state["flags"])
            else:
                failures += 1
                self.assertNotIn("edith_belongings_prepared", state["flags"])
            mythos.verify(state)
            if successes and failures:
                break
        self.assertGreater(successes, 0)
        self.assertGreater(failures, 0)
        _, rules = mythos.load("last-dry-road-relief")
        self.assertEqual(next(a for a in rules["actions"] if a["id"] == "assist_household")["test"]["skill"], "Persuade")

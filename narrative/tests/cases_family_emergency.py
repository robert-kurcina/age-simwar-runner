"""P1b prospective family-emergency configuration; controlled checks, not gameplay."""
import json
import unittest
from unittest.mock import patch

from age_runtime.mythos import admission, events, mythos, pivoton_experience, crucible_drive
from tests.test_demeanor_review import fact, review

SID = "water-at-ediths-door"
BASE = "last-dry-road-relief-s24-dxd-fear"


class FamilyEmergencyTests(unittest.TestCase):
    def test_opening_relationships_native_baseline_and_replay(self):
        _, rules = mythos.load(SID)
        admission.validate_native_baseline(rules)
        state = mythos.initial(SID, 42)
        self.assertEqual(state["relationships"], {"foreperson": -2, "assistant": 0,
                                                   "resident": 2, "daughter": 3})
        self.assertEqual(state["dxd"]["hitpoints"]["capacity"], 17)
        self.assertEqual(state["dxd"]["injury"]["capacity"], 11)
        self.assertIn("workroom_flood", rules["clock_response_windows"])
        old = mythos.initial(BASE, 42)
        self.assertEqual(old["relationships"], {k: 0 for k in state["relationships"]})
        self.assertNotEqual(old["source"], state["source"])
        mythos.verify(old)
        mythos.verify(state)

    def test_creative_treatment_independent_of_xp_driven_crucible(self):
        _, rules = mythos.load(SID)
        self.assertTrue(pivoton_experience.unrestrained(rules))
        self.assertFalse(crucible_drive.enabled(rules))
        self.assertNotIn("crucible_drives", rules)
        state = mythos.initial(SID, 42)
        for compact in (False, True):
            packet = mythos.gm_context(state, compact=compact)
            referee = packet["referee"]
            self.assertNotIn("crucible_drive", referee)
            self.assertEqual(referee["dramatic_direction_review"]["procedure"],
                             [pivoton_experience.direction(rules)])
            self.assertNotIn("Create a wildly entertaining",
                             json.dumps(packet["player_surface"]))
        mythos.verify(state)

    def test_standalone_treatment_rejects_invalid_scope(self):
        read = mythos.read
        variants = (
            {"standalone_pivoton_experience": False},
            {"standalone_pivoton_experience": "true"},
            {"pivoton_experience": "extreme_v1"},
            {"pivoton_experience": None},
        )
        for change in variants:
            def modified(path):
                data = read(path)
                if path.name == "campaign.json":
                    for entry in data["scenarios"]:
                        if entry["id"] == SID:
                            entry.update(change)
                return data
            with self.subTest(change=change), patch.object(mythos, "read", side_effect=modified):
                with self.assertRaisesRegex(ValueError, "invalid standalone Pivoton"):
                    mythos.load(SID)

    def test_stranger_impression_and_established_family(self):
        state = mythos.initial(SID, 42)
        state = fact(state, "fact:family_contact", ["pc", "daughter"],
                     "Alice greets her aunt.")
        with self.assertRaises(ValueError):
            review(state, "daughter", "first_impression", "fact:family_contact")
        state = mythos.step(state, "move:Station Yard")
        state = fact(state, "fact:new_contact", ["pc", "assistant"],
                     "Arthur meets Ruth for the first time.")
        state = review(state, "assistant", "first_impression", "fact:new_contact")
        self.assertIn("assistant", state["first_impressions"])
        self.assertEqual(state["relationships"]["foreperson"], -2)
        mythos.verify(state)

    def test_workroom_clock_visibility_and_protection(self):
        _, rules = mythos.load(SID)
        cfg = rules["event_clocks"]["workroom_flood"]
        for location, flags in (("Workers' Row", []), ("High Road Refuge", []),
                                ("Workers' Row", ["workroom_goods_protected"]),
                                ("Workers' Row", ["drainage_restored"])):
            with self.subTest(location=location, flags=flags):
                state = {"location": location, "flags": list(flags),
                         "time": rules["start"], "observations": [],
                         "narrative_events": events.initial(rules)}
                for key, clock in state["narrative_events"]["clocks"].items():
                    if key != "workroom_flood":
                        clock["resolved"] = True
                visible = location == "Workers' Row" and not flags
                self.assertEqual(events.advance_time(state, rules, cfg["interval_seconds"]), visible)
                self.assertEqual("workroom_goods_soaked" in state["flags"], not flags)
                self.assertEqual(cfg["observation"] in state["observations"], visible)

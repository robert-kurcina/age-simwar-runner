import copy
import json
import unittest
from unittest.mock import patch

from age_runtime.interfaces import crucible_local
from age_runtime.mythos import crucible, mythos

BASE = "boothbay-integrated-s36-dxd-crucible-mobile"
SID = "boothbay-integrated-s36-dxd-crucible-xp"


class CrucibleDriveTests(unittest.TestCase):
    def setUp(self):
        self.state = mythos.initial(SID, 42)

    def test_opening_pressure_and_legacy_source(self):
        old_story, old_rules = mythos.load(BASE)
        story, rules = mythos.load(SID)
        self.assertEqual(old_story, story)
        self.assertNotIn("crucible_drive_policy", old_rules)
        for key in ("dxd", "danger_beats", "clock_response_windows", "compulsory_fear"):
            self.assertEqual(old_rules[key], rules[key])
        self.assertEqual(rules["event_clocks"]["lower_landing_failure"]["interval_seconds"], 5400)
        current = mythos.step(self.state, "wait:30")
        self.assertTrue({"croft_recruitment_prepared", "fouled_landing", "impossible_call", "patient_crisis"} <= set(current["flags"]))
        self.assertNotIn("lower_landing_failed", current["flags"])
        for _ in range(3):
            current = mythos.step(current, "wait:30")
        self.assertIn("lower_landing_failed", current["flags"])
        mythos.verify(current)
        old = mythos.step(mythos.initial(BASE, 42), "wait:30")
        self.assertNotIn("fouled_landing", old["flags"])

    def test_private_resolution_and_replay(self):
        state = self.state
        req = {"crucible_xp": {"npc": "vane", "assignments": ["vane-wages"], "significance": "significant", "fact": "fact:paid", "accomplishment": "Crew wages secured after a costly compromise."}}
        with self.assertRaises(ValueError):
            mythos.establish_step(state, req)
        state = mythos.establish_step(state, {"gm_fact": {"id": "fact:paid", "location": "Harbor Docks", "description": "Vane has secured the crew's wages at personal cost.", "known_by": ["vane"], "basis": "Synthetic reviewed outcome for award test, not gameplay."}})
        before = copy.deepcopy(state)
        result = mythos.establish_step(state, req)
        self.assertEqual(state, before)
        self.assertEqual(result["dxd"], state["dxd"])
        self.assertEqual(result["time"], state["time"])
        packets = crucible.packets(result, ["vane", "hale"])
        self.assertEqual(packets["vane"]["roleplayer_incentive"]["xp"], 20)
        self.assertEqual(packets["vane"]["roleplayer_incentive"]["resolved_assignments"], ["vane-wages"])
        self.assertNotIn("vane-wages", [a["id"] for a in packets["vane"]["self"]["opening_drives"]["assignments"]])
        self.assertEqual(packets["hale"]["roleplayer_incentive"]["xp"], 0)
        self.assertNotIn("Crew wages secured", json.dumps(packets["hale"]))
        self.assertNotIn("crucible_xp", json.dumps(mythos.view(result)))
        for compact in (True, False):
            self.assertEqual(mythos.gm_context(result, compact=compact)["referee"]["crucible_drive"]["actors"]["vane"]["xp"], 20)
        for invalid in (req, {"crucible_xp": dict(req["crucible_xp"], assignments=["vane-catch"])}, {"crucible_xp": dict(req["crucible_xp"], npc="hale", assignments=["hale-treatment"])}, {"crucible_xp": dict(req["crucible_xp"], significance="legendary")}):
            with self.assertRaises(ValueError):
                mythos.establish_step(result, invalid)
        mythos.verify(result)
        tampered = copy.deepcopy(result)
        tampered["crucible_xp"][0]["xp"] = 500
        with self.assertRaises(ValueError):
            mythos.verify(tampered)
        self.assertIn("maximize legitimate XP", crucible_local.actor_prompt(packets["vane"]))
        legacy = crucible.packets(mythos.initial(BASE, 42), ["vane"])["vane"]
        self.assertNotIn("maximize legitimate XP", crucible_local.actor_prompt(legacy))

    def test_reassessment_after_material_change(self):
        opening = crucible.reassessment(self.state)
        self.assertIn("vane", [a["actor"] for a in opening["actors"]])
        self.assertEqual(crucible.reassessment(self.state, self.state)["actors"], [])
        changed = mythos.establish_step(self.state, {"gm_fact": {"id": "fact:letter", "location": "Harbor Docks", "description": "A private letter has arrived for Vane.", "known_by": ["vane"], "basis": "Synthetic actor-known change."}})
        report = crucible.reassessment(changed, self.state)
        self.assertEqual(report["actors"], [{"actor": "vane", "reasons": ["facts"]}])
        later = mythos.step(changed, "wait:30")
        self.assertTrue(any("elapsed_half_hour" in a["reasons"] for a in crucible.reassessment(later, changed)["actors"]))
        with self.assertRaises(ValueError):
            crucible.reassessment(self.state, later)
        with self.assertRaises(ValueError):
            crucible.reassessment(mythos.initial(BASE, 42))

    def test_prevention_survives_compressed_opening(self):
        state = self.state
        for action in ("wait:10", "examine_fouled_landing", "advise_vane_landing", "wait:30", "wait:60"):
            state = mythos.step(state, action)
        self.assertIn("crew_clear_landing", state["flags"])
        self.assertNotIn("lower_landing_failed", state["flags"])
        mythos.verify(state)

    def test_cycle_all_due_actors_no_automatic_execution(self):
        seen = []
        def complete(prompt, model, base, timeout, **kwargs):
            packet = json.loads(prompt.split("\n", 1)[1])
            seen.append(packet["actor"])
            self.assertIn("maximize legitimate XP", prompt)
            return {"packet_id": packet["packet_id"], "intent": "Pursue an urgent personal objective."}
        before = copy.deepcopy(self.state)
        with patch.object(crucible_local, "complete_json", side_effect=complete):
            result = crucible_local.cycle(self.state, None, "fixture")
            self.assertEqual(result["calls"], 7)
            self.assertEqual(set(seen), set(result["intentions"]))
            self.assertEqual(len(seen), len(set(seen)))
            self.assertEqual(crucible_local.cycle(self.state, self.state, "fixture")["calls"], 0)
        self.assertEqual(result["authority"], "uncommitted_intentions")
        self.assertEqual(before, self.state)

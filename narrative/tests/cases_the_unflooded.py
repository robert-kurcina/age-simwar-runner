"""Prospective authored Epic Adventure: scope, crossing, pacing and replay."""
import json
import unittest
from age_runtime.mythos import admission, crucible, mythos, pacing, spatial

SID = "the-unflooded-dxd-trial"
ORIGIN = "Rook Boardinghouse"
LANDING = "Service Landing"
FAR = "Far Landing"
NPCS = {"june", "gideon", "iris", "elias", "elsie", "arthur", "hester", "niall"}


class UnfloodedTests(unittest.TestCase):
    def test_opening_and_physical_pools(self):
        story, rules = mythos.load(SID)
        admission.validate_native_baseline(rules)
        s = mythos.initial(SID, 42)
        self.assertEqual(s["location"], ORIGIN)
        self.assertEqual(s["pacing"]["target"], 100)
        self.assertEqual(pacing.RECOMMENDED_BUDGETS, (12, 24, 36))
        self.assertEqual(pacing.DEFAULT_BUDGET, 24)
        self.assertEqual(set(s["npcs"]), NPCS)
        self.assertEqual(len(rules["locations"]), 15)
        self.assertIn("The date is today's.", rules["opening"])
        self.assertTrue(rules["epistemic_shock"])
        self.assertGreater(s["dxd"]["injury"]["capacity"], 0)
        self.assertGreater(s["dxd"]["hitpoints"]["capacity"], 0)
        for n in NPCS:
            self.assertGreater(s["npcs"][n]["injury"]["capacity"], 0)
        for nid, body in rules["dxd"]["body_profiles"].items():
            self.assertEqual(sum(body["attribute_rolls"].values()), 76, nid)
        self.assertEqual(rules["dxd"]["attributes"]["KNO"], rules["dxd"]["body_profiles"]["pc"]["attribute_rolls"]["KNO"] + 1)
        self.assertEqual(rules["dxd"]["npc_attributes"]["arthur"]["KNO"], rules["dxd"]["body_profiles"]["arthur"]["attribute_rolls"]["KNO"] + 2)
        self.assertEqual(rules["dxd"]["npc_attributes"]["arthur"]["REF"], rules["dxd"]["body_profiles"]["arthur"]["attribute_rolls"]["REF"] - 1)
        mythos.verify(s)

    def test_actor_scope_and_no_opening_route_leak(self):
        s = mythos.initial(SID, 42)
        packets = {}
        for group in (["june", "gideon", "iris", "elias"], ["elsie", "arthur", "hester", "niall"]):
            packets.update(crucible.packets(s, group))
        for nid, packet in packets.items():
            serialized = json.dumps(packet)
            self.assertEqual(len(packet["self"]["opening_drives"]["desires"]), 2)
            self.assertIn(nid + "-secret", serialized)
            for other in NPCS - {nid}:
                self.assertNotIn(other + "-secret", serialized)
            self.assertNotIn("reviewed_destinations", packet)
        self.assertNotIn("emergency reserve distribution", json.dumps(packets["june"]))
        public = json.dumps(mythos.view(s))
        self.assertNotIn(FAR, public)
        self.assertNotIn("Low Mercy Mill", public)
        self.assertNotIn("colonial filament", public)
        self.assertNotIn("hester-secret", public)
        mythos.verify(s)

    def test_crossing_and_return(self):
        s = mythos.initial(SID, 42)
        _, rules = mythos.load(SID)
        self.assertIsNone(spatial.route(rules["spatial"], ORIGIN, FAR, s["time"], s["flags"]))
        with self.assertRaises(ValueError):
            mythos.step(s, "move:" + FAR)
        s = mythos.step(s, "move:" + LANDING)
        self.assertEqual(s["location"], LANDING)
        self.assertNotIn("passage_observed", s["flags"])
        before = s["time"]
        s = mythos.step(s, "inspect_landing")
        self.assertIn("passage_observed", s["flags"])
        self.assertGreater(s["time"], before)
        s = mythos.step(s, "move:" + FAR)
        self.assertEqual(s["location"], FAR)
        self.assertEqual(s["pacing"]["scene"], "far_valley")
        s = mythos.step(s, "move:Low Mercy Mill")
        self.assertEqual(s["location"], "Low Mercy Mill")
        s = mythos.step(s, "move:" + LANDING)
        self.assertEqual(s["location"], LANDING)
        mythos.verify(s)

    def test_independent_npc_travel_during_pc_fear_and_incapacity(self):
        import copy
        from age_runtime.core import dxd_injury
        from age_runtime.mythos import fear_behavior
        sid = "the-unflooded-dxd-selective"
        _, rules = mythos.load(sid)
        for mode in ("disordered", "coma", "both"):
            with self.subTest(mode=mode):
                # Synthetic condition fixture, not a replayed live Adventure.
                state = mythos.step(mythos.initial(sid, 43), "move:" + LANDING)
                if mode in ("disordered", "both"):
                    state["dxd"]["morale"]["fear"] = 2
                    self.assertTrue(fear_behavior.constrained(state, rules))
                if mode == "coma":
                    dxd_injury.apply(state["dxd"]["injury"], state["dxd"]["injury"]["capacity"] + 1)
                    self.assertTrue(dxd_injury.incapacitated(state["dxd"]["injury"]))
                if mode == "both":
                    state["dxd"]["hitpoints"].update(unconscious=True, unconscious_seconds=0,
                                                    minimum_seconds=1500, awakening_checks=[])
                before = copy.deepcopy(state)
                # Iris is at the clinic and has a reviewed origin-side road route.
                req = {"npc_travel": {"npc": "iris", "destination": LANDING,
                                      "basis": "Independent request to assist the injured."}}
                with self.assertRaises(ValueError):
                    mythos.establish_step(state, {"npc_travel": dict(req["npc_travel"], destination="Far Landing")})
                with self.assertRaisesRegex(ValueError, "ordinary establishment"):
                    mythos.establish_step(state, {"pc_objective": {}})
                traveling = mythos.establish_step(state, req)
                self.assertEqual(traveling["npc_travel"][-1]["status"], "traveling")
                self.assertEqual(traveling["npcs"]["iris"]["location"], "County Clinic")
                self.assertEqual(traveling["dxd"], before["dxd"])
                self.assertEqual(traveling["location"], before["location"])
                self.assertEqual(traveling["time"], before["time"])
                self.assertEqual(state, before)
                with self.assertRaises(ValueError):
                    mythos.establish_step(traveling, req)
                if mode in ("coma", "both"):
                    advanced = mythos.step(traveling, "await_assistance")
                    self.assertEqual(advanced["location"], LANDING)
                    self.assertGreater(advanced["time"], traveling["time"])

    def test_advisory_target_and_early_departure(self):
        s = mythos.initial(SID, 42)
        _, rules = mythos.load(SID)
        # Pacing fixture, not a played Adventure. No time or character change.
        for i in range(101):
            key = f"fixture-{i}"
            s = mythos.narrative_step(s, {"kind": "open", "id": key, "label": "Pacing fixture"})
            s = mythos.narrative_step(s, {"kind": "complete", "id": key})
        self.assertIsNone(s["ending"])
        self.assertEqual(pacing.projection(s, rules)["completed_spotlights"], 101)
        self.assertEqual(s["time"], rules["start"])
        mythos.verify(s)
        early = mythos.initial(SID, 42)
        early = mythos.step(early, "move:High Mercy Square")
        early = mythos.step(early, "depart")
        self.assertEqual(early["ending"]["reason"], "depart")
        self.assertEqual(mythos.view(early)["choices"], [])
        mythos.verify(early)

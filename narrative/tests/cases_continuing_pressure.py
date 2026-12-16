import copy
import unittest
from datetime import datetime, timedelta
from age_runtime.mythos import mythos, continuing_pressure
from tests.test_native_strain import prepare, request, SID


def set_pressure(state, fact="fact:rescue", scope="local", interval=60):
    return mythos.establish_step(state, {"continuing_pressure": {"kind":"set", "fact":fact,
        "scope":scope, "interval_seconds":interval, "basis":"Reviewed ongoing distress."}})


def certain(state, seconds, fact="fact:rescue"):
    return mythos.narrative_step(state, {"kind":"native_adjudication", "fact":fact,
        "basis":"Accepted interval", "stakes":"Ongoing pressure", "seconds":seconds,
        "resolution":"certain", "exposure":{}})


class ContinuingPressureTests(unittest.TestCase):
    def test_across_actions_transfer_and_end(self):
        state = set_pressure(prepare())
        before = copy.deepcopy(state)
        state = certain(state, 35)
        self.assertEqual(state["dxd"]["concerns"]["stress"], 0)
        self.assertEqual(state["continuing_pressure"]["remainder"], 35)
        state = mythos.establish_step(state, {"gm_fact": {"id":"fact:aftermath", "location":state["location"],
            "description":"The danger has passed but the rescue aftermath is distressing.", "basis":"Changed pressure.", "known_by":["pc"], "supersedes":"fact:rescue"}})
        state = set_pressure(state, "fact:aftermath", "personal")
        state = certain(state, 85, "fact:aftermath")
        self.assertEqual(state["dxd"]["concerns"]["stress"], 2)
        self.assertEqual(state["continuing_pressure"]["remainder"], 0)
        state = mythos.establish_step(state, {"continuing_pressure":{"kind":"end", "basis":"Actual relief."}})
        self.assertNotIn("continuing_pressure", state)
        self.assertEqual(state["dxd"]["concerns"]["stress"], 2)
        mythos.verify(state)
        mythos.verify(before)

    def test_actual_interrupt_and_continuation(self):
        state = set_pressure(prepare())
        _, rules = mythos.load(SID)
        rules["events"].append({"id":"fixture_stop", "at":(datetime.fromisoformat(state["time"])+timedelta(seconds=65)).isoformat(),
                                "observation":"The scene changes.", "interrupt_activity":True})
        reason = mythos.activity_segment(state, rules, 120, "active", interruptible=True)
        self.assertEqual(reason, "event")
        self.assertEqual(state["dxd"]["concerns"]["stress"], 1)
        self.assertEqual(state["continuing_pressure"]["remainder"], 5)
        mythos.activity_segment(state, rules, 55, "active")
        self.assertEqual(state["dxd"]["concerns"]["stress"], 2)

    def test_scope_guards_and_existing_native(self):
        initial = prepare()
        state = set_pressure(initial)
        with self.assertRaises(ValueError):
            mythos.narrative_step(state, request())
        with self.assertRaises(ValueError):
            set_pressure(state, "fact:unknown")
        with self.assertRaises(ValueError):
            set_pressure(state, interval=1)
        _, rules = mythos.load(SID)
        local = copy.deepcopy(state)
        mythos.activity_segment(local, rules, 60, "travel")
        self.assertNotIn("continuing_pressure", local)
        self.assertEqual(local["dxd"]["concerns"]["stress"], 0)
        personal = set_pressure(initial, scope="personal")
        mythos.activity_segment(personal, rules, 60, "travel")
        self.assertEqual(personal["dxd"]["concerns"]["stress"], 1)
        mythos.verify(state)
        gm = mythos.gm_context(state, compact=True)
        self.assertEqual(gm["referee"]["continuing_pressure"]["fact"], "fact:rescue")
        self.assertNotIn("continuing_pressure", gm["player_surface"])
        mythos.verify(initial)

    def test_superseded_source_stops_and_native_threshold(self):
        state = set_pressure(prepare(), scope="personal")
        state = certain(state, 660)
        self.assertEqual(state["dxd"]["concerns"]["stress"], 11)
        self.assertEqual(state["dxd"]["concerns"]["weariness"], 1)
        state = mythos.establish_step(state, {"gm_fact": {"id":"fact:relief", "location":state["location"],
            "description":"The exposure has ended.", "basis":"Established change.", "known_by":["pc"], "supersedes":"fact:rescue"}})
        state = certain(state, 60, "fact:relief")
        self.assertEqual(state["dxd"]["concerns"]["stress"], 11)
        mythos.verify(state)

    def test_genuine_relief_and_sleep(self):
        from age_runtime.core import dxd_conditions
        state = set_pressure(prepare(), scope="personal")
        state = certain(state, 660)
        _, rules = mythos.load(SID)
        pressured = copy.deepcopy(state)
        mythos.activity_segment(pressured, rules, 600, "quiet", safe=True)
        self.assertEqual(pressured["dxd"]["concerns"]["stress"], 21)
        relieved = mythos.establish_step(state, {"continuing_pressure":{"kind":"end", "basis":"Actual relief."}})
        mythos.activity_segment(relieved, rules, 600, "quiet", safe=True)
        self.assertEqual(relieved["dxd"]["concerns"]["stress"], 5)
        sleeping = copy.deepcopy(state)
        pc = sleeping["dxd"]
        dxd_conditions.begin_sleep(pc["concerns"], pc["activity"], pc["attributes"])
        mythos.activity_segment(sleeping, rules, 600, "sleep")
        self.assertEqual(pc["concerns"]["stress"], 11)
        self.assertEqual(sleeping["continuing_pressure"]["remainder"], 0)
        mythos.verify(state)

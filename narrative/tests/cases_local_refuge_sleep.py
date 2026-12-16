"""Actual alternate lodging, without new state or Safety authority."""
import copy
import unittest
from age_runtime.mythos import mythos, fear_behavior

SID = "those-we-trust-dxd-trial"


def established(state, ident, location, knowers, supersedes=None):
    fact = {"id": "fact:" + ident, "location": location,
            "description": "A neighbor offers a free suitable room; Martin accepts.",
            "basis": "Trusted GM verifies permission, availability and acceptance.",
            "known_by": knowers}
    if supersedes:
        fact["supersedes"] = "fact:" + supersedes
    return mythos.establish_step(state, {"gm_fact": fact})


def request(ident="lodging", **kwargs):
    return {"kind": "sleep_at_refuge", "fact": "fact:" + ident,
            "accepted": True} | kwargs


class LocalRefugeSleepTests(unittest.TestCase):
    def setUp(self):
        self.state = mythos.step(mythos.initial(SID, 42), "move:Residential Street")
        _, self.rules = mythos.load(SID)

    def test_actual_sleep_and_replay(self):
        s = established(self.state, "lodging", "Residential Street", ["pc"])
        before = copy.deepcopy(s)
        self.assertFalse(fear_behavior.safe(s, self.rules))
        with self.assertRaisesRegex(ValueError, "action unavailable"):
            mythos.step(s, "sleep_room")
        result = mythos.narrative_step(s, request())
        self.assertEqual(s, before)
        self.assertEqual(result["location"], s["location"])
        self.assertEqual(result["resources"], s["resources"])
        self.assertGreater(result["time"], s["time"])
        self.assertEqual(result["history"][-1], {"narrative": request()})
        self.assertEqual(result["dxd"]["activity"]["sleep_episode"], 1)
        self.assertEqual(result["dxd"]["activity"]["status"], "awake")
        self.assertFalse(fear_behavior.safe(result, self.rules))
        mythos.verify(result)
        self.assertEqual(mythos.load(SID)[1], self.rules)

    def test_scope_and_acceptance(self):
        s = established(self.state, "lodging", "Residential Street", ["pc"])
        private = established(s, "private", "Residential Street", ["clara"])
        remote = established(private, "remote", "Clinic", ["ada"])
        remote = mythos.establish_step(remote, {"gm_fact_disclosure": {
            "id": "fact:remote", "known_by": ["pc"], "basis": "Ada reports room by telephone."}})
        for item in (request("missing"), request("private"), request("remote"), request(accepted=False), request(minutes=1)):
            with self.subTest(item=item), self.assertRaises(ValueError):
                mythos.narrative_step(remote, item)
        changed = established(s, "changed", "Residential Street", ["pc"], "lodging")
        with self.assertRaises(ValueError):
            mythos.narrative_step(changed, request())
        home = established(mythos.initial(SID, 42), "lodging", "Hale Home", ["pc"])
        with self.assertRaises(ValueError):
            mythos.narrative_step(home, request())
        mythos.verify(s)

    def test_no_bypass_of_native_restrictions(self):
        s = established(self.state, "lodging", "Residential Street", ["pc"])
        for mutate in (lambda v: v["dxd"]["morale"].update(fear=2),
                       lambda v: v["dxd"]["activity"].update(status="asleep"),
                       lambda v: v.update(ending={"reason": "depart"})):
            blocked = copy.deepcopy(s)
            mutate(blocked)
            with self.assertRaises(ValueError):
                mythos.narrative_step(blocked, request())

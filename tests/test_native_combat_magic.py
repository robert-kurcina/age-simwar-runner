import copy
import unittest
from age_runtime.core import dxd_conditions
from age_runtime.mythos import native_combat_magic as magic


class NarrativeMissilesTests(unittest.TestCase):
    def setUp(self):
        attrs = dict.fromkeys(("CCA", "RCA", "REF", "INT", "KNO", "PRE", "POW", "STR", "FOR", "MOV", "SIZ", "ZED"), 7)
        self.state = {"turn": 1, "time": "0286-01-01T12:00:00",
                      "dxd": {"concerns": dxd_conditions.initial(attrs),
                              "magic": {"living": {"maximum": 14, "current": 14},
                                        "rads": 0, "nonuse_seconds": 599}},
                      "character_profiles": {"pc": {"utilities": {"spells": [
                          {"name": "Magick Missiles", "level": 2, "ap": 3}]}}}}
        self.spec = {"native_spell": "Magick Missiles", "requires_flags": ["target_acquired"],
                     "test": {"narrative": True}}

    def test_reviewed_binding_and_repeat_payment(self):
        rules = {"native_magic": True, "danger_beats": {"beat:a": {"seconds": 10,
                            "approaches": {"cast": self.spec}}}}
        magic.validate(rules)
        self.assertTrue(magic.available(self.state, self.spec))
        magic.pay(self.state, {"id": "beat:a", "native_spell": "Magick Missiles"})
        self.state["turn"] += 1
        magic.pay(self.state, {"id": "beat:b", "native_spell": "Magick Missiles"})
        m = self.state["dxd"]["magic"]
        self.assertEqual(m["living"]["current"], 12)
        self.assertEqual(m["rads"], 2)
        self.assertEqual(m["nonuse_seconds"], 0)
        self.assertEqual(self.state["dxd"]["concerns"]["fatigue"], 2)
        self.assertEqual(m["uses"][0]["payment"], m["uses"][1]["payment"])
        self.assertEqual(m["uses"][0]["missiles"], 3)
        self.assertNotIn("damage", m["uses"][0])

    def test_reject_unreviewed_or_depleted(self):
        for spec in ({**self.spec, "requires_flags": []}, {**self.spec, "native_spell": "Other"}):
            with self.assertRaises(ValueError):
                magic.validate({"native_magic": True, "danger_beats": {"beat:a": {
                    "seconds": 10, "approaches": {"cast": spec}}}})
        self.state["dxd"]["magic"]["living"]["current"] = 0
        self.assertFalse(magic.available(self.state, self.spec))
        before = copy.deepcopy(self.state)
        with self.assertRaises(ValueError):
            magic.pay(self.state, {"id": "beat:a", "native_spell": "Magick Missiles"})
        self.assertEqual(self.state, before)

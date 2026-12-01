import copy
import unittest
from datetime import datetime
from age_runtime.core import dxd_magic_effects as e


class TemporaryMagicTests(unittest.TestCase):
    def test_read_magic_positive_dos_overlay_and_expiry(self):
        effect = e.read_magic_effect(at="0286-01-01T12:00:00", dos=2, excess_mana=1)
        self.assertEqual(effect["expires"], "0286-01-01T12:03:00")
        self.assertEqual(effect["skills"], {"Read > Blacktongue": 7})
        self.assertEqual(effect["traits"], {"v-Magic": 2})
        skills = {"Read > Blacktongue": 3}
        traits = {"v-Magic": 5}
        before = copy.deepcopy((skills, traits, effect))
        active = e.capability_overlay(skills, traits, [effect], "0286-01-01T12:02:59")
        self.assertEqual(active, {"skills": {"Read > Blacktongue": 7}, "traits": {"v-Magic": 5}})
        self.assertEqual(e.capability_overlay(skills, traits, [effect], effect["expires"]),
                         {"skills": skills, "traits": traits})
        active["skills"].clear()
        self.assertEqual((skills, traits, effect), before)

    def test_boundary_and_no_future_activation(self):
        at = "0286-01-01T12:00:00"
        effect = e.read_magic_effect(at=at, dos=1)
        start = datetime.fromisoformat(at)
        finish = datetime.fromisoformat("0286-01-01T12:05:00")
        self.assertEqual(e.next_boundary([effect], start, finish),
                         datetime.fromisoformat(effect["expires"]))
        self.assertEqual(e.active_effects([effect], "0286-01-01T11:59:59"), [])
        self.assertEqual(e.active_effects([effect], effect["expires"]), [])
        for invalid in (0, -1, True):
            with self.assertRaises(ValueError):
                e.read_magic_effect(at=at, dos=invalid)

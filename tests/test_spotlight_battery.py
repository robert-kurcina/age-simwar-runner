import copy
import unittest

from age_runtime.mythos import mythos, pacing


PROFILES = (
    ("boothbay-integrated", 12),
    ("boothbay-integrated", 24),
    ("boothbay-integrated", 36),
    ("ram-island-revised", 24),
    ("castine-revised", 24),
    ("last-dry-road", 24),
    ("last-dry-road-relief", 24),
    ("seal-beneath-city", 24),
)


class SpotlightBatteryTests(unittest.TestCase):
    def test_profiles_change_only_budget(self):
        for base, target in PROFILES:
            with self.subTest(base=base, target=target):
                sid = f"{base}-s{target}"
                story, rules = mythos.load(base)
                expected = copy.deepcopy(rules)
                expected["pacing"]["target_spotlights"] = target
                self.assertEqual(mythos.load(sid), (story, expected))
                state = mythos.initial(sid, 42)
                self.assertEqual(state["pacing"]["target"], target)
                mythos.verify(state)

    def test_target_is_advisory_and_legacy_is_unchanged(self):
        self.assertEqual(pacing.RECOMMENDED_BUDGETS, (12, 24, 36))
        self.assertEqual(pacing.DEFAULT_BUDGET, 24)
        base = mythos.initial("boothbay-integrated", 42)
        state = mythos.initial("boothbay-integrated-s36", 42)
        self.assertEqual(base["pacing"]["target"], 24)
        start_time = state["time"]
        state = mythos.narrative_step(state, {"kind": "open", "id": "withdraw", "label": "Leave the harbor"})
        self.assertEqual(state["time"], start_time)
        state = mythos.step(state, "depart")
        state = mythos.narrative_step(state, {"kind": "complete", "id": "withdraw"})
        self.assertEqual(mythos.view(state)["pacing"]["completed_spotlights"], 1)
        self.assertEqual(state["ending"]["reason"], "depart")
        self.assertEqual(mythos.view(state)["choices"], [])
        mythos.verify(state)

"""MD.1 selector tests: advisory, bounded, deterministic and nonmutating."""
import copy
import random
import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import mythos
from tools import masked_direction as md


class MaskedDirectionTests(unittest.TestCase):
    def base(self, **changes):
        return {"revision": "test-revision", "terminal": False,
                "condition": {"concerns": {"fatigue": 0, "stress": 0, "weariness": 0},
                              "degrees": {"fatigue": 0, "stress": 0, "weariness": 0}},
                "min_stress": 0, **changes}

    def test_stable_and_rng_isolated(self):
        e = self.base(recent_evidence_count=4, active_pressures=["private clock"])
        before, rng = copy.deepcopy(e), random.getstate()
        a = md.select(e, 42)
        self.assertEqual(a, md.select(e, 42))
        self.assertEqual(e, before)
        self.assertEqual(random.getstate(), rng)
        self.assertNotIn("private clock", a["cue"])
        self.assertNotIn("test-revision", a["cue"])
        self.assertLessEqual(len(a["cue"].split()), 20)

    def test_terminal_pending_or_unknown(self):
        for e in ({"revision": "r"}, self.base(terminal=True), self.base(pending_morale=True)):
            self.assertIsNone(md.select(e, 42)["cue"])

    def test_native_strain_and_injury_not_immunity(self):
        strained = self.base(condition={"degrees": {"fatigue": 2}, "physical_injury": {"injury": 4}})
        w = md.select(strained, 42)["weights"]
        self.assertGreater(w["cooperative"], w["adversarial"])
        self.assertGreater(w["adversarial"], 0)
        self.assertEqual(set(md.select(strained, seed)["direction"] for seed in range(100)), set(md.CUES))
        floor = self.base(min_stress=2, condition={"concerns": {"stress": 2}, "degrees": {"stress": 0}})
        self.assertEqual(md.select(floor, 42)["weights"], md.select(self.base(), 42)["weights"])

    def test_evidence_and_commitments_bounded(self):
        e = self.base(encountered_threads=["a", "b", "c"], recent_evidence_count=8,
                      active_commitments=["one", "two"], active_npc_objectives=["goal"], active_pressures=["clock"])
        w = md.select(e, 42)["weights"]
        self.assertEqual(w, {"cooperative": 2, "adversarial": 4, "revelatory": 4})
        self.assertEqual(md.select(self.base(encountered_threads=None), 42)["weights"],
                         md.select(self.base(encountered_threads=[]), 42)["weights"])

    def test_xp_and_test_receipts(self):
        passed = [{"passed": True}]
        zero = md.select(self.base(xp_total=0, recent_tests=passed, uncredited_fact_ids=["candidate"]), 42)
        award = md.select(self.base(xp_total=10, recent_tests=passed, recent_awards=[{"xp": 10}]), 42)
        self.assertEqual(zero["weights"], award["weights"])
        self.assertTrue(any("recorded recent XP" in s for s in award["reasons"]))
        self.assertFalse(any("recorded recent XP" in s for s in zero["reasons"]))
        self.assertEqual(md.select(self.base(xp_total=100), 42)["weights"],
                         md.select(self.base(xp_total=0), 42)["weights"])

    def test_discovery_without_prior_evidence(self):
        for seed in range(50):
            r = md.select(self.base(), seed)
            if r["direction"] == "revelatory":
                self.assertEqual(r["cue"], md.CUES["revelatory"][0])

    def test_real_native_openings_read_only(self):
        for sid in ("boothbay-integrated", "ram-island-revised", "last-dry-road", "seal-beneath-city-s24", "second-whistle-dxd-epistemic"):
            with self.subTest(sid=sid), tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "session.json"
                mythos.start(sid, path, 42)
                before = path.read_bytes()
                e = md.evidence(path)
                self.assertEqual(e["revision"], mythos.digest(mythos.read(path)))
                self.assertEqual(path.read_bytes(), before)
                self.assertIsNotNone(md.select(e, 42)["cue"])
                if sid == "boothbay-integrated":
                    self.assertEqual(e["encountered_threads"], [])
                if sid == "second-whistle-dxd-epistemic":
                    self.assertIsNone(e["encountered_threads"])
                mythos.verify(mythos.read(path))


if __name__ == "__main__":
    unittest.main()

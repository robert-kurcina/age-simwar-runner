import tempfile
import unittest
from pathlib import Path
from age_runtime.mythos import mythos, prime_sarnalen as seal, prime_library, prime_composition


class SealPrimeTests(unittest.TestCase):
    def test_native_graen_coverage_and_sparse_roster(self):
        with tempfile.TemporaryDirectory() as root:
            root=Path(root)
            lp=root/"seal.sqlite"
            records=seal.records()
            self.assertEqual(len(records),187)
            pin=prime_library.build(lp,records)
            for seed in (41,42,63):
                cp=root/f"seal-{seed}.json"
                mythos.start(seal.PROFILE,cp,seed)
                before=cp.read_bytes()
                manifest=seal.opening(cp)
                self.assertEqual(len(manifest["actors"]["pc"]["instances"]),52)
                self.assertEqual(len(seal.compose_graen(cp,seed=seed)),120)
                actual=manifest["actors"]["pc"]["instances"]
                cards=prime_composition.semantic(list(prime_library.read(lp,pin).values()),
                    actual,seed=seed,owner="pc")
                self.assertEqual({b for c in cards for b in c["bindings"]},{r["id"] for r in actual})
                for actor in seal.ACTORS[1:]:
                    self.assertFalse(manifest["actors"][actor]["full_deck_reviewed"])
                    self.assertEqual(len(manifest["actors"][actor]["instances"]),3)
                self.assertFalse(any(r["value"] in ("Klenari","Alef") for r in actual))
                self.assertEqual(cp.read_bytes(),before)

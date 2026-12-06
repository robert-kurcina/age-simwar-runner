import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import mythos, prime_pilot, prime_composition, prime_semantic_library, prime_library


class AuthoredSemanticPrimeTests(unittest.TestCase):
    def test_all_actual_opening_sources_covered(self):
        records = prime_semantic_library.records()
        self.assertEqual(len(records), 428)
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            db = root / "library.sqlite"
            pin = prime_library.build(db, records)
            restored = list(prime_library.read(db, pin).values())
            for seed in (41, 42, 63):
                cp = root / f"opening-{seed}.json"
                mythos.start(prime_pilot.PROFILE, cp, seed)
                opening = prime_pilot.opening(cp)
                for actor, profile in opening["actors"].items():
                    with self.subTest(seed=seed, actor=actor):
                        cards = prime_composition.semantic(restored, profile["instances"], seed=seed, owner=actor)
                        self.assertEqual(len(cards), 120)
                        self.assertEqual({b for c in cards for b in c["bindings"]},
                                         {r["id"] for r in profile["instances"]})
                        by_id = {c["id"]: c for c in records}
                        if actor != "helen":
                            self.assertFalse(any(by_id[c["prime"]]["metadata"]["sources"][0]["value"] == "helen-warning" for c in cards))

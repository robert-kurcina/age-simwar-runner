import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import mythos, prime_bindings, prime_affordances


class PrimeBindingTests(unittest.TestCase):
    def test_native_second_whistle(self):
        with tempfile.TemporaryDirectory() as root:
            checkpoint = Path(root) / "session.json"
            mythos.start("second-whistle-dxd-epistemic", checkpoint, 41)
            before = checkpoint.read_bytes()
            pc = prime_bindings.from_checkpoint(checkpoint, "pc")["instances"]
            by_id = {r["id"]: r for r in pc}
            self.assertEqual(by_id["skill:Craft > Mill maintenance"]["value"]["level"], 3)
            self.assertTrue(by_id["skill:Craft > Mill maintenance"]["catalog_candidates"])
            self.assertNotIn("skill:Persuade", by_id)
            self.assertFalse(any(r["family"] in ("beliefs", "environ", "society", "culture") for r in pc))
            helen = prime_bindings.from_checkpoint(checkpoint, "helen")["instances"]
            h = {r["id"]: r for r in helen}
            self.assertEqual(h["secret:helen-warning"]["visibility"], "owner-private")
            self.assertEqual(h["desire:Duty"]["value"]["object"], "Protect your crew.")
            self.assertEqual(h["demeanor:pc"]["target"], "pc")
            self.assertFalse(any(r["id"] == "secret:helen-warning" for r in pc))
            self.assertEqual(checkpoint.read_bytes(), before)
            with self.assertRaises(ValueError):
                prime_bindings.from_checkpoint(checkpoint, "missing")


class AffordanceTests(unittest.TestCase):
    def test_tags_do_not_grant_ontology(self):
        profile = {"id": "fixture", "affordances": {"genre": ["horror"], "theme": ["military"]},
                   "capabilities": ["alien_biology"], "provenance": "test fixture only"}
        card = {"id": "one", "text": "The ghost appears.", "tags": ["genre:horror"],
                "requires": [["literal_ghost"]]}
        self.assertFalse(prime_affordances.eligible(profile, card))
        card["requires"] = [["literal_ghost"], ["alien_biology"]]
        self.assertTrue(prime_affordances.eligible(profile, card))
        card["requires"] = [["alien_biology", "unknown"]]
        self.assertFalse(prime_affordances.eligible(profile, card))
        card["requires"] = [[]]
        self.assertTrue(prime_affordances.eligible(profile, card))
        card["tags"] = ["genre:romance"]
        self.assertFalse(prime_affordances.eligible(profile, card))
        card["tags"] = []
        self.assertTrue(prime_affordances.eligible(profile, card))
        for invalid in ([], [[], ["alien_biology"]], [[""]]):
            card["requires"] = invalid
            with self.assertRaises(ValueError):
                prime_affordances.eligible(profile, card)

"""Prospective expressive pilot; original v1 receipts stay frozen."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import expressive_primes, interaction_primes, semantic_primes, mythos


class ExpressivePrimeTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "session.json"
        self.state = mythos.initial("seal-beneath-city-dxd-economic-qualification", 42)
        self.path.write_text(json.dumps(self.state))

    def bind(self, **changes):
        address = dict(seed=63, exchange="interaction-1", participants=["pc", "companion"])
        return interaction_primes.InteractionPrimes(self.path, **(address | changes))

    def test_selected_sources_and_legacy_shape_unchanged(self):
        before = self.path.read_bytes()
        for i in range(24):
            address = {"exchange": f"contrast-{i}"}
            old = self.bind(**address)
            expanded = self.bind(**address, mode="expanded")
            combined = self.bind(**address, mode="combined")
            legacy = old.receipt()
            a, b = expanded.receipt(), combined.receipt()
            self.assertEqual(legacy["version"], "interaction-primes-v1")
            self.assertEqual(set(old.request()), {"direction", "associations"})
            for row, x, y in zip(legacy["selections"], a["selections"], b["selections"]):
                self.assertEqual(row, {k: x[k] for k in row})
                self.assertEqual(x, y)
                self.assertGreaterEqual(len(x["expressions"]), 1)
                self.assertNotIn(x["text"], x["expressions"])
            self.assertEqual(a["candidate_counts"], legacy["candidate_counts"])
            self.assertEqual(expanded.request()["associations"], combined.request()["associations"])
            self.assertNotIn("situational", expanded.request())
            self.assertIn(combined.request()["situational"],
                          [p for cluster in semantic_primes.DECK.values() for p in cluster])
            self.assertEqual(combined.request(), self.bind(**address, mode="combined").request())
            self.assertNotIn("candidate_counts", combined.request())
            self.assertNotIn("source", combined.request()["associations"][0])
            self.assertNotIn("family", combined.request())
        self.assertEqual(self.path.read_bytes(), before)
        mythos.verify(self.state)

    def test_heritage_and_hatred_contrasting_associations(self):
        selection = {"source": "background:heritage", "text": "Earth Human"}
        entry = {"expressions": ("Earth Human",)}
        cluster = expressive_primes.expand(selection, entry)
        self.assertEqual(len(cluster), 3)
        self.assertIn("common", cluster[0])
        selection = {"source": "trait:[Hatred > Spellbinders]", "text": "[Hatred > Spellbinders]"}
        self.assertEqual(expressive_primes.expand(selection, {"expressions": (selection["text"],)}),
                         list(expressive_primes.CLUSTERS["hatred"]))
        with self.assertRaises(ValueError):
            self.bind(mode="unknown")
        self.assertEqual(self.bind(mode="combined", participants=[]).request()["associations"], [])

    def test_expanded_cli_host_configuration(self):
        config = self.path.parent / "expressive-request.json"
        config.write_text(json.dumps({"revision": mythos.digest(self.state), "seed": 63,
            "exchange": "interaction-1", "participants": ["pc", "companion"],
            "reviewed": [], "mode": "combined"}))
        output = subprocess.run([sys.executable, "game.py", "semantic-prime", str(self.path),
                                 str(config)], capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(output.stdout), self.bind(mode="combined").request())

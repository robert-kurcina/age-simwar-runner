"""Execute the frozen Q1 capture boundary in ordinary CI; no external service."""
import json
import runpy
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "docs/narrative-experiments/dxd-procedural-v19/prepare_packets.py"


class ExpressiveQualificationPacketTests(unittest.TestCase):
    def test_six_matched_checkpoints_and_private_manifest(self):
        prepare = runpy.run_path(str(SCRIPT))["prepare"]
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "q1"
            records = prepare(out)
            self.assertEqual(len(records), 18)
            self.assertEqual(len(list((out / "model-packets").glob("*.json"))), 18)
            self.assertEqual(len(list((out / "host-only").glob("*.checkpoint.json"))), 6)
            self.assertEqual(len({r["case"] for r in records}), 6)
            for record in records:
                packet = json.loads((out / "model-packets" / record["packet"]).read_text())
                self.assertEqual([p["role"] for p in packet], ["system", "system", "user"])
                self.assertEqual(json.loads(packet[1]["content"].split("\n", 1)[1]), record["output"])
                self.assertEqual(record["transport"], "capture_only")
                for key in ("seed", "source", "candidate_counts", "revision", "mode", "family"):
                    self.assertNotIn(key, record["output"])
                for row in record["output"]["associations"]:
                    self.assertEqual(set(row) - {"actor", "text", "toward", "expressions"}, set())

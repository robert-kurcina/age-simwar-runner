"""Native integration of the opt-in masked Spotlight horizon."""
import json
import tempfile
import unittest
from pathlib import Path

from age_runtime.core.scenario_profile import profile
from age_runtime.mythos import mythos, private_pacing


class NativePrivatePacingTests(unittest.TestCase):
    def test_masked_sources_projection_and_completion(self):
        for sid, legacy, expected in (
            ("the-unflooded-dxd-private-pacing", "the-unflooded-dxd-selective", 100),
            ("second-whistle-dxd-private-pacing", "second-whistle-dxd-epistemic", 12),
        ):
            with self.subTest(scenario=sid), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "session.json"
                database = Path(directory) / "duration.sqlite"
                story, rules = mythos.load(sid)
                self.assertEqual(rules["pacing"], {"private": True})
                legacy_story, legacy_rules = mythos.load(legacy)
                self.assertEqual(legacy_rules["pacing"]["target_spotlights"], expected)
                self.assertNotIn("100 advisory Spotlights", json.dumps(story))
                if expected == 100:
                    self.assertIn("100 advisory Spotlights", json.dumps(legacy_story))
                mythos.start(sid, path, 41)
                state = mythos.read(path)
                self.assertTrue(state["pacing"]["private"])
                self.assertNotIn("target", state["pacing"])
                for output in (mythos.inspect(path), mythos.inspect_gm(path),
                               mythos.inspect_gm(path, compact=True), profile("mythos", sid)):
                    serialized = json.dumps(output)
                    for secret in ("target_spotlights", "remaining_spotlights",
                                   "completed_spotlights", "100 advisory Spotlights"):
                        self.assertNotIn(secret, serialized)
                private_pacing.provision(path, database, target=4)
                self.assertEqual(private_pacing.completion_status(path, database), private_pacing.NO)
                for i in range(5):
                    for request in ({"kind": "open", "id": f"fixture_{i}", "label": "Fixture"},
                                    {"kind": "complete", "id": f"fixture_{i}"}):
                        revision = mythos.digest(mythos.read(path))
                        mythos.narrative(path, request, revision)
                    expected_status = (private_pacing.NO if i < 2 else
                                       private_pacing.ALMOST if i == 2 else private_pacing.YES)
                    self.assertEqual(private_pacing.completion_status(path, database), expected_status)
                self.assertIsNone(mythos.read(path)["ending"])
                mythos.verify(mythos.read(path))


if __name__ == "__main__":
    unittest.main()

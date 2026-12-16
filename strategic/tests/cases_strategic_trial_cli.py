import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from age_runtime.interfaces.strategic_trial_cli import main, shortlist


class StrategicTrialCLITests(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parents[2]
        self.corpus = self.root / "docs/strategic-concerns-corpus.md"
        self.inventory = self.root / "strategic/scenarios/qualification/inventory.json"

    def test_exact_corpus_prompts(self):
        self.assertEqual(shortlist(self.corpus, ["DSC-007", "W-001"]), [
            {"id": "DSC-007", "text": "Earthquake"},
            {"id": "W-001", "text": "Rival leaders fall in love"}])
        for ids in ([], ["DSC-007", "DSC-007"], ["S-001"], ["missing"]):
            with self.assertRaises(ValueError):
                shortlist(self.corpus, ids)

    def test_explicit_entrypoint_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "result.json"
            args = ["--inventory", str(self.inventory),
                    "--scenario", "disputed-succession-synthetic",
                    "--actor", "council", "--model", "test-model",
                    "--corpus", str(self.corpus), "--concern", "DSC-007",
                    "--max-turns", "1", "--output", str(out)]
            def fake(opening, **kwargs):
                self.assertEqual(kwargs["model"], "test-model")
                self.assertEqual(kwargs["max_turns"], 1)
                self.assertEqual(kwargs["prompts"][0]["text"], "Earthquake")
                self.assertFalse(kwargs["approve_concern"]({"assessment": "test"}))
                return {"classification": "mocked", "opening": opening["state"]["turn"]}
            with patch("age_runtime.interfaces.strategic_trial_cli.paired", side_effect=fake), patch("builtins.input", return_value="n"):
                main(args)
            self.assertEqual(json.loads(out.read_text())["classification"], "mocked")
            with self.assertRaises(SystemExit):
                main(args)

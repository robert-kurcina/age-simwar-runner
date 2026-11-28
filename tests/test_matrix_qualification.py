"""Use the existing quarterly synthetic scenario to exercise private reports."""
import json
from pathlib import Path
import tempfile
import unittest

from age_runtime.core.matrix_qualification import choose, run_case
from age_runtime.core import private_play as play


class MatrixQualificationTests(unittest.TestCase):
    def test_preferences_and_restraint(self):
        rows = {"alternatives": [
            {"id": "blocked", "opening_feasibility": "prerequisite_unmet"},
            {"id": "legal", "opening_feasibility": "within_opening_limits",
             "cost": {"amount": 2}, "goal_tradeoffs": [{"goal": "g", "direction": "advances"}]}]}
        self.assertEqual(choose(rows, ["blocked", "legal"]), "legal")
        self.assertIsNone(choose(rows, []))
        self.assertEqual(choose(rows, goals=["g"]), "legal")
        self.assertIsNone(choose(rows, goals=[]))

    def test_complete_comparative_runs(self):
        scenario = json.loads((Path(__file__).resolve().parents[1] /
                              "scenarios/quarterly-matrix-synthetic.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "spec.json").write_text(json.dumps({"version": 1,
                "effective_date": "-1524-01-01", "scenario": scenario, "initial_refs": {}}))
            inventory = root / "inventory.json"
            inventory.write_text(json.dumps({"version": 1, "id": "qualification-test",
                "title": "Synthetic test", "groups": [{"id": "opening", "title": "Opening",
                "status": "provisional", "scenarios": [{"id": scenario["id"], "title": "Quarterly",
                "status": "draft-unreviewed", "spec": "spec.json",
                "player_factions": ["patron_a", "patron_b"]}]}]}))
            reports = []
            for label, preference in (("active", ["patron_a_routes"]), ("wait", [])):
                out = root / label
                report = run_case(inventory, scenario["id"], "patron_a", preference, out)
                reports.append(report)
                self.assertEqual(len(report["turns"]), 8)
                self.assertEqual(len(report["measurements"]), 9)
                self.assertEqual(report["qualification"], "scripted-mechanical-only")
                self.assertTrue(report["replay_verified"])
                self.assertTrue(play.briefing(play.verify(play.read(out / "turn-008.json")))["complete"])
                self.assertEqual(json.loads((out / "report.json").read_text()), report)
                self.assertTrue(all(row["checkpoint_bytes"] > 0 for row in report["measurements"]))
            self.assertEqual(reports[0]["opening_basis_digest"], reports[1]["opening_basis_digest"])
            self.assertEqual(reports[0]["turns"][0]["player_action"], "patron_a_routes")
            self.assertIsNone(reports[1]["turns"][0]["player_action"])
            with self.assertRaises(ValueError):
                run_case(inventory, scenario["id"], "patron_a", ["patron_b_routes"], root / "invalid")
            self.assertFalse((root / "invalid").exists())

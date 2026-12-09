"""Prospective fact-backed completion; objective closure is not an award."""
import copy
import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import mythos, player_recap, narrative_memory


class ObjectiveFactTests(unittest.TestCase):
    def setUp(self):
        self.state = mythos.initial("seal-beneath-city-dxd-economic-qualification", 43)
        self.state = self.change(self.state, "create", goal="Meet a visitor.")

    def change(self, state, operation, **fields):
        return mythos.establish_step(state, {"pc_objective": {
            "id": "pcgoal:visit", "operation": operation,
            "confirmation": "Player explicitly confirms " + operation, **fields}})

    def fact(self, state, ident="fact:visit", known_by=None, **fields):
        return mythos.establish_step(state, {"gm_fact": {
            "id": ident, "location": state["location"],
            "description": "The PC has met the visitor.",
            "basis": "Fixture private review of completed encounter.",
            "known_by": ["pc"] if known_by is None else known_by, **fields}})

    def test_fact_closes_without_mechanical_effect(self):
        s = self.fact(self.state)
        before = copy.deepcopy(s)
        closed = self.change(s, "achieve", fact="fact:visit")
        self.assertEqual(s, before)
        self.assertEqual({**closed, "history": before["history"]}, before)
        self.assertEqual(mythos.view(s)["pc_objectives"][0]["status"], "active")
        row = mythos.view(closed)["pc_objectives"][0]
        self.assertEqual(row["status"], "achieved")
        self.assertEqual(row["fact"], "fact:visit")
        self.assertNotIn("discovery", row)
        self.assertNotIn("private review", repr(row))
        self.assertEqual(player_recap.recap(mythos.view(closed))["pc_objectives"], [row])
        self.assertEqual(mythos.gm_context(closed, compact=True)["player_surface"]["pc_objectives"], [row])
        mythos.verify(s)
        mythos.verify(closed)
        with self.assertRaises(ValueError):
            self.change(closed, "achieve", fact="fact:visit")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "live.json"
            mythos.save(path, closed)
            mem = narrative_memory.inspect_checkpoint(path, scope="player", query="pcgoal:visit")
            self.assertTrue(any(e["data"] == row for e in mem["entries"]))

    def test_invalid_evidence_and_supersession(self):
        s = self.fact(self.state)
        for fields in ({}, {"fact": "fact:unknown"}, {"fact": []},
                       {"fact": "fact:visit", "discovery": "other"},
                       {"discovery": "unearned"}):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                self.change(s, "achieve", **fields)
        private = self.fact(self.state, known_by=[])
        with self.assertRaisesRegex(ValueError, "current player-known"):
            self.change(private, "achieve", fact="fact:visit")
        corrected = self.fact(s, ident="fact:correction", known_by=[], supersedes="fact:visit")
        with self.assertRaisesRegex(ValueError, "current player-known"):
            self.change(corrected, "achieve", fact="fact:visit")
        with self.assertRaises(ValueError):
            self.change(corrected, "achieve", fact="fact:correction")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "live.json"
            mythos.save(path, corrected)
            before = path.read_bytes()
            request = {"pc_objective": {"id": "pcgoal:visit", "operation": "achieve",
                       "confirmation": "Player confirms", "fact": "fact:visit"}}
            with self.assertRaises(ValueError):
                mythos.establish(path, request, mythos.digest(corrected))
            self.assertEqual(path.read_bytes(), before)
        mythos.verify(corrected)

    def test_legacy_discovery(self):
        # Use an actual authored discovery rather than injecting a string.
        s = self.change(self.state, "revise", goal="Record the seal’s pattern.")
        s = mythos.step(s, "accept_survey")
        s = mythos.step(s, "move:Chamber")
        s = mythos.step(s, "inspect_seal")
        self.assertTrue(s["discoveries"])
        discovery = s["discoveries"][-1]
        closed = self.change(s, "achieve", discovery=discovery)
        row = mythos.view(closed)["pc_objectives"][0]
        self.assertEqual(row["status"], "achieved")
        self.assertEqual(row["discovery"], discovery)
        self.assertNotIn("fact", row)
        self.assertEqual({**closed, "history": s["history"]}, s)
        mythos.verify(closed)


if __name__ == "__main__":
    unittest.main()

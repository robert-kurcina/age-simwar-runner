"""Compact history diagnostics describe direct collections, not loss of facts."""
import tempfile
import unittest
from pathlib import Path

from age_runtime.core.runner import save
from age_runtime.mythos import gm_facts, mythos, narrative_memory


class CompactFactFidelityTests(unittest.TestCase):
    def fixture(self, scenario, owner):
        state = mythos.initial(scenario, 42)
        def add(identity, description, known_by, location=None, **extra):
            nonlocal state
            state = mythos.establish_step(state, {"gm_fact": {
                "id": "fact:" + identity, "description": description,
                "known_by": known_by, "location": location,
                "basis": "Private diagnostic fixture", **extra}})
        add("old_local", "Old current local marker", ["pc"], state["location"])
        add("old_known", "Earlier known account", ["pc"])
        add("hidden_successor", "Unrevealed correction", [owner], supersedes="fact:old_known")
        add("old_private", "Unshared private evidence", [])
        for index in range(14):
            add(f"recent_{index:02}", f"Later entry number {index}", ["pc"])
        mythos.verify(state)
        return state

    def check_profile(self, scenario, owner):
        state = self.fixture(scenario, owner)
        revision = mythos.digest(state)
        full = mythos.gm_context(state)
        compact = mythos.gm_context(state, compact=True)
        self.assertEqual(full["player_surface"], compact["player_surface"])
        self.assertNotIn("history_scope", full)
        self.assertNotIn("history_scope", compact["player_surface"])
        self.assertNotIn("history_scope", mythos.view(state))
        complete = full["referee"]["gm_facts"]
        selected = compact["referee"]["gm_facts"]
        self.assertEqual(len(complete), 18)
        self.assertEqual(len(selected), 13)
        self.assertEqual(selected, gm_facts.context(state, compact=True))
        self.assertIn("fact:old_local", {e["id"] for e in selected})
        omitted = {e["id"] for e in complete} - {e["id"] for e in selected}
        self.assertEqual(compact["history_scope"]["omitted_counts"]["gm_facts"], len(omitted))
        self.assertIn("direct", compact["history_scope"]["guidance"])
        self.assertIn("fact:old_known", omitted)
        self.assertIn("fact:hidden_successor", omitted)
        self.assertEqual(compact, mythos.gm_context(state, compact=True))
        self.assertEqual(full["rendering_contract"], compact["rendering_contract"])
        self.assertEqual(revision, mythos.digest(state))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "game.json"
            save(path, state)
            saved = path.read_bytes()
            def lookup(scope, **filters):
                result = narrative_memory.inspect_checkpoint(path, scope=scope, kind="gm_fact", **filters)
                self.assertEqual(result["revision"], revision)
                return [e["data"] for e in result["entries"]]
            # GM retrieval can recover every omitted direct record by its ID.
            for identity in omitted:
                matches = [e for e in lookup("gm", query=identity) if e["id"] == identity]
                self.assertEqual(matches, [e for e in complete if e["id"] == identity])
            known = lookup("player", query="Earlier known account")
            self.assertEqual(len(known), 1)
            for field in ("basis", "known_by", "superseded_by"):
                self.assertNotIn(field, known[0])
            self.assertEqual(lookup("player", query="Unrevealed correction"), [])
            self.assertEqual(lookup("player", query="Unshared private evidence"), [])
            self.assertEqual(len(lookup("gm", actor=owner, query="Unrevealed correction")), 1)
            self.assertEqual(lookup("gm", actor="pc", query="Unrevealed correction"), [])
            self.assertEqual(path.read_bytes(), saved)
        mythos.verify(state)

    def test_authored_referee_compaction(self):
        self.check_profile("second-whistle-dxd-epistemic", "helen")

    def test_delegated_referee_compaction(self):
        self.check_profile("boothbay-integrated-s36", "vane")

    def test_no_omission_no_count(self):
        state = mythos.initial("seal-beneath-city-dxd-qualification", 42)
        before = mythos.digest(state)
        packet = mythos.gm_context(state, compact=True)
        self.assertEqual(packet["referee"]["gm_facts"], [])
        self.assertNotIn("gm_facts", packet["history_scope"]["omitted_counts"])
        self.assertIn("direct", packet["history_scope"]["guidance"])
        self.assertEqual(mythos.digest(state), before)
        mythos.verify(state)

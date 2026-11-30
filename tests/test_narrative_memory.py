"""Relational memory is a disposable index, not a second game state."""
import copy
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from age_runtime.mythos import mythos, narrative_memory
from age_runtime.core.runner import save


class NarrativeMemoryTests(unittest.TestCase):
    def test_verified_checkpoint_rebuild(self):
        opening = mythos.initial("boothbay-expanded", 17)
        state = mythos.establish_step(opening, {"details": [{
            "id": "inc:shipping_record", "kind": "object",
            "label": "Shipping record", "description": "A loose shipping record",
            "basis": "Local documentary material"}]})
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "session.json"
            save(path, state)
            before = path.read_bytes()
            first = narrative_memory.inspect_checkpoint(path, scope="player")
            second = narrative_memory.inspect_checkpoint(path, scope="player")
            self.assertEqual(first, second)
            self.assertEqual(first["revision"], mythos.digest(state))
            self.assertEqual(path.read_bytes(), before)
            self.assertTrue(any(e["kind"] == "detail" and
                                e["data"]["id"] == "inc:shipping_record"
                                for e in first["entries"]))
            self.assertTrue(narrative_memory.inspect_checkpoint(
                path, scope="gm", kind="private_actor")["entries"])
            self.assertFalse(narrative_memory.inspect_checkpoint(
                path, scope="player", kind="private_actor")["entries"])

    def test_scope_and_old_dialogue_retrieval(self):
        # Synthetic ledger isolates SQL visibility from dialogue adjudication.
        state = mythos.initial("boothbay-expanded", 42)
        actor, other = list(state["npcs"])[:2]
        state["dialogue"] = [
            {"id": i, "turn": i, "location": state["location"],
             "speaker": actor, "listener": "pc", "claim": "old needle" if i == 1 else "later",
             "speaker_intent": "private-intent", "speaker_stance": "believes"}
            for i in range(1, 30)]
        state["dialogue"].append({"id": 30, "turn": 30, "location": state["location"],
            "speaker": actor, "listener": other, "claim": "private-only-token",
            "speaker_intent": "sincere", "speaker_stance": "believes"})
        before = copy.deepcopy(state)
        public = mythos.view(state, full_history=True)
        with closing(narrative_memory.open_index(state, public, mythos.digest(state))) as db:
            result = narrative_memory.retrieve(db, scope="player", actor=actor, query="OLD NEEDLE")
            self.assertEqual(len(result), 1)
            self.assertEqual(result[0]["data"]["id"], 1)
            self.assertNotIn("speaker_intent", result[0]["data"])
            self.assertFalse(narrative_memory.retrieve(db, scope="player", query="private-only-token"))
            self.assertEqual(len(narrative_memory.retrieve(db, scope="gm", query="private-only-token")), 1)
            self.assertFalse(narrative_memory.retrieve(db, scope="player", query="' OR 1=1 --"))
            with self.assertRaises(ValueError):
                narrative_memory.retrieve(db, scope="unknown")
        self.assertEqual(state, before)

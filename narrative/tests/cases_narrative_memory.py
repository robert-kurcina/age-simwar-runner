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

    def test_private_provenance_and_thread_links(self):
        state = mythos.initial("boothbay-expanded", 17)
        _, rules = mythos.load("boothbay-expanded")
        tid, thread = next(iter(rules["mystery_graph"]["threads"].items()))
        pid = thread["evidence"][0]
        actor = next(iter(state["npcs"]))
        # Synthetic contradictory testimony exercises the derived knowledge
        # index without treating its content as established world truth.
        state["dialogue"] = [
            {"id": i, "turn": i, "location": state["location"],
             "speaker": actor, "listener": "pc", "claim": claim,
             "proposition": pid, "asserts": asserts,
             "speaker_intent": "unstated", "speaker_stance": "unstated",
             "listener_stance": "unstated"}
            for i, (claim, asserts) in enumerate(
                [("account A", True), ("account B", False)], 1)
        ]
        before = copy.deepcopy(state)
        public = mythos.view(state, full_history=True)
        with closing(narrative_memory.open_index(
                state, public, mythos.digest(state), rules=rules)) as db:
            records = narrative_memory.retrieve(db, scope="gm", proposition=pid)
            prop = next(e["data"] for e in records if e["kind"] == "proposition")
            access = prop["actors"]["pc"]["access"]
            self.assertEqual({s["asserts"] for s in access
                              if s["kind"] == "received_claim"}, {True, False})
            self.assertEqual(len([e for e in records if e["kind"] == "private_dialogue"]), 2)
            linked = narrative_memory.retrieve(db, scope="gm", thread=tid)
            self.assertTrue(any(e["kind"] == "mystery_thread" for e in linked))
            self.assertTrue(any(e["kind"] == "proposition" and e["data"]["id"] == pid
                                for e in linked))
            self.assertFalse(narrative_memory.retrieve(db, scope="player", kind="proposition"))
            self.assertFalse(narrative_memory.retrieve(db, scope="player", kind="mystery_thread"))
            with self.assertRaises(ValueError):
                narrative_memory.retrieve(db, scope="player", thread=tid)
            claims = narrative_memory.retrieve(db, scope="player", kind="dialogue")
            self.assertEqual({e["data"]["claim"] for e in claims}, {"account A", "account B"})
            self.assertTrue(all("proposition" not in e["data"] and "asserts" not in e["data"]
                                for e in claims))
        self.assertEqual(state, before)

    def test_contextual_recall_prioritizes_old_significant_exchange(self):
        state = mythos.initial("boothbay-expanded", 42)
        _, rules = mythos.load("boothbay-expanded")
        actor, other = list(state["npcs"])[:2]
        state["dialogue"] = [
            {"id": i, "turn": i, "location": state["location"],
             "speaker": actor, "listener": "pc",
             "claim": "old significant account" if i == 1 else "routine exchange",
             "speaker_intent": "unstated", "speaker_stance": "unstated",
             **({"npc_reaction": {"significance": "important"}} if i == 1 else {})}
            for i in range(1, 30)]
        state["dialogue"].append({
            "id": 30, "turn": 30, "location": state["location"],
            "speaker": actor, "listener": other, "claim": "private-only-account",
            "speaker_intent": "sincere", "speaker_stance": "unstated"})
        before = copy.deepcopy(state)
        public = mythos.view(state, full_history=True)
        with closing(narrative_memory.open_index(
                state, public, mythos.digest(state), rules=rules)) as db:
            result = narrative_memory.contextual(db, state, [actor])
            self.assertEqual(result, narrative_memory.contextual(db, state, [actor]))
            self.assertLessEqual(len(result["player_recollections"]) +
                                 len(result["private_continuity"]), 12)
            old = next(e for e in result["player_recollections"]
                       if e["kind"] == "dialogue" and e["data"]["id"] == 1)
            self.assertNotIn("npc_reaction", old["data"])
            self.assertNotIn("private-only-account", str(result["player_recollections"]))
            self.assertIn("private-only-account", str(result["private_continuity"]))
        self.assertEqual(state, before)

    def test_resolved_commitment_callback_is_participant_scoped(self):
        # Synthetic index fixture: isolates ranking from agreement adjudication.
        state = mythos.initial("boothbay-expanded", 42)
        actor, other = list(state["npcs"])[:2]
        loc = state["location"]
        state["dialogue"] = [
            {"id": i, "turn": i, "location": loc, "speaker": actor,
             "listener": "pc", "claim": "routine exchange",
             "speaker_intent": "unstated", "speaker_stance": "unstated"}
            for i in range(1, 30)]
        before = copy.deepcopy(state)
        public = mythos.view(state, full_history=True)
        public["narrative_agreements"] = [
            {"id": ident, "npc": npc, "kind": kind, "status": status,
             "terms": ident, "turn": 0, "location": loc}
            for ident, npc, kind, status in (
                ("agr:fulfilled", actor, "commitment", "fulfilled"),
                ("agr:broken", actor, "commitment", "broken"),
                ("agr:active", actor, "commitment", "active"),
                ("agr:unrelated", other, "commitment", "fulfilled"),
                ("agr:revoked", actor, "permission", "revoked"))]
        with closing(narrative_memory.open_index(
                state, public, mythos.digest(state))) as db:
            result = narrative_memory.contextual(db, state, [actor], limit=6)
            self.assertEqual(result, narrative_memory.contextual(
                db, state, [actor], limit=6))
            recollections = result["player_recollections"]
            agreements = [r for r in recollections if r["kind"] == "agreement"]
            self.assertEqual([r["data"]["id"] for r in agreements],
                             ["agr:active", "agr:fulfilled", "agr:broken"])
            self.assertIn("active_obligation", agreements[0]["reasons"])
            for record in agreements[1:]:
                self.assertIn("resolved_commitment", record["reasons"])
                self.assertNotIn("active_obligation", record["reasons"])
            self.assertLessEqual(len(recollections) +
                                 len(result["private_continuity"]), 6)
            # Returning to the same location without the participant is
            # insufficient to promote a concluded commitment.
            absent = narrative_memory.contextual(db, state, [other], limit=6)
            self.assertFalse(any(
                r["data"].get("id") in ("agr:fulfilled", "agr:broken")
                and "resolved_commitment" in r["reasons"]
                for r in absent["player_recollections"]))
            # Exact lookup continues to expose the unchanged public record.
            self.assertEqual(len(narrative_memory.retrieve(
                db, scope="player", kind="agreement", actor=actor)), 4)
        self.assertEqual(state, before)

    def test_compact_gm_context_contains_scoped_memory(self):
        state = mythos.initial("boothbay-expanded", 17)
        before = copy.deepcopy(state)
        packet = mythos.gm_context(state, compact=True)
        self.assertIn("contextual_memory", packet["referee"])
        self.assertNotIn("contextual_memory", packet["player_surface"])
        self.assertNotIn("contextual_memory", mythos.view(state))
        self.assertEqual(packet, mythos.gm_context(state, compact=True))
        self.assertEqual(state, before)


    def test_rendering_contract_is_private_and_survives_context_compaction(self):
        from age_runtime.mythos import projections
        for sid in ("boothbay-integrated", "castine"):
            with self.subTest(scenario=sid):
                state = mythos.initial(sid, 17)
                before = copy.deepcopy(state)
                full = mythos.gm_context(state)
                compact = mythos.gm_context(state, compact=True)
                self.assertEqual(next(iter(full)), "rendering_contract")
                self.assertEqual(next(iter(compact)), "rendering_contract")
                contract = full["rendering_contract"]
                self.assertEqual(contract, compact["rendering_contract"])
                self.assertEqual(contract["purpose"], "narrative_rendering")
                self.assertIn("cohesive paragraphs", contract["instruction"])
                self.assertIn("perceivable expression", contract["instruction"])
                self.assertNotIn("rendering_contract", mythos.view(state))
                self.assertNotIn("rendering_contract", full["player_surface"])
                self.assertEqual(state, before)
                # Pure projection helper: terminal guidance replaces, not
                # supplements, the active prose contract.
                ended = dict(state, ending={"reason": "depart"})
                terminal = projections.rendering_contract(ended)
                self.assertEqual(terminal["purpose"], "terminal_epilogue")
                self.assertIn("No further gameplay", terminal["instruction"])
                mythos.verify(state)

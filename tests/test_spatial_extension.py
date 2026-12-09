"""Bounded AS.2 fixture, not a playable hall or new Adventure source."""
import copy
from datetime import datetime, timedelta
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from age_runtime.mythos import mythos, spatial_extension, gm_facts, narrative_memory
from age_runtime.mythos.role_history import RoleHistory


def fixture(state, known_by=None):
    return mythos.establish_step(state, {"gm_fact": {
        "id": "fact:as2_fixture", "location": state["location"],
        "description": "A synthetic clear stair reaches Audit Landing in two minutes each way.",
        "basis": "Disposable fixture only.",
        "known_by": ["pc"] if known_by is None else known_by}})


def declaration(**changes):
    return {"spatial_extension": dict({"destination": "Audit Landing",
        "description": "Synthetic landing.", "route_fact": "fact:as2_fixture",
        "seconds": 120, "terrain": "Clear", "return_route": True}, **changes)}


class SpatialExtensionTests(unittest.TestCase):
    def setUp(self):
        self.state = mythos.step(mythos.initial(spatial_extension.PROFILE, 43), "move:Approach")
        self.ready = fixture(self.state)

    def test_prospective_leaf_and_replay(self):
        base = mythos.load(self.state["scenario"])
        before = copy.deepcopy(self.ready)
        self.assertNotIn("Audit Landing", {r["destination"] for r in mythos.view(before)["scene"]["routes"]})
        admitted = mythos.establish_step(self.ready, declaration())
        self.assertEqual(self.ready, before)
        self.assertEqual({k for k in admitted if admitted[k] != before.get(k)}, {"history", "spatial_extension"})
        self.assertEqual(admitted["source"], before["source"])
        self.assertEqual(mythos.load(before["scenario"]), base)
        mythos.verify(before)
        mythos.verify(admitted)
        self.assertIn("Audit Landing", {r["destination"] for r in mythos.view(admitted)["scene"]["routes"]})
        arrived = mythos.step(admitted, "move:Audit Landing")
        self.assertEqual(arrived["location"], "Audit Landing")
        self.assertEqual(datetime.fromisoformat(arrived["time"]) - datetime.fromisoformat(admitted["time"]), timedelta(seconds=120))
        self.assertEqual(mythos.view(arrived)["scene"]["description"], "Synthetic landing.")
        self.assertEqual(arrived["npcs"].keys(), admitted["npcs"].keys())
        self.assertTrue(all(n["location"] != "Audit Landing" for n in arrived["npcs"].values()))
        self.assertFalse(mythos.view(arrived)["capability_book"]["local_magic_actions"])
        self.assertEqual(mythos.gm_context(arrived, compact=True)["referee"]["location_basis"]["features"], "Synthetic landing.")
        arrived = mythos.narrative_step(arrived, {"kind": "new_scene", "id": "survey", "basis": "Synthetic arrival."})
        self.assertEqual(arrived["pacing"]["scene_changes"][-1]["turn"], arrived["turn"])
        returned = mythos.step(arrived, "move:Approach")
        self.assertEqual(returned["location"], "Approach")
        mythos.verify(returned)
        self.assertEqual(mythos.load(before["scenario"]), base)
        with self.assertRaises(ValueError):
            mythos.establish_step(admitted, declaration(destination="Second Landing"))

    def test_reject_invalid_and_unknown_scope(self):
        with self.assertRaises(ValueError):
            mythos.establish_step(self.state, declaration())
        for change in ({"destination": "approach"}, {"destination": "bad:location"},
                       {"seconds": True}, {"seconds": 0}, {"seconds": 3601},
                       {"terrain": "Impassable"}, {"return_route": "yes"},
                       {"description": ""}, {"extra": "arbitrary overlay"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                mythos.establish_step(self.ready, declaration(**change))
        private = fixture(self.state, [])
        with self.assertRaises(ValueError):
            mythos.establish_step(private, declaration())
        remote = mythos.step(self.ready, "move:Chamber")
        with self.assertRaises(ValueError):
            mythos.establish_step(remote, declaration())
        superseded = mythos.establish_step(self.ready, {"gm_fact": {
            "id": "fact:as2_correction", "location": "Approach", "description": "Stair absent.",
            "basis": "Fixture correction.", "known_by": ["pc"], "supersedes": "fact:as2_fixture"}})
        with self.assertRaises(ValueError):
            mythos.establish_step(superseded, declaration())
        other = fixture(mythos.initial("seal-beneath-city-dxd-qualification", 43))
        with self.assertRaises(ValueError):
            mythos.establish_step(other, declaration())

    def test_quiescent_gate_and_standalone(self):
        opened = mythos.narrative_step(self.ready, {"kind": "open", "id": "audit", "label": "Fixture"})
        with self.assertRaises(ValueError):
            mythos.establish_step(opened, declaration())
        for change in ({"ending": {"reason": "fixture"}}, {"pending_morale": {"fixture": True}}):
            with self.assertRaises(ValueError):
                mythos.establish_step(dict(self.ready, **change), declaration())
        # Even a profile with batching enabled cannot smuggle an extension
        # into a compound transaction. This synthetic flag is not admission.
        story, rules = mythos.load(self.ready["scenario"])
        rules["narrative_batch"] = True
        with patch.object(mythos, "load", return_value=(story, rules)):
            with self.assertRaisesRegex(ValueError, "standalone"):
                mythos.batch_step(self.ready, {"operations": [{"establish": declaration()}]})

    def test_one_way_and_existing_interruption_path(self):
        one_way = mythos.establish_step(self.ready, declaration(return_route=False))
        arrived = mythos.step(one_way, "move:Audit Landing")
        self.assertFalse(mythos.view(arrived)["scene"]["routes"])
        mythos.verify(arrived)
        admitted = mythos.establish_step(self.ready, declaration())
        # Inject only the existing activity interruption return in an isolated
        # unit test; this is not a real injury/event or replayable gameplay.
        with patch.object(mythos, "activity_segment", return_value="compulsory_interruption"):
            interrupted = mythos.step(admitted, "move:Audit Landing")
        self.assertEqual(interrupted["location"], admitted["location"])
        self.assertEqual(interrupted["last_result"]["interrupted"], "compulsory_interruption")
        self.assertEqual(interrupted["transitions"], admitted["transitions"])

    def test_atomic_commit_and_role_restore(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cp = root / "live.json"
            mythos.save(cp, self.ready)
            h = RoleHistory(cp, root / "roles.sqlite")
            h.create()
            original = cp.read_bytes()
            revision = mythos.digest(self.ready)
            for req, rev in ((declaration(seconds=0), revision), (declaration(), "stale")):
                with self.assertRaises(ValueError):
                    mythos.establish(cp, req, rev)
                self.assertEqual(cp.read_bytes(), original)
            h.stage_native({"establish": declaration()})
            mythos.establish(cp, declaration(), revision)
            self.assertEqual(h.reconcile(), "committed")
            current = mythos.read(cp)
            h.backup(root / "pair")
            fork = RoleHistory(root / "fork.json", root / "fork.sqlite")
            fork.fork(root / "pair")
            self.assertEqual(fork.reconcile(), "settled")
            self.assertEqual(mythos.read(fork.checkpoint), current)
            packet = fork.prepare("player", "fixture", {"fiction": "Synthetic route."})
            self.assertEqual(packet["projection"], mythos.view(current))
            mem = narrative_memory.inspect_checkpoint(cp, scope="player", query="Audit Landing")
            self.assertTrue(mem["entries"])
            self.assertNotIn("basis", mem["entries"][0]["data"])
            self.assertNotIn("fact:as2_fixture", {f["id"] for f in gm_facts.projection(current, actor="examiner")})
            tampered = copy.deepcopy(current)
            tampered["spatial_extension"]["seconds"] = 5
            with self.assertRaises(ValueError):
                mythos.verify(tampered)


if __name__ == "__main__":
    unittest.main()

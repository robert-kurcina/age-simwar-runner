import copy
import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import mythos, narrative_memory, gm_facts


SID = "boothbay-integrated-s36"
BOOM = {"id": "fact:boom_failure", "location": "Harbor Docks",
        "description": "The loading boom has fallen across the approach, trapping a dockworker.",
        "basis": "GM establishes collapse during structural instability.",
        "known_by": ["pc"]}


class GMFactTests(unittest.TestCase):
    def test_improvised_calamity_persists_without_native_mutation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "session.json"
            before = mythos.start(SID, path, 27)
            original = mythos.read(path)
            public = mythos.establish(path, {"gm_fact": BOOM}, before["revision"])
            state = mythos.read(path)
            self.assertEqual(public["gm_facts"][0]["description"], BOOM["description"])
            self.assertNotIn("basis", public["gm_facts"][0])
            for key in ("time", "turn", "dxd", "flags", "resources", "npcs"):
                self.assertEqual(state[key], original[key])
            self.assertEqual(mythos.inspect(path), public)
            mythos.verify(state)
            for compact in (True, False):
                context = mythos.inspect_gm(path, compact=compact)
                self.assertEqual(context["referee"]["gm_facts"][0]["basis"], BOOM["basis"])
            found = narrative_memory.inspect_checkpoint(path, scope="player", kind="gm_fact", query="loading boom")
            self.assertEqual(found["entries"][0]["data"], public["gm_facts"][0])
            # Duplicate/stale identity cannot overwrite an established fact.
            saved = path.read_bytes()
            with self.assertRaises(ValueError):
                mythos.establish(path, {"gm_fact": BOOM}, public["revision"])
            self.assertEqual(saved, path.read_bytes())

    def test_private_successor_and_earned_disclosure(self):
        state = mythos.initial(SID, 27)
        state = mythos.establish_step(state, {"gm_fact": BOOM})
        state = mythos.establish_step(state, {"gm_fact": {
            **BOOM, "id": "fact:boom_rescue", "description": "The worker has been freed.",
            "known_by": ["vane"], "supersedes": BOOM["id"]}})
        player = mythos.view(state)
        self.assertNotIn("freed", str(player))
        self.assertNotIn("superseded_by", player["gm_facts"][0])
        self.assertEqual(gm_facts.projection(state, actor="vane")[0]["id"], "fact:boom_rescue")
        with narrative_memory.open_index(state, mythos.view(state, full_history=True), mythos.digest(state)) as db:
            self.assertFalse(narrative_memory.retrieve(db, scope="player", kind="gm_fact", query="freed"))
            self.assertEqual(len(narrative_memory.retrieve(db, scope="gm", kind="gm_fact", actor="vane")), 1)
        state = mythos.establish_step(state, {"gm_fact_disclosure": {
            "id": "fact:boom_rescue", "known_by": ["pc"], "basis": "The freed worker returns to the dock."}})
        player = mythos.view(state)
        self.assertEqual(player["gm_facts"][0]["superseded_by"], "fact:boom_rescue")
        self.assertEqual(player["gm_facts"][1]["supersedes"], BOOM["id"])
        self.assertNotIn("basis", player["gm_facts"][1])
        mythos.verify(state)
        tampered = copy.deepcopy(state)
        tampered["gm_facts"][0]["description"] = "Rewritten history"
        with self.assertRaisesRegex(ValueError, "replay mismatch"):
            mythos.verify(tampered)

    def test_reject_invalid_scope_and_unapproved_mechanical_fields(self):
        state = mythos.initial(SID, 27)
        for changed in ({"known_by": ["not-an-actor"]},
                        {"location": "unmapped-location"},
                        {"injury": 6}, {"supersedes": "fact:missing"}):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                mythos.establish_step(state, {"gm_fact": {**BOOM, **changed}})
        self.assertNotIn("gm_facts", state)
        mythos.verify(state)

    def test_timing_projection_after_adjustment_and_lock(self):
        state = mythos.initial(SID, 27)
        state = mythos.step(state, "wait:120")
        state = mythos.step(state, "wait:60")
        state = mythos.establish_step(state, {"dramatic_timing": {
            "clock": "lower_landing_failure", "seconds": -600,
            "basis": "Additional working load accelerates failure."}})
        state = mythos.establish_step(state, {"dramatic_timing_lock": {
            "clock": "lower_landing_failure", "basis": "Timing now established."}})
        # The lower landing clock is not itself a registered cascade node.
        # Its non-mark ledger entries must not break any cascade projection.
        for compact in (True, False):
            context = mythos.gm_context(state, compact=compact)
            self.assertTrue(context["referee"]["fear_cascades"]["nodes"])
        mythos.verify(state)

        # At 13:00 crab migration activates the registered fragment cascade.
        state = mythos.step(state, "wait:120")
        state = mythos.establish_step(state, {"dramatic_timing": {
            "clock": "fragment_dispersal", "seconds": -600,
            "basis": "Wet channel accelerates fragment transport."}})
        state = mythos.establish_step(state, {"dramatic_timing_lock": {
            "clock": "fragment_dispersal", "basis": "Timing now established."}})
        for compact in (True, False):
            context = mythos.gm_context(state, compact=compact)
            node = next(x for x in context["referee"]["fear_cascades"]["nodes"]
                        if x["clock"] == "fragment_dispersal")
            self.assertEqual(node["next_mark_seconds"], 6600)
            self.assertIsNone(node["last_mark"])
        mythos.verify(state)

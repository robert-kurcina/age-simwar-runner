"""Versioned ad hoc activity receipts without changing historical replay or dice."""
import copy
import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import mythos

SID = "second-whistle-dxd-epistemic"


def fact(state, identity="hazard"):
    return {"gm_fact": {"id": "fact:" + identity, "location": state["location"],
                        "description": "A controlled local hazard.",
                        "basis": "Instrumentation regression fixture.", "known_by": ["pc"]}}


def request(mode, identity="hazard"):
    common = {"kind": "native_adjudication", "fact": "fact:" + identity,
              "basis": "Accepted local exposure.", "stakes": "Controlled fixture.",
              "seconds": 1, "resolution": mode}
    if mode == "test":
        common.update(test={"attribute": "REF", "tn": 10, "significance": "important", "decision": True},
                      dice={"favor": 0, "drama": 0})
    elif mode == "morale":
        common.update(morale={"kind": "shock", "trigger": "amazement"}, dice={"favor": 0, "drama": 0})
    else:
        common.update(exposure={"concerns": {"stress": 10}},
                      epistemic_shock={"revelation": "fact:" + identity, "acute": True})
    return common


def opened(state):
    return mythos.narrative_step(state, {"kind": "open", "id": "s1", "label": "Observe hazard"})


class NativeActivityReceiptTests(unittest.TestCase):
    def test_exact_legacy_and_versioned_mechanical_equivalence(self):
        for mode in ("test", "morale", "certain"):
            with self.subTest(mode=mode):
                state = opened(mythos.initial(SID, 42))
                state = mythos.establish_step(state, fact(state))
                legacy = mythos.narrative_step(state, request(mode))
                marked = mythos.narrative_step(state, dict(request(mode), activity_receipt="v1"))
                self.assertEqual(legacy["pacing"]["spotlights"][0]["activities"], [])
                receipt = marked["pacing"]["spotlights"][0]["activities"]
                self.assertEqual(receipt, [{"turn": marked["turn"], "action": "native:fact:hazard",
                                           "scene": marked["pacing"]["scene"],
                                           "success": marked["last_result"]["success"],
                                           "scene_instance": len(marked["pacing"]["scene_changes"])}])
                comparison = copy.deepcopy(marked)
                comparison["pacing"]["spotlights"][0]["activities"].clear()
                comparison["history"][-1]["narrative"].pop("activity_receipt")
                self.assertEqual(legacy, comparison)
                mythos.verify(legacy)
                mythos.verify(marked)
                with self.assertRaises(ValueError):
                    mythos.narrative_step(state, dict(request(mode), activity_receipt="unknown"))

    def test_live_stamp_and_mixed_history_replay(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "session.json"
            state = opened(mythos.initial(SID, 42))
            state = mythos.establish_step(state, fact(state, "prior"))
            state = mythos.narrative_step(state, request("test", "prior"))
            state = mythos.establish_step(state, fact(state))
            mythos.save(path, state)
            req = request("test")
            mythos.narrative(path, req, mythos.digest(state))
            self.assertNotIn("activity_receipt", req)
            result = mythos.read(path)
            self.assertEqual(result["history"][-1]["narrative"]["activity_receipt"], "v1")
            self.assertEqual([a["action"] for a in result["pacing"]["spotlights"][0]["activities"]],
                             ["native:fact:hazard"])
            mythos.verify(result)
            mythos.narrative(path, {"kind": "complete", "id": "s1"}, mythos.digest(result))
            mythos.verify(mythos.read(path))

    def test_no_spotlight_does_not_create_one(self):
        state = mythos.initial(SID, 42)
        state = mythos.establish_step(state, fact(state))
        result = mythos.narrative_step(state, dict(request("test"), activity_receipt="v1"))
        self.assertEqual(result["pacing"]["spotlights"], [])
        mythos.verify(result)

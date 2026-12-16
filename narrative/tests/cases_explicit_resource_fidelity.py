"""Compatibility diagnostics: explicit resource choices and committed Test receipts."""
import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import mythos


class ExplicitResourceFidelityTests(unittest.TestCase):
    @staticmethod
    def fact(state, ident):
        return mythos.establish_step(state, {"gm_fact": {
            "id": "fact:" + ident, "location": state["location"],
            "description": "Reviewed local circumstance for a controlled Test.",
            "basis": "Diagnostic fixture, not an Adventure occurrence.", "known_by": ["pc"]}})

    def check_receipt(self, start, result, favor, drama, *, explicit=True):
        before, after = start["dxd"], result["dxd"]
        self.assertEqual(len(after["tests"]), len(before["tests"]) + 1)
        entry = after["tests"][-1]
        inputs = entry["inputs"]
        self.assertEqual(inputs.get("favor", inputs.get("active_favor")), favor)
        self.assertEqual(entry["drama_context"]["spent"], drama)
        if explicit:
            self.assertEqual(entry["dice_allocation"], {"favor": favor, "drama": drama})
        else:
            self.assertNotIn("dice_allocation", entry)
        self.assertEqual(after["favor"], before["favor"] - favor)
        self.assertEqual(after["drama"]["available"], before["drama"]["available"] - drama)
        mythos.verify(result)
        return entry

    def test_authored_survey_partial_and_complete_allocations(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "session.json"
            mythos.start("second-whistle-dxd-epistemic", path, 42)
            for action in ("arrange_shutdown", "move:Winding Room Ruins"):
                mythos.act(path, action, mythos.digest(mythos.read(path)))
            state = mythos.read(path)
            snapshot = path.read_bytes()
            # Invalid expenditure rejects atomically, including on a non-Test.
            for action, dice in (("survey_lower_access", {"favor": 2, "drama": 0}),
                                 ("move:Mill Yard", {"favor": 0, "drama": 0})):
                with self.assertRaises(ValueError):
                    mythos.act(path, action, mythos.digest(state), {"action": action, "dice": dice})
                self.assertEqual(path.read_bytes(), snapshot)
            action = "survey_lower_access"
            # Omission preserves legacy policy. A partial dice object is NOT
            # proof of consent to the resulting Favor expenditure.
            for dice, favor in ((None, 1), ({"drama": 0}, 1),
                                ({"favor": 0, "drama": 0}, 0),
                                ({"favor": 1, "drama": 0}, 1)):
                proposal = {"action": action, "dice": dice} if dice is not None else None
                result = mythos.step(state, action, proposal)
                self.check_receipt(state, result, favor, 0, explicit=dice is not None)
                if dice is None:
                    self.assertNotIn("adjudication", result["last_result"])
                    self.assertEqual(result["history"][-1], action)
                else:
                    self.assertEqual(result["history"][-1]["proposal"]["dice"], dice)
            self.assertEqual(path.read_bytes(), snapshot)

    def test_fact_linked_allocation_requires_explicit_favor_for_zero(self):
        state = self.fact(mythos.initial("second-whistle-dxd-epistemic", 42), "obstacle")
        request = {"kind": "native_adjudication", "fact": "fact:obstacle",
                   "basis": "Reviewed assessment", "stakes": "Assess the obstacle",
                   "seconds": 1, "resolution": "test", "test": {
                       "attribute": "INT", "tn": 7, "significance": "important", "decision": False}}
        rev = mythos.digest(state)
        with self.assertRaisesRegex(ValueError, "explicit player dice allocation required"):
            mythos.narrative_step(state, request)
        for dice, favor in (({"drama": 0}, 1), ({"favor": 0, "drama": 0}, 0)):
            result = mythos.narrative_step(state, dict(request, dice=dice))
            self.check_receipt(state, result, favor, 0)
            self.assertEqual(result["history"][-1]["narrative"]["dice"], dice)
        self.assertEqual(mythos.digest(state), rev)

    def test_earned_drama_spend_and_receipt(self):
        state = mythos.initial("seal-beneath-city-dxd-qualification", 42)
        for action in ("move:Approach", "move:Chamber"):
            state = mythos.step(state, action)
        for _ in range(35):
            if "salvagers_present" in state["flags"]:
                break
            state = mythos.step(state, "observe")
        state = mythos.step(state, "observe_salvagers")
        state = mythos.narrative_step(state, {"kind": "open", "id": "claim", "label": "Competing claims"})
        state = mythos.step(state, "negotiate_salvage", {"action": "negotiate_salvage",
            "hook": "professional_accountability", "dice": {"favor": 0, "drama": 0}})
        state = mythos.narrative_step(state, {"kind": "drama_award", "test": len(state["dxd"]["tests"]) - 1,
                                              "affordance": "character_hook"})
        self.assertEqual(state["dxd"]["drama"]["available"], 1)
        state = self.fact(state, "assessment")
        request = {"kind": "native_adjudication", "fact": "fact:assessment",
                   "basis": "Reviewed assessment", "stakes": "Determine a local fact",
                   "seconds": 1, "resolution": "test", "test": {
                       "attribute": "INT", "tn": 7, "significance": "important", "decision": False},
                   "dice": {"favor": 0, "drama": 1}}
        result = mythos.narrative_step(state, request)
        receipt = self.check_receipt(state, result, 0, 1)
        self.assertEqual(receipt["inputs"]["base"], 3)
        self.assertEqual(result["dxd"]["drama"]["expenditures"][-1]["reference"],
                         "test:" + str(len(state["dxd"]["tests"])))
        self.assertEqual(result["dxd"]["drama"]["expenditures"][-1]["amount"], 1)
        with self.assertRaises(ValueError):
            mythos.narrative_step(result, request)

    def test_pending_fear_is_a_separate_allocation(self):
        from tests.test_confirmed_damage import SID, hit, request
        for seed in range(1, 65):
            initial = hit(mythos.initial(SID, seed))
            pending = mythos.narrative_step(initial, request())
            if pending.get("pending_morale"):
                break
        else:
            self.fail("No pending Fear in reviewed fixture")
        self.assertEqual(pending["dxd"]["favor"], initial["dxd"]["favor"])
        self.assertEqual(len(pending["dxd"]["tests"]), len(initial["dxd"]["tests"]))
        self.assertEqual(len(pending["dxd"]["confirmed_damage"]), 1)
        for dice, favor in (({"drama": 0}, 1), ({"favor": 0, "drama": 0}, 0),
                            ({"favor": 1, "drama": 0}, 1)):
            result = mythos.narrative_step(pending, {"kind": "resolve_morale", "dice": dice})
            self.check_receipt(pending, result, favor, 0)
            self.assertEqual(result["time"], pending["time"])
            self.assertEqual(result["turn"], pending["turn"])
            self.assertFalse(result.get("pending_morale"))
            self.assertEqual(len(result["dxd"]["confirmed_damage"]), 1)
            with self.assertRaises(ValueError):
                mythos.narrative_step(result, {"kind": "resolve_morale", "dice": dice})

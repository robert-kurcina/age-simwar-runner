import json
from copy import deepcopy
from pathlib import Path
import unittest
from unittest.mock import patch

from strategic.runtime import runner, strategic_attention as attention
from strategic.runtime.observations import observe
from strategic.runtime.strategic_direction import state_only_staff_prompt


class StrategicAttentionTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[2] / "strategic/scenarios/qualification"
        self.s = json.loads((root / "estuary-assurance-state-only.json").read_text())
        opening = json.loads((root / "estuary-assurance-state-only-opening.json").read_text())
        self.state = runner.initialize(self.s)
        self.state = runner.establish_context(self.s, self.state, runner.digest(self.state), opening)

    def review(self, state=None, **kwargs):
        return attention.projection(self.s, self.state if state is None else state,
                                    boundary="decision", **kwargs)

    def test_private_read_only_and_bounded(self):
        before = runner.digest(self.state)
        packet = self.review(focus=["south"])
        self.assertEqual(packet["revision"], before)
        self.assertTrue(any(e["source"].get("id") == "inc:south"
                            for r in packet["reminders"] for e in r["evidence"]))
        self.assertLessEqual(len(packet["reminders"]), attention.MAX_REMINDERS)
        for kind in {r["kind"] for r in packet["reminders"]}:
            self.assertLessEqual(sum(r["kind"] == kind for r in packet["reminders"]), attention.MAX_PER_KIND)
        self.assertEqual(packet, self.review(focus=["south"]))
        self.assertEqual(runner.digest(self.state), before)
        brief = state_only_staff_prompt(self.s, self.state, "north", initiative="north")
        self.assertNotIn("inc:south", brief)
        self.assertNotIn("referee-only; never transmit to factions", brief)
        self.assertEqual(json.loads(brief.split("\n", 1)[1])["observation"],
                         observe(self.s, self.state, "north"))

    def test_historical_callback_and_stale_checkpoint(self):
        old = observe(self.s, self.state, "north")["established_context"]["inc:north"]["description"]
        state = runner.establish_context(self.s, self.state, runner.digest(self.state),
            {"changes": [{"id": "inc:north", "before": old, "after": "A revised institutional policy.",
                          "basis": "Synthetic test"}]})
        for _ in range(2):
            state = runner.advance(self.s, state)
        review = self.review(state, focus=["inc:north"])
        callback = next(r for r in review["reminders"] if r["kind"] == "callback")
        self.assertEqual(callback["evidence"][0]["excerpt"], attention.excerpt(old))
        self.assertEqual(callback["evidence"][1]["excerpt"], "A revised institutional policy.")
        self.assertNotEqual(review["revision"], self.review()["revision"])
        broken = deepcopy(state)
        broken["minute"] += 1
        with self.assertRaises(ValueError):
            self.review(broken)
        with self.assertRaises(ValueError):
            self.review(focus=["inc:invented"])

    def test_terminal_and_quiet_controls(self):
        state = self.state
        while state["minute"] < self.s["end_minute"]:
            state = runner.advance(self.s, state)
        self.assertTrue(self.review(state)["terminal"])
        self.assertEqual(self.review(state)["reminders"], [])
        blank = runner.initialize(self.s)
        self.assertEqual(self.review(blank)["reminders"], [])
        self.assertEqual(attention.projection(self.s, self.state, boundary="closure")["reminders"], [])
        with self.assertRaises(ValueError):
            attention.projection(self.s, state, boundary="invent")

    def test_private_prompt_delivery(self):
        prompt = attention.review_prompt(self.s, self.state, boundary="decision", focus=["south"])
        body = json.loads(prompt.split("\n", 1)[1])
        self.assertEqual(body, self.review(focus=["south"]))
        self.assertIn("No compulsory escalation", prompt)
        self.assertIn("inc:south", prompt)

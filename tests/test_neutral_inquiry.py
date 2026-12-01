"""Bounded causal regression, not independent literary acceptance."""
import copy
import unittest

from age_runtime.mythos import mythos


class NeutralInquiryTests(unittest.TestCase):
    sid = "boothbay-integrated"
    inquiry = "ask_gilman_about_croft"
    breach = "croft_confidence_disclosed"
    known = "croft_breach_known"

    def act(self, state, action):
        state = mythos.step(state, action)
        if state.get("pending_morale"):
            state = mythos.narrative_step(state, {
                "kind": "resolve_morale", "dice": {"favor": 0, "drama": 0}})
        return state

    def choice(self, state):
        return next((a for a in mythos.view(state)["choices"]
                     if a["id"] == self.inquiry), None)

    def common(self):
        for seed in range(1, 41):
            try:
                state = mythos.initial(self.sid, seed)
                for action in ("inspect_returning_catch", "document_returning_catch",
                               "move:Sailor's Rest Boarding House", "wait:120",
                               "read_croft_invitation", "hear_croft_proposal",
                               "share_croft_confidential_catch"):
                    state = self.act(state, action)
                if self.choice(state) and self.breach not in state["flags"]:
                    return state
            except ValueError:
                continue
        self.fail("no viable common opening for neutral inquiry")

    def test_earned_disclosure_and_replay(self):
        state = self.common()
        # Counterfactual for projection only; do not pass fabricated history
        # into execution or claim it as an actual committed trajectory.
        counterfactual = copy.deepcopy(state)
        counterfactual["flags"].append(self.breach)
        self.assertEqual(self.choice(state), self.choice(counterfactual))
        self.assertNotIn("confront_croft_breach",
                         {a["id"] for a in mythos.view(counterfactual)["choices"]})
        first = self.act(state, self.inquiry)
        self.assertNotIn(self.breach, first["flags"])
        self.assertNotIn(self.known, first["flags"])
        self.assertNotIn(self.inquiry, first["used"])
        self.assertTrue(first["last_result"]["success"])
        self.assertTrue(any("no correspondence from Croft" in x
                            for x in first["observations"]))
        self.assertIsNotNone(self.choice(first))
        mythos.verify(first)
        # The second conversation crosses the 30-minute referral deadline.
        second = self.act(first, self.inquiry)
        self.assertIn(self.breach, second["flags"])
        self.assertIn(self.known, second["flags"])
        self.assertIn(self.inquiry, second["used"])
        self.assertIsNone(self.choice(second))
        self.assertEqual(second["dxd"]["concerns"]["stress"],
                         first["dxd"]["concerns"]["stress"] + 2)
        mythos.verify(second)
        with self.assertRaises(ValueError):
            mythos.step(second, self.inquiry)
        # The separately earned response must use its existing native action.
        response = self.act(second, "confront_croft_breach")
        self.assertIn("croft_breach_confronted", response["flags"])
        mythos.verify(response)

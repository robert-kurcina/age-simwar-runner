"""Controlled selected-prime -> voluntary Cue/Emphasis -> native reward regression.

Fixed fixture addresses isolate the two source types. This is not an
independent GM, player, or random gameplay experiment. No rerolls in play.
"""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import character_primes, drama_awards, interaction_primes, mythos

SID = "seal-beneath-city-dxd-economic-qualification"
KEY = "professional_accountability"


class InteractionHookCycleTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "session.json"
        self.state = mythos.narrative_step(mythos.initial(SID, 42), {
            "kind": "open", "id": "claim", "label": "A disputed commission"})
        self.path.write_text(json.dumps(self.state))

    def select(self, exchange):
        before = self.path.read_bytes()
        bound = interaction_primes.InteractionPrimes(
            self.path, seed=63, exchange=exchange, participants=["pc", "companion"])
        output = bound.request()
        self.assertEqual(bound.request(), output)
        self.assertEqual(self.path.read_bytes(), before)
        receipt = bound.receipt()
        self.assertEqual(receipt["candidate_counts"], {"pc": 10, "companion": 2})
        self.assertNotIn("source", repr(output))
        self.assertNotIn("candidate_counts", output)
        return next(a["text"] for a in output["associations"] if a["actor"] == "pc"), receipt

    def fact(self, state, key, description):
        return mythos.establish_step(state, {"gm_fact": {
            "id": key, "location": state["location"], "description": description,
            "basis": "Controlled contextual opportunity qualification, not independent authorship.",
            "known_by": ["pc", "companion"]}})

    def request(self, key, mode=None, drama=0):
        request = {"kind": "native_adjudication", "fact": key,
                   "basis": "Negotiate the actual disputed record with the claimant.",
                   "stakes": "Agreement to witness the record; no grant of title or access.",
                   "seconds": 10, "resolution": "test",
                   "test": {"attribute": "PRE", "skill": "Persuade", "tn": 13,
                            "significance": "minor", "decision": True},
                   "dice": {"favor": 0, "drama": drama}}
        if mode:
            request["ad_hoc_hook"] = {
                "id": KEY, "mode": mode, "accepted": True,
                "basis": ("Player cites academy training to establish professional credibility."
                          if mode == "cue" else
                          "Player insists on recording the competing claim without promising title, accepting the harder Test.")}
        return request

    def test_broad_heritage_can_prompt_context_without_automatic_reward(self):
        text, receipt = self.select("interaction-6")
        selected = next(x for x in receipt["selections"] if x["actor"] == "pc")
        self.assertEqual(selected["source"], "background:heritage")
        self.assertEqual(text, self.state["character_profiles"]["pc"]["background"]["heritage"])
        after = self.fact(self.state, "fact:shared-origins",
            "Taren introduces a visitor from a coastal crafting household who asks Graen "
            "whether the guild survey will respect the workshops' interests. Graen has not answered.")
        self.assertEqual(after["dxd"], self.state["dxd"])
        self.assertFalse(drama_awards.candidates(after))
        # The creative stimulus is real, but this record has no corresponding
        # reviewed mechanical Heritage Hook. Do not invent authority.
        _, rules = mythos.load(SID)
        self.assertNotIn("background:heritage", rules.get("ad_hoc_character_hooks", {}))
        mythos.verify(after)

    def test_selected_professional_hook_choice_reward_and_spend(self):
        text, receipt = self.select("interaction-10")
        selected = next(x for x in receipt["selections"] if x["actor"] == "pc")
        self.assertEqual(selected["source"], "hook:" + KEY)
        self.assertIn(text, character_primes.DECK["hook"][KEY])
        base = self.fact(self.state, "fact:claim",
            "A competing survey claimant offers to witness Graen's record if Graen "
            "first promises access and title. The claimant has not agreed to other terms.")
        original = copy.deepcopy(base)
        self.assertFalse(drama_awards.candidates(base))
        award_request = {"kind": "drama_award", "test": len(base["dxd"]["tests"]),
                         "affordance": "character_hook"}
        with self.assertRaises(ValueError):
            mythos.narrative_step(base, award_request)
        ordinary = mythos.narrative_step(base, self.request("fact:claim"))
        cue = mythos.narrative_step(base, self.request("fact:claim", "cue"))
        emphasis = mythos.narrative_step(base, self.request("fact:claim", "emphasis"))
        self.assertEqual(base, original)
        normal, helpful, adverse = [s["dxd"]["tests"][-1] for s in (ordinary, cue, emphasis)]
        self.assertEqual(helpful["inputs"]["dm"], normal["inputs"]["dm"] + 1)
        self.assertEqual(helpful["inputs"]["tn"], normal["inputs"]["tn"])
        self.assertEqual(adverse["inputs"]["dm"], normal["inputs"]["dm"])
        self.assertEqual(adverse["inputs"]["tn"], normal["inputs"]["tn"] + 1)
        xp = base["dxd"].get("xp", 0)
        self.assertEqual(ordinary["dxd"].get("xp", 0), xp)
        self.assertEqual(cue["dxd"].get("xp", 0), xp)
        self.assertEqual(emphasis["dxd"]["xp"], xp + 5)
        self.assertEqual(emphasis["dxd"]["emphasis_awards"][-1]["id"], KEY)
        self.assertEqual(mythos.view(emphasis)["experience"]["total"], xp + 5)
        self.assertFalse(drama_awards.candidates(ordinary))
        for state in (cue, emphasis):
            self.assertTrue(any("character_hook" in c["affordances"]
                                for c in drama_awards.candidates(state)))
            rewarded = mythos.narrative_step(state, award_request)
            self.assertEqual(rewarded["dxd"]["drama"]["available"], 1)
            with self.assertRaises(ValueError):
                mythos.narrative_step(rewarded, award_request)
            passed = state["dxd"]["tests"][-1]["result"]["passed"]
            disposition = ("The claimant agrees to witness the record without a grant of title."
                           if passed else "The claimant refuses to witness the record.")
            follow = self.fact(rewarded, "fact:follow",
                disposition + " Taren now asks Graen to persuade a second witness to attend "
                "an independent guild review.")
            # Distinct circumstance; no replay of the first Test or award.
            follow = mythos.narrative_step(follow, self.request("fact:follow", drama=1))
            last = follow["dxd"]["tests"][-1]
            self.assertEqual(last["inputs"]["base"], 3)
            self.assertEqual(last["drama_context"]["spent"], 1)
            self.assertEqual(follow["dxd"]["drama"]["available"], 0)
            self.assertEqual(follow["dxd"]["favor"], base["dxd"]["favor"])
            self.assertFalse(drama_awards.candidates(follow))
            self.assertEqual(follow["dxd"].get("xp", 0), rewarded["dxd"].get("xp", 0))
            follow = mythos.narrative_step(follow, {"kind": "complete", "id": "claim"})
            mythos.verify(follow)
        mythos.verify(ordinary)

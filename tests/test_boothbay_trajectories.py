"""Phase II causal rehearsal, not literary or independent-player acceptance."""
import unittest

from age_runtime.mythos import mythos


class BoothbayTrajectoryTests(unittest.TestCase):
    def test_preserve_or_leave_catch_to_market(self):
        sid = "boothbay-integrated"
        _, rules = mythos.load(sid)

        def act(state, action):
            result = mythos.step(state, action)
            if result.get("pending_morale"):
                result = mythos.narrative_step(result, {
                    "kind": "resolve_morale", "dice": {"favor": 0, "drama": 0}})
            return result

        def can(state, action):
            return action in {a["id"] for a in mythos.options(state, rules)}

        # Select a viable common opening, not different seeds per trajectory.
        for seed in range(1, 41):
            start = mythos.initial(sid, seed)
            try:
                common = act(start, "inspect_returning_catch")
                common = act(common, "document_returning_catch")
                if not can(common, "persuade_vane_hold"):
                    continue
                protected = act(common, "persuade_vane_hold")
            except ValueError:
                continue
            if "catch_held" in protected["flags"] and not protected["ending"]:
                break
        else:
            self.fail("no viable common opening for contrasting catch decisions")

        # One player negotiates a precaution; another declines intervention.
        # Equal elapsed waiting allows the already authored independent clocks
        # to distinguish consequences rather than narration or seed changes.
        market = act(common, "wait:30")
        protected = act(protected, "wait:240")
        market = act(market, "wait:240")
        self.assertEqual(protected["time"], market["time"])
        self.assertIn("catch_protected", protected["flags"])
        self.assertNotIn("catch_removed", protected["flags"])
        self.assertIn("catch_removed", market["flags"])
        self.assertNotIn("catch_protected", market["flags"])
        self.assertTrue(can(protected, "review_held_catch"))
        self.assertFalse(can(market, "review_held_catch"))
        self.assertIn("catch_record", market["flags"])
        self.assertIn("catch_record", protected["flags"])

        # A free-form intent is compiled through the existing local capability;
        # surveying need not produce a new clue or guarantee success.
        request = {"action": "local:survey:Harbor Docks", "approach": "survey",
                   "intent": "Survey the waterfront from a safe position before leaving."}
        self.assertNotIn(request["action"], {a["id"] for a in mythos.view(market)["choices"]})
        market = mythos.step(market, request["action"], request)
        self.assertEqual(market["local_records"][-1]["kind"], "survey")
        self.assertIn("catch_record", market["flags"])

        # Neither history requires the protagonist to expose the mystery.
        for state in (protected, market):
            finished = act(state, "depart")
            self.assertEqual(finished["ending"]["reason"], "depart")
            self.assertFalse(mythos.view(finished)["choices"])
            mythos.verify(finished)

    def test_contact_retention_or_independent_transfer(self):
        sid = "boothbay-integrated"
        _, rules = mythos.load(sid)
        for seed in range(1, 41):
            start = mythos.initial(sid, seed)
            start = mythos.step(start, "wait:60")
            self.assertIn("contact_object_landed", start["flags"])
            self.assertNotIn("contact_form_observed", start["flags"])
            common = mythos.step(start, "observe_contact_object")
            common = mythos.step(common, "ask_vane_contact")
            retained = mythos.step(common, "retain_contact_object")
            if "contact_object_retained" in retained["flags"] and not retained["ending"]:
                break
        else:
            self.fail("no successful retention in bounded seed search")
        removed = mythos.step(common, "wait:240")
        retained = mythos.step(retained, "wait:240")
        self.assertIn("contact_object_removed", removed["flags"])
        self.assertNotIn("contact_object_review_ready", removed["flags"])
        self.assertNotIn("contact_object_removed", retained["flags"])
        self.assertIn("contact_object_review_ready", retained["flags"])
        self.assertIn("contact_form_observed", removed["flags"])
        self.assertNotIn("review_contact_object", {a["id"] for a in mythos.options(removed, rules)})
        retained = mythos.step(retained, "review_contact_object")
        self.assertIn("contact_detail_observed", retained["flags"])
        for state in (removed, retained):
            finished = mythos.step(state, "depart")
            self.assertEqual(finished["ending"]["reason"], "depart")
            self.assertFalse(mythos.view(finished)["choices"])
            mythos.verify(finished)

    def test_contact_sale_offscreen_preserves_earned_evidence_and_dialogue(self):
        sid = "boothbay-integrated"
        _, rules = mythos.load(sid)
        state = mythos.initial(sid, 17)
        state = mythos.step(state, "wait:60")
        state = mythos.step(state, "observe_contact_object")
        state = mythos.step(state, "ask_vane_contact")
        state = mythos.step(state, "move:Medical Office")
        state = mythos.step(state, "wait:240")
        self.assertIn("contact_object_removed", state["flags"])
        self.assertNotIn("contact_object_retained", state["flags"])
        self.assertNotIn("contact_detail_observed", state["flags"])
        self.assertIn("contact_form_observed", state["flags"])
        options = {a["id"] for a in mythos.options(state, rules)}
        self.assertNotIn("retain_contact_object", options)
        self.assertNotIn("review_contact_object", options)
        self.assertIn("discuss_contact_hale", options)
        state = mythos.step(state, "discuss_contact_hale")
        self.assertIn("contact_hale_discussed", state["flags"])
        self.assertNotIn("contact_detail_observed", state["flags"])
        self.assertNotIn("catch_held", state["flags"])
        ending = mythos.step(state, "depart")
        self.assertEqual(ending["ending"]["reason"], "depart")
        self.assertFalse(mythos.view(ending)["choices"])
        mythos.verify(ending)

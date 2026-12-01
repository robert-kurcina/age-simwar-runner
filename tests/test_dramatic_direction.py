"""Pre-proposal direction is advisory and never public execution authority."""
import copy
import unittest

from age_runtime.mythos import mythos, npc_agency


class DramaticDirectionTests(unittest.TestCase):
    def test_review_is_private_read_only_and_bound_to_revision(self):
        for sid in ("boothbay-integrated", "ram-island-revised", "last-dry-road"):
            with self.subTest(sid=sid):
                state = mythos.initial(sid, 42)
                before = copy.deepcopy(state)
                public = mythos.view(state)
                for compact in (False, True):
                    gm = mythos.gm_context(state, compact=compact)
                    review = gm["referee"]["dramatic_direction_review"]
                    self.assertEqual(review["revision"], public["revision"])
                    self.assertEqual(review["stage"], "before_consequential_proposal")
                    self.assertEqual(len(review["questions"]), 7)
                    self.assertNotIn("dramatic_direction_review", gm["player_surface"])
                    self.assertLessEqual(len(review["active_pressures"]), 4)
                    self.assertLessEqual(len(review["actors"]), 8)
                    self.assertTrue(all(t["status"] == "encountered"
                                        for t in review["encountered_threads"]))
                self.assertNotIn("dramatic_direction_review", public)
                self.assertEqual(state, before)
                mythos.verify(state)

    def test_terminal_has_no_direction(self):
        state = mythos.initial("boothbay-integrated", 42)
        state = mythos.step(state, "depart")
        self.assertTrue(state["ending"])
        self.assertNotIn("dramatic_direction_review", mythos.gm_context(state)["referee"])
        mythos.verify(state)

    def test_actor_owned_review_without_mystery_improvisation(self):
        state = {"npc_objectives": [{"operation": "create", "id": "goal:help",
                  "npc": "a", "goal": "Help", "intention": "Wait", "priority": "normal",
                  "sources": [], "at": "1927-01-01T08:00:00", "turn": 1}],
                 "dialogue": [
                     {"listener": "b", "speaker": "pc", "id": 1, "proposition": "private",
                      "at": "1927-01-01T08:01:00", "turn": 2},
                     {"listener": "a", "speaker": "pc", "id": 2, "proposition": "received",
                      "at": "1927-01-01T08:02:00", "turn": 3}]}
        result = npc_agency.adaptation_candidates(state, {"npc_objective_continuity": True})
        self.assertEqual(len(result), 1)
        self.assertEqual([c["source"]["id"] for c in result[0]["candidates"]], [2])

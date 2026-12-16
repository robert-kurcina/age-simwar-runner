import unittest
from age_runtime.mythos import mythos, npc_agency


class AdaptiveAftermathTests(unittest.TestCase):
    def act(self, state, action):
        state = mythos.step(state, action)
        if state.get("pending_morale"):
            state = mythos.narrative_step(state, {
                "kind": "resolve_morale", "dice": {"favor": 0, "drama": 0}})
        return state

    def test_loss_changes_objective_and_practical_obligation(self):
        state = mythos.initial("boothbay-integrated", 42)
        for action in ("wait:240", "wait:60", "wait:60", "learn_landing_casualties",
                       "speak_vane_after_loss"):
            state = self.act(state, action)
        self.assertIn("vane_loss_account", state["flags"])
        state = mythos.establish_step(state, {"npc_objective": {
            "operation": "create", "id": "goal:crew_accounts", "npc": "vane",
            "priority": "normal", "intention": "Account for the surviving crew",
            "goal": "Support the crew after the landing accident",
            "basis": "Vane's responsibility for his crew", "sources": []}})
        state = mythos.dialogue_step(state, {"npc": "vane", "speaker": "vane",
            "claim": "His household needs help. I cannot leave the crew here.",
            "stance": "believes", "intent": "sincere"})
        claim = state["dialogue"][-1]["id"]
        state = mythos.establish_step(state, {"emotion": {
            "id": "emo:vane_loss", "npc": "vane", "claim_ids": [claim],
            "emotion": "grief", "intensity": "acute",
            "expression": "He grips the gloves and his voice breaks.",
            "cause": "Confirmed death of a long-serving crewman",
            "stress": {"vane": "significant"}}})
        source = {"kind": "emotion", "id": "emo:vane_loss"}
        self.assertTrue(npc_agency.owned_source(state, "vane", source))
        self.assertFalse(npc_agency.owned_source(state, "eleanor", source))
        _, rules = mythos.load(state["scenario"])
        self.assertTrue(any(c["source"] == source
            for item in npc_agency.adaptation_candidates(state, rules)
            for c in item["candidates"]))
        state = mythos.establish_step(state, {"npc_objective": {
            "operation": "review", "id": "goal:crew_accounts", "npc": "vane",
            "priority": "urgent", "intention": "Seek household assistance while accounting for crew",
            "basis": "His grief and concern for the household",
            "sources": [source], "status": "active"}})
        self.assertEqual(npc_agency.project(state)["goal:crew_accounts"]["priority"], "urgent")
        self.assertFalse(any(c["source"] == source
            for item in npc_agency.adaptation_candidates(state, rules)
            for c in item["candidates"]))
        for action in ("offer_vane_relief", "deliver_vane_relief_message",
                       "move:Harbor Docks", "confirm_vane_relief", "depart"):
            state = self.act(state, action)
        self.assertIn("vane_relief_receipt_known", state["flags"])
        facts = {f["thread"]: f["summary"] for f in state["ending"]["aftermath"]["known_consequences"]}
        self.assertIn("relief itself is not confirmed", facts["crew_aftermath"])
        self.assertIn("death was confirmed", facts["dockworkers"])
        mythos.verify(state)

    def test_loss_not_required_for_other_play(self):
        state = mythos.initial("boothbay-integrated", 42)
        self.assertNotIn("speak_vane_after_loss", {a["id"] for a in mythos.view(state)["choices"]})
        state = self.act(state, "depart")
        self.assertFalse(any(f["thread"] == "crew_aftermath"
                             for f in state["ending"]["aftermath"]["known_consequences"]))
        mythos.verify(state)

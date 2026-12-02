import copy
import unittest
from age_runtime.mythos import crucible, mythos

SID = "boothbay-integrated-s36-extended"


class CrucibleTests(unittest.TestCase):
    def setUp(self):
        self.state = mythos.initial(SID, 42)

    def test_scope_and_nonmutation(self):
        state = self.state
        for ident, text, knowers, extra in (
            ("fact:shared", "Vane knows the basket is damaged.", ["vane"], {}),
            ("fact:hidden", "REFEREE ONLY successor.", ["pc"], {"supersedes": "fact:shared"}),
        ):
            state = mythos.establish_step(state, {"gm_fact": {"id": ident, "description": text,
                "location": "Harbor Docks", "basis": "PRIVATE BASIS", "known_by": knowers, **extra}})
        before = copy.deepcopy(state)
        packets = crucible.packets(state, ["vane", "hale"])
        vane, hale = packets["vane"], packets["hale"]
        self.assertEqual([x["id"] for x in vane["facts"]], ["fact:shared"])
        self.assertEqual(hale["facts"], [])
        self.assertNotIn("superseded_by", vane["facts"][0])
        self.assertNotIn("PRIVATE BASIS", str(packets))
        self.assertNotIn("REFEREE ONLY", str(packets))
        self.assertEqual(vane["revision"], hale["revision"])
        self.assertNotEqual(vane["packet_id"], hale["packet_id"])
        self.assertEqual(vane["self"]["skills"], state["npcs"]["vane"]["skills"])
        vane["self"]["skills"].clear()
        self.assertEqual(state, before)

    def test_detached_collection_and_staleness(self):
        state = self.state
        before = copy.deepcopy(state)
        packets = crucible.packets(state, ["vane", "hale"])
        replies = {a: {"packet_id": p["packet_id"], "intent": None} for a, p in packets.items()}
        replies["vane"]["intent"] = "Ask for assistance."
        self.assertEqual(crucible.collect(state, ["vane", "hale"], replies),
                         crucible.collect(state, ["hale", "vane"], replies))
        self.assertEqual(state, before)
        for bad in ({"vane": replies["vane"]},
                    {**replies, "vane": {**replies["vane"], "execute": True}},
                    {**replies, "vane": replies["hale"]},
                    {**replies, "vane": {**replies["vane"], "intent": " "}}):
            with self.assertRaises(ValueError):
                crucible.collect(state, ["vane", "hale"], bad)
        later = mythos.step(state, "wait:60")
        with self.assertRaisesRegex(ValueError, "stale"):
            crucible.collect(later, ["vane", "hale"], replies)
        for actors in ([], ["pc"], ["vane", "vane"], ["vane", "missing"]):
            with self.assertRaises(ValueError):
                crucible.packets(state, actors)

    def test_own_objective_and_terminal_guard(self):
        state = mythos.step(self.state, "move:Harbor Diner")
        state = mythos.dialogue_step(state, {"npc": "eleanor", "speaker": "pc",
            "claim": "I am looking for your brother.", "stance": "unstated", "intent": "unstated"})
        state = mythos.establish_step(state, {"npc_objective": {
            "operation": "create", "id": "goal:brother", "npc": "eleanor",
            "goal": "Find her brother.", "priority": "urgent", "intention": "Ask about the inquiries.",
            "basis": "PRIVATE REFEREE BASIS", "sources": [{"kind": "claim", "id": 1}]}})
        packets = crucible.packets(state, ["eleanor", "hale"])
        self.assertEqual(packets["eleanor"]["objectives"][0]["id"], "goal:brother")
        self.assertEqual(packets["hale"]["objectives"], [])
        self.assertNotIn("PRIVATE REFEREE BASIS", str(packets))
        terminal = mythos.step(self.state, "depart")
        self.assertTrue(terminal["ending"])
        with self.assertRaisesRegex(ValueError, "session ended"):
            crucible.packets(terminal, ["vane"])

    def test_actor_only_proposition_and_claim_metadata(self):
        # Synthetic projection-level negative control; not a committed checkpoint.
        state = self.state
        _, rules = mythos.load(SID)
        rules["propositions"] = {"pc_only": {"text": "PRIVATE CANON", "kind": "fact", "flag": "secret_flag", "initial_knowers": []},
                                 "received": {"text": "UNDISCLOSED CANON", "kind": "fact", "flag": "secret_flag", "initial_knowers": []}}
        state["flags"].append("secret_flag")
        state["dialogue"].append({"id": 1, "speaker": "pc", "listener": "vane", "claim": "I heard a rumor.",
            "proposition": "received", "asserts": False, "speaker_stance": "disbelieves", "speaker_intent": "deceive",
            "listener_stance": "doubts", "at": state["time"], "turn": 0, "location": "Harbor Docks"})
        packet = crucible._packet(state, rules, "vane", "synthetic")
        visible = str(packet)
        for hidden in ("PRIVATE CANON", "UNDISCLOSED CANON", "pc_only", "deceive", "disbelieves", "secret_flag"):
            self.assertNotIn(hidden, visible)
        self.assertIn("I heard a rumor.", visible)
        self.assertIn("doubts", visible)
        self.assertNotIn("established", packet["propositions"][0])
        self.assertNotIn("I heard a rumor.", str(crucible._packet(state, rules, "hale", "synthetic")))


if __name__ == "__main__":
    unittest.main()

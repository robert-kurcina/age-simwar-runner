"""Observed trial gaps: actor-known gated paths and actual mobile contacts."""
import unittest
from age_runtime.mythos import mythos

SID = "second-whistle-dxd-epistemic"


def fact(state, identity, location, known):
    return mythos.establish_step(state, {"gm_fact": {
        "id": "fact:" + identity, "location": location, "known_by": known,
        "description": "Reviewed local route or contact evidence.", "basis": "Controlled regression."}})


def route(identity="exit"):
    return {"npc_travel": {"npc": "helen", "destination": "Mill Yard",
        "basis": "Reviewed path personally known to Helen.", "route_fact": "fact:" + identity,
        "route_nodes": ["Lower Platform", "Winding Room Ruins", "Mill Yard"]}}


def utterance(contact=None):
    q = {"npc": "voss", "speaker": "voss", "claim": "Where are the missing workers?",
         "stance": "believes", "intent": "sincere"}
    if contact is not None:
        q["contact_fact"] = "fact:" + contact
    return q


class ReviewedNPCContactTests(unittest.TestCase):
    def test_actor_known_route_and_replay(self):
        state = mythos.initial(SID, 42)
        state = fact(state, "exit", "Lower Platform", ["helen"])
        with self.assertRaises(ValueError):
            mythos.establish_step(state, route())  # not yet physically open
        state = mythos.step(state, "arrange_shutdown")
        state = mythos.step(state, "survey_lower_access")
        self.assertIn("lower_access_established", state["flags"])
        state = fact(state, "private", "Lower Platform", [])
        with self.assertRaises(ValueError):
            mythos.establish_step(state, route("private"))
        old = {"npc_travel": {k: v for k, v in route()["npc_travel"].items()
                                if k not in ("route_fact", "route_nodes")}}
        with self.assertRaises(ValueError):
            mythos.establish_step(state, old)  # old ungated policy remains
        state = mythos.establish_step(state, route())
        state = mythos.step(state, "wait:10")
        self.assertEqual(state["npcs"]["helen"]["location"], "Mill Yard")
        self.assertEqual(state["npc_travel"][-1]["status"], "completed")
        mythos.verify(state)

    def test_actual_route_closure_interrupts(self):
        state = mythos.initial(SID, 42)
        state = mythos.step(state, "survey_lower_access")
        self.assertIn("lower_access_established", state["flags"])
        state = mythos.step(state, "move:Maintenance Gallery")
        state = fact(state, "exit", "Lower Platform", ["helen"])
        state = mythos.establish_step(state, route())
        state = mythos.step(state, "wait:10")
        self.assertIn("lower_access_lost", state["flags"])
        self.assertEqual(state["npc_travel"][-1]["status"], "interrupted")
        self.assertEqual(state["npcs"]["helen"]["location"], "Lower Platform")
        mythos.verify(state)

    def test_mobile_contact_uses_mutual_local_fact(self):
        state = mythos.initial(SID, 42)
        state = mythos.step(state, "move:Mill Yard")
        with self.assertRaises(ValueError):
            mythos.dialogue_step(state, utterance())
        state = fact(state, "private", "Mill Yard", ["pc"])
        with self.assertRaises(ValueError):
            mythos.dialogue_step(state, utterance("private"))
        state = fact(state, "contact", "Mill Yard", ["pc", "voss"])
        state = mythos.dialogue_step(state, utterance("contact"))
        reply = {"npc": "voss", "speaker": "pc", "claim": "People remain below.",
                 "stance": "unstated", "intent": "unstated"}
        state = mythos.dialogue_step(state, reply)
        self.assertEqual(len(state["dialogue"]), 2)
        state = mythos.step(state, "wait:10")
        with self.assertRaises(ValueError):
            mythos.dialogue_step(state, utterance("contact"))
        mythos.verify(state)

    def test_report_binding_uses_owned_attribute(self):
        state = mythos.initial(SID, 42)
        state = mythos.step(state, "inspect_report")
        self.assertEqual(state["dxd"]["tests"][-1]["action"], "inspect_report")
        self.assertEqual(state["dxd"]["tests"][-1]["components"]["skill"], 0)
        mythos.verify(state)

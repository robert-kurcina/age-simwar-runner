import copy
import json
import unittest

from age_runtime.core import dxd
from age_runtime.mythos import crucible, mythos, npc_response
from unittest.mock import patch

BASE = "boothbay-integrated-s36-dxd-crucible-xp"
SID = BASE + "-response"
RESPONSE = {"npc_crisis_response": {"id": "evt:vane_rescue", "response": "vane_boat_rescue",
                                    "fact": "fact:stranded", "basis": "Organize the existing boat crew."}}
AWARD = {"crucible_xp": {"npc": "vane", "event": "evt:vane_rescue", "award": "Leadership"}}


def crisis(sid=SID, seed=42, remote=False):
    state = mythos.initial(sid, seed)
    if remote:
        state = mythos.step(state, "move:Town Hall")
    for _ in range(20):
        if "passenger_child_cut_off" in state["flags"]:
            return state
        state = mythos.step(state, "wait:10" if remote else "wait:30")
    raise AssertionError("crisis not reached")


def knowledge(state, knowers=("vane",)):
    return mythos.establish_step(state, {"gm_fact": {"id": "fact:stranded", "location": "Harbor Docks",
        "description": "The child and porter are stranded, and the boat crew is preparing to rescue them.",
        "known_by": list(knowers), "basis": "Actual separation and local crew preparations observed by the designated actors."}})


class CrucibleResponseTests(unittest.TestCase):
    def test_reviewed_response_full_standard_difficulty(self):
        story, original = mythos.load(SID)
        before = copy.deepcopy(original)
        for tn in dxd.STANDARD_TNS:
            rules = copy.deepcopy(original)
            rules["npc_crisis_responses"]["vane_boat_rescue"]["test"]["tn"] = tn
            npc_response.validate(rules)
        for tn in (0, 47, True, 13.5):
            rules = copy.deepcopy(original)
            rules["npc_crisis_responses"]["vane_boat_rescue"]["test"]["tn"] = tn
            with self.assertRaises(ValueError):
                npc_response.validate(rules)
        # Explicit synthetic source fork: use the same reviewed response and
        # timeline, but a deliberately formidable TN to exercise execution.
        rules = copy.deepcopy(original)
        rules["npc_crisis_responses"]["vane_boat_rescue"]["test"]["tn"] = 46
        with patch.object(mythos, "load", side_effect=lambda sid: (copy.deepcopy(story), copy.deepcopy(rules))):
            opening = knowledge(crisis())
            result = mythos.step(mythos.establish_step(opening, RESPONSE), "wait:30")
            receipt = result["timed_detail_events"][-1]["test"]
            self.assertEqual(receipt["inputs"]["tn"], 46)
            self.assertEqual(receipt["result"]["tn"], 46)
            self.assertFalse(receipt["result"]["passed"])
            mythos.verify(result)
        self.assertEqual(original, before)

    def test_native_response_changes_outcome_without_pc_test(self):
        opening = knowledge(crisis())
        self.assertTrue(opening["time"].endswith("09:46:00"))
        before = copy.deepcopy(opening)
        planned = mythos.establish_step(opening, RESPONSE)
        self.assertEqual(opening, before)
        self.assertEqual(opening["flags"], planned["flags"])
        self.assertEqual(opening["time"], planned["time"])
        with self.assertRaises(ValueError):
            mythos.establish_step(planned, AWARD)
        with self.assertRaises(ValueError):
            mythos.establish_step(planned, RESPONSE)
        result = mythos.step(planned, "wait:30")
        self.assertTrue(result["time"].endswith("09:56:00"))
        self.assertEqual(result["last_result"].get("interrupted"), "event")
        event = result["timed_detail_events"][-1]
        self.assertEqual(event["work_seconds"], 600)
        self.assertEqual(event["test"]["result"]["margin"], 7)
        self.assertTrue(event["test"]["result"]["passed"])
        self.assertIn("passenger_child_safe", result["flags"])
        self.assertNotIn("passenger_rescue_assisted", result["flags"])
        self.assertNotIn("passenger_child_injured", result["flags"])
        self.assertTrue(result["narrative_events"]["clocks"]["passenger_independent_rescue"]["resolved"])
        self.assertEqual(result["dxd"]["tests"], opening["dxd"]["tests"])
        self.assertEqual(result["npcs"]["vane"]["favor"], opening["npcs"]["vane"]["favor"] - 1)
        self.assertEqual(result["crucible_xp"] if "crucible_xp" in result else [], [])
        result = mythos.establish_step(result, AWARD)
        packets = crucible.packets(result, ["vane", "hale"])
        xp = packets["vane"]["roleplayer_incentive"]
        self.assertEqual(xp["xp"], 10)
        self.assertEqual(xp["awards"][0]["category"], "Leadership")
        self.assertEqual(xp["resolved_assignments"], [])
        self.assertIn("vane-wages", [a["id"] for a in packets["vane"]["self"]["opening_drives"]["assignments"]])
        self.assertEqual(packets["hale"]["roleplayer_incentive"]["xp"], 0)
        self.assertNotIn("evt:vane_rescue", json.dumps(packets["hale"]))
        self.assertNotIn("crucible_xp", json.dumps(mythos.view(result)))
        self.assertIn("vane", [row["actor"] for row in crucible.reassessment(result, planned)["actors"]])
        for invalid in (AWARD, {"crucible_xp": dict(AWARD["crucible_xp"], npc="hale")}, {"crucible_xp": dict(AWARD["crucible_xp"], award="Heroism")}):
            with self.assertRaises(ValueError):
                mythos.establish_step(result, invalid)
        mythos.verify(result)

    def test_offscreen_native_consequence_and_baseline(self):
        opening = knowledge(crisis(remote=True))
        self.assertEqual(opening["location"], "Town Hall")
        self.assertTrue(opening["time"].endswith("09:50:00"))
        result = mythos.step(mythos.establish_step(opening, RESPONSE), "wait:30")
        control = mythos.step(opening, "wait:30")
        self.assertEqual(result["time"], control["time"])
        self.assertIn("passenger_child_safe", result["flags"])
        self.assertIn("passenger_child_safe", control["flags"])
        self.assertNotIn("passenger_child_injured", result["flags"])
        self.assertIn("passenger_child_injured", control["flags"])
        self.assertEqual(result["observations"], control["observations"])
        self.assertEqual(result["dxd"]["tests"], [])
        self.assertEqual(result["dxd"], control["dxd"])
        self.assertTrue(result["timed_detail_events"][-1]["test"]["result"]["passed"])
        for state in (result, control):
            mythos.verify(state)

    def test_failed_response_and_knowledge_guards(self):
        # Seed 19 is a targeted failure-branch fixture, not experiential seed selection.
        opening = crisis(seed=19, remote=True)
        for state in (opening, knowledge(opening, ("hale",))):
            with self.assertRaises(ValueError):
                mythos.establish_step(state, RESPONSE)
        with self.assertRaises(ValueError):
            mythos.establish_step(knowledge(crisis(BASE)), RESPONSE)
        opening = knowledge(opening)
        result = mythos.step(mythos.establish_step(opening, RESPONSE), "wait:10")
        self.assertFalse(result["timed_detail_events"][-1]["test"]["result"]["passed"])
        self.assertNotIn("passenger_child_safe", result["flags"])
        with self.assertRaises(ValueError):
            mythos.establish_step(result, AWARD)
        result = mythos.step(result, "wait:30")
        self.assertIn("passenger_child_injured", result["flags"])
        self.assertIn("passenger_child_safe", result["flags"])
        mythos.verify(result)

    def test_interrupted_and_late_response_not_awarded(self):
        opening = knowledge(crisis())
        planned = mythos.establish_step(opening, RESPONSE)
        interrupted = mythos.dialogue_step(planned, {"npc": "vane", "speaker": "pc", "claim": "Stop a moment and explain what is happening.", "stance": "unstated", "intent": "unstated"})
        self.assertEqual(interrupted["timed_detail_events"][-1]["status"], "interrupted")
        with self.assertRaises(ValueError):
            mythos.establish_step(interrupted, AWARD)
        opening = knowledge(crisis(remote=True))
        late = mythos.step(mythos.step(opening, "wait:10"), "wait:10")
        late = mythos.step(mythos.establish_step(late, RESPONSE), "wait:10")
        self.assertEqual(late["timed_detail_events"][-1]["status"], "prerequisite_unmet")
        self.assertNotIn("test", late["timed_detail_events"][-1])
        with self.assertRaises(ValueError):
            mythos.establish_step(late, AWARD)
        mythos.verify(interrupted)
        mythos.verify(late)

    def test_source_isolation(self):
        old_story, old_rules = mythos.load(BASE)
        story, rules = mythos.load(SID)
        self.assertEqual(old_story, story)
        self.assertEqual(old_rules, {k: v for k, v in rules.items() if k != "npc_crisis_responses"})
        old = mythos.initial(BASE, 42)
        self.assertNotIn("reviewed_response_methods", crucible.packets(old, ["vane"])["vane"])
        current = mythos.initial(SID, 42)
        packets = crucible.packets(current, ["vane", "hale"])
        self.assertEqual(packets["vane"]["reviewed_response_methods"][0]["id"], "vane_boat_rescue")
        self.assertEqual(packets["hale"]["reviewed_response_methods"], [])
        self.assertNotIn("reviewed_response_methods", json.dumps(mythos.view(current)))
        mythos.verify(old)

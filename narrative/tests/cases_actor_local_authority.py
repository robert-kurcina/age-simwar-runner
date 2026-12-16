"""Paired synthetic condition probes of existing NPC-only operations."""
import copy
import json
import unittest

from age_runtime.core import dxd_conditions, dxd_injury
from age_runtime.mythos import mythos, fear_behavior, epistemic, crucible

SID = "boothbay-integrated-s36-dxd-crucible-xp"


def establish(s, operation, payload):
    return mythos.establish_step(s, {operation: payload})


def constrained(s, mode):
    s = copy.deepcopy(s)
    pc = s["dxd"]
    if mode == "fear":
        pc["morale"]["fear"] = 2
    elif mode == "coma":
        dxd_injury.apply(pc["injury"], pc["injury"]["capacity"] + 1)
    elif mode == "unconscious":
        pc["hitpoints"].update(unconscious=True, unconscious_seconds=0,
                               minimum_seconds=1500, awakening_checks=[])
    elif mode == "sleep":
        dxd_conditions.begin_sleep(pc["concerns"], pc["activity"], pc["attributes"])
    return s


class ActorLocalAuthorityTests(unittest.TestCase):
    def opening(self):
        return mythos.initial(SID, 42)

    def paired(self, state, operation, payload, *, bad_actor=None):
        # Native state with only the PC condition altered: diagnostic fixture,
        # never a historical checkpoint or newly earned game consequence.
        self.assertFalse(fear_behavior.safe(state, mythos.load(SID)[1]))
        control = establish(state, operation, payload)
        for mode in ("fear", "coma", "unconscious", "sleep"):
            with self.subTest(operation=operation, condition=mode):
                s = constrained(state, mode)
                before = copy.deepcopy(s)
                result = establish(s, operation, payload)
                self.assertEqual(s, before)
                self.assertEqual(result["dxd"], s["dxd"])
                # Identical NPC/world consequences, not merely acceptance.
                result["dxd"] = copy.deepcopy(control["dxd"])
                self.assertEqual(result, control)
                if bad_actor:
                    s = constrained(state, mode)
                    a = s["npcs"][bad_actor]
                    dxd_conditions.begin_sleep(a["concerns"], a["activity"], a["dxd_attributes"])
                    before = copy.deepcopy(s)
                    with self.assertRaises(ValueError):
                        establish(s, operation, payload)
                    self.assertEqual(s, before)
        return control

    def test_travel_agenda_and_activity(self):
        s = self.opening()
        self.paired(s, "npc_travel", {"npc": "gilman", "destination": "Harbor Docks", "basis": "Meet Vane."}, bad_actor="gilman")
        self.paired(s, "npc_agenda_depart", {"npc": "eleanor", "destination": "Harbor Docks", "basis": "Visit the waterfront."}, bad_actor="eleanor")
        self.paired(s, "npc_activity", {"npc": "vane", "mode": "low_energy", "safe": False, "minutes": 10, "basis": "Attend his own work."}, bad_actor="vane")
        self.paired(s, "npc_lifecycle", {"operation": "sleep", "npc": "gilman", "basis": "He chooses to sleep."}, bad_actor="gilman")

    def test_private_exchange_testimony_and_contest(self):
        s = establish(self.opening(), "npc_travel", {"npc": "gilman", "destination": "Harbor Docks", "basis": "Visit Vane."})
        s = mythos.step(s, "wait:10")
        req = {"speaker": "vane", "listener": "gilman", "claim": "Help protect the crew.", "stance": "unstated", "intent": "sincere"}
        exchanged = self.paired(s, "npc_exchange", req, bad_actor="gilman")
        self.assertNotIn(req["claim"], json.dumps(mythos.view(exchanged)))
        self.assertIn(req["claim"], json.dumps(crucible.packets(exchanged, ["gilman"])))
        self.assertNotIn(req["claim"], json.dumps(crucible.packets(exchanged, ["croft"])))
        self.paired(exchanged, "npc_social_test", {"id": "social:crew", "claim": exchanged["dialogue"][-1]["id"], "basis": "Vane appeals to Gilman.", "contest": {"active": {"attribute": "PRE", "skill": "Leadership"}, "opposition": {"attribute": "POW"}}}, bad_actor="vane")
        testimony = {**req, "claim": "I asked for protection.", "listener_stance": "unstated", "source": {"kind": "claim", "id": exchanged["dialogue"][-1]["id"]}}
        relayed = self.paired(exchanged, "npc_testimony", testimony, bad_actor="vane")
        self.assertEqual(epistemic.public_projection(relayed), epistemic.public_projection(exchanged))
        with self.assertRaises(ValueError):
            establish(exchanged, "npc_testimony", dict(testimony, source={"kind": "claim", "id": 99}))
        mythos.verify(relayed)

    def test_independent_object_work_and_objective(self):
        s = mythos.step(self.opening(), "move:Harbor Diner")
        s = establish(s, "details", [{"id": "inc:tin", "kind": "object", "label": "Tin", "description": "An old tin.", "basis": "Eleanor's possession.", "custodian": "eleanor", "properties": {"appearance": "Faded initials", "condition": "Dusty"}}])
        s = mythos.step(s, "move:Harbor Docks")
        goal = {"operation": "create", "id": "goal:tin", "npc": "eleanor", "goal": "Inspect the tin.", "priority": "normal", "intention": "Examine it.", "basis": "Her own possession.", "sources": []}
        s = self.paired(s, "npc_objective", goal, bad_actor="eleanor")
        request = {"id": "evt:marks", "npc": "eleanor", "object": "inc:tin", "objective": goal["id"], "basis": "Examine the marking."}
        scheduled = self.paired(s, "npc_native_test", request, bad_actor="eleanor")
        cancelled = self.paired(scheduled, "npc_task", {"operation": "cancel", "id": "evt:marks", "npc": "eleanor", "basis": "She stops her examination."})
        self.assertEqual(cancelled["timed_detail_events"][-1]["status"], "cancelled")
        initiative = {"operation": "schedule", "id": "evt:tidy", "npc": "eleanor", "object": "inc:tin", "delay_minutes": 10, "basis": "Clean her own object."}
        self.paired(s, "npc_initiative", initiative, bad_actor="eleanor")
        with self.assertRaises(ValueError):
            establish(s, "npc_native_test", dict(request, object="inc:missing"))
        # Completion proceeds on the shared clock while the PC cannot act.
        incapacitated = constrained(scheduled, "unconscious")
        result = mythos.step(incapacitated, "await_assistance")
        self.assertEqual(result["timed_detail_events"][-1]["status"], "completed")
        self.assertIn("test", result["timed_detail_events"][-1])
        self.assertEqual(result["dxd"]["tests"], incapacitated["dxd"]["tests"])
        mythos.verify(cancelled)

    def test_pc_and_global_dependencies_still_enforced(self):
        s = self.opening()
        request = {"npc": "vane", "speaker": "pc", "claim": "Help me.", "stance": "unstated", "intent": "unstated"}
        mythos.dialogue_step(s, request)
        for compact in (False, True):
            p = mythos.gm_context(s, compact=compact)["referee"]["participants"]
            self.assertTrue(next(v for v in p if v["id"] == "vane")["conversation_available"])
        goal = {"pc_objective": {"operation": "create", "id": "pcgoal:escape", "goal": "Escape", "confirmation": "I intend to escape."}}
        mythos.establish_step(s, goal)
        for mode in ("fear", "coma", "unconscious", "sleep"):
            with self.subTest(condition=mode):
                state = constrained(s, mode)
                for compact in (False, True):
                    p = mythos.gm_context(state, compact=compact)["referee"]["participants"]
                    self.assertFalse(any(v["conversation_available"] for v in p))
                    if mode != "sleep":
                        self.assertIn("vane", [v["id"] for v in p])
                with self.assertRaises(ValueError):
                    mythos.dialogue_step(state, request)
                with self.assertRaises(ValueError):
                    mythos.establish_step(state, goal)
        travel = {"npc_travel": {"npc": "gilman", "destination": "Harbor Docks", "basis": "Visit Vane."}}
        for key, value in (("ending", {"reason": "terminal"}), ("pending_morale", {"action": "pending"})):
            state = copy.deepcopy(s)
            state[key] = value
            with self.assertRaises(ValueError):
                mythos.establish_step(state, travel)
        sleeping = constrained(s, "sleep")
        self.assertEqual(mythos.batch_step(sleeping, {"operations": [{"establish": travel}]}), mythos.establish_step(sleeping, travel))
        before = copy.deepcopy(sleeping)
        with self.assertRaises(ValueError):
            mythos.batch_step(sleeping, {"operations": [{"establish": travel}, {"dialogue": request}]})
        self.assertEqual(sleeping, before)

    def test_pc_only_custody_and_object_actions_cannot_bypass_unconsciousness(self):
        s = mythos.step(self.opening(), "move:Harbor Diner")
        s = establish(s, "details", [{"id": "inc:cup", "kind": "object", "label": "Cup", "description": "A cup.", "basis": "Eleanor owns it.", "custodian": "eleanor"}])
        transfer = [{"id": "inc:cup", "from": "eleanor", "to": "pc", "pc_authorization": "I accept.", "npc_consent": "Here it is.", "basis": "Agreed handover."}]
        held = establish(s, "transfers", transfer)
        action = {"id": "act:break", "object": "inc:cup", "before": "intact", "outcome": "destroyed", "authorization": "I break it.", "basis": "Certain breakage.", "remnants": "Fragments"}
        establish(held, "object_action", action)
        for state, operation, payload in ((s, "transfers", transfer), (held, "object_action", action)):
            with self.subTest(operation=operation):
                blocked = constrained(state, "unconscious")
                before = copy.deepcopy(blocked)
                with self.assertRaises(ValueError):
                    establish(blocked, operation, payload)
                self.assertEqual(blocked, before)

    def test_unconscious_pc_cannot_acquire_new_fact_but_npc_can(self):
        s = self.opening()
        fact = {"id": "fact:private_watch", "location": s["location"], "description": "Vane notices a new signal.", "basis": "Actual local observation.", "known_by": ["vane"]}
        private = establish(s, "gm_fact", fact)
        disclosure = {"id": fact["id"], "known_by": ["pc"], "basis": "The signal is reported directly."}
        establish(private, "gm_fact_disclosure", disclosure)
        for mode in ("coma", "unconscious", "sleep"):
            with self.subTest(condition=mode):
                blocked = constrained(s, mode)
                world = establish(blocked, "gm_fact", fact)
                self.assertEqual(world["dxd"], blocked["dxd"])
                self.assertNotIn(fact["description"], json.dumps(mythos.view(world)))
                with self.assertRaises(ValueError):
                    establish(blocked, "gm_fact", dict(fact, known_by=["pc", "vane"]))
                with self.assertRaises(ValueError):
                    establish(world, "gm_fact_disclosure", disclosure)

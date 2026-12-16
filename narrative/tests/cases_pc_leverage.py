"""Evidence-backed PC leverage pilot; no implicit bonus or invented source."""
import copy
import unittest
from unittest.mock import patch
from datetime import datetime, timedelta

from age_runtime.mythos import mythos, pc_leverage, drama_awards


class PCLeverageTests(unittest.TestCase):
    def test_earned_target_scope_native_bonus_and_expiry(self):
        state = mythos.initial("boothbay-expanded", 17)
        _, rules = mythos.load("boothbay-expanded")
        pid, prop = next((k, v) for k, v in rules["propositions"].items()
                         if v["kind"] == "fact")
        target, other = list(state["npcs"])[:2]
        action = {"id": "pilot_social", "npc": target,
                  "test": {"attribute": "PRE", "interaction": "ordinary",
                           "tn": 12, "significance": "ordinary"}}
        rules["actions"].append(action)
        rules["pc_leverage"] = {"secret": {"proposition": pid, "target": target,
            "actions": ["pilot_social"], "bonus": 2, "spread_seconds": 3600}}
        pc_leverage.validate_rules(rules)
        self.assertFalse(pc_leverage.acquired(state, rules, "secret"))
        with self.assertRaises(ValueError):
            pc_leverage.apply(state, rules, action, "secret")
        state["flags"].append(prop["flag"])
        before = copy.deepcopy(state)
        self.assertEqual(pc_leverage.apply(state, rules, action, None), action)
        compiled = pc_leverage.apply(state, rules, action, "secret")
        self.assertEqual(compiled["pc_leverage"]["bonus"], 2)
        self.assertEqual(state, before)
        with self.assertRaises(ValueError):
            pc_leverage.apply(state, rules, dict(action, npc=other), "secret")
        state["dialogue"].append({"id": 1, "speaker": "pc", "listener": other,
                                 "proposition": pid, "asserts": True, "turn": state["turn"]})
        pc_leverage.expose(state, rules, {"kind": "leverage_exposure", "id": "secret", "claim": 1})
        self.assertTrue(pc_leverage.available(state, rules, "secret"))
        state["time"] = (datetime.fromisoformat(state["time"]) + timedelta(hours=1)).isoformat()
        self.assertFalse(pc_leverage.available(state, rules, "secret"))
        with self.assertRaises(ValueError):
            pc_leverage.apply(state, rules, action, "secret")
        with self.assertRaises(ValueError):
            pc_leverage.expose(state, rules, {"kind": "leverage_exposure", "id": "secret", "claim": 1})


    def test_resolved_social_tests_and_replay(self):
        for interaction in ("ordinary", "pivotal"):
            with self.subTest(interaction=interaction):
                story, rules = mythos.load("boothbay-expanded")
                rules["drama_dice"] = True
                rules["player_dice_allocation"] = True
                # Synthetic reviewed configuration, actual acquisition and Tests.
                action = next(a for a in rules["actions"] if a["id"] == "persuade_vane_hold")
                action["test"]["interaction"] = interaction
                if interaction == "pivotal":
                    action["test"].pop("tn", None)
                    action["test"]["opposition"] = {}
                rules["pc_leverage"] = {"catch": {"proposition":"catch_observation",
                    "target":"vane", "actions":[action["id"]], "bonus":1, "spread_seconds":3600}}
                pc_leverage.validate_rules(rules)
                with patch.object(mythos, "load", side_effect=lambda sid: (copy.deepcopy(story), copy.deepcopy(rules))):
                    # Find one earned acquisition, without modifying a checkpoint.
                    for seed in range(1, 41):
                        state = mythos.initial("boothbay-expanded", seed)
                        try:
                            state = mythos.step(state, "inspect_returning_catch")
                            state = mythos.step(state, "document_returning_catch")
                        except ValueError:
                            continue
                        if pc_leverage.acquired(state, rules, "catch") and action["id"] in {a["id"] for a in mythos.options(state, rules)}:
                            break
                    else:
                        self.fail("no earned acquisition in bounded fixture search")
                    state = mythos.narrative_step(state, {"kind":"open","id":"leverage","label":"Negotiate preservation"})
                    normal = mythos.step(state, action["id"], {"action":action["id"],"dice":{"favor":0}})
                    used = mythos.step(state, action["id"], {"action":action["id"],"leverage":"catch","dice":{"favor":0}})
                    a, z = normal["dxd"]["tests"][-1], used["dxd"]["tests"][-1]
                    self.assertEqual(z["pc_leverage"], {"id":"catch","bonus":1})
                    self.assertNotIn("pc_leverage", a)
                    self.assertGreaterEqual(z["net_bonus"] - z["net_penalty"], a["net_bonus"] - a["net_penalty"])
                    self.assertTrue(any("leverage" in c["affordances"] for c in drama_awards.candidates(used)))
                    mythos.verify(used)

    def test_non_test_agreement_award(self):
        story, rules = mythos.load("boothbay-expanded")
        rules["drama_dice"] = True
        rules["pc_leverage"] = {"catch": {"proposition":"catch_observation",
            "target":"vane","actions":["persuade_vane_hold"],"bonus":1,"spread_seconds":3600}}
        with patch.object(mythos, "load", side_effect=lambda sid: (copy.deepcopy(story), copy.deepcopy(rules))):
            for seed in range(1, 41):
                state = mythos.initial("boothbay-expanded", seed)
                try:
                    state = mythos.step(state, "inspect_returning_catch")
                    state = mythos.step(state, "document_returning_catch")
                    state = mythos.step(state, "observe")
                except ValueError:
                    continue
                if (pc_leverage.acquired(state, rules, "catch") and not state["ending"]
                        and mythos.npc_available(state, rules, {"npc":"vane","location":state["location"]})):
                    break
            else:
                self.fail("no earned acquisition")
            state = mythos.narrative_step(state, {"kind":"open","id":"agreement","label":"Negotiate preservation"})
            request = {"kind":"drama_circumstance","agreement":"agr:hold","leverage":"catch","affordance":"leverage"}
            with self.assertRaises(ValueError):
                mythos.narrative_step(state, request)
            state = mythos.dialogue_step(state, {"npc":"vane","speaker":"pc",
                "claim":"I witnessed the coordinated movement. Preserve the evidence or I will report it.",
                "stance":"unstated","intent":"unstated","proposition":"catch_observation","asserts":True})
            first = state["dialogue"][-1]["id"]
            state = mythos.dialogue_step(state, {"npc":"vane","speaker":"vane",
                "claim":"I agree to retain the specimen.","stance":"believes","intent":"sincere"})
            second = state["dialogue"][-1]["id"]
            state = mythos.establish_step(state, {"agreement":{"operation":"create","id":"agr:hold",
                "kind":"commitment","npc":"vane","issuer":"vane","terms":"Retain the specimen",
                "condition":None,"claim_ids":[first, second]}})
            before = copy.deepcopy(state)
            awarded = mythos.narrative_step(state, request)
            self.assertEqual(awarded["dxd"]["drama"]["available"], 1)
            self.assertEqual(awarded["time"], before["time"])
            self.assertEqual(awarded["dxd"]["tests"], before["dxd"]["tests"])
            with self.assertRaises(ValueError):
                mythos.narrative_step(awarded, request)
            mythos.verify(awarded)
            # Third-party disclosure is derived from a committed linked claim.
            # A target-directed negotiation does not expose the secret.
            self.assertNotIn("catch", awarded.get("leverage_exposure", {}))

import copy
import unittest
from age_runtime.core import dxd, dxd_character, dxd_conditions, dxd_zed
from age_runtime.mythos import dice_allocation, mythos

class ZEDTests(unittest.TestCase):
    def setUp(self):
        _, self.rules = mythos.load("boothbay")
        self.state = mythos.initial("boothbay", 42)
        self.pc = self.state["dxd"]
        # Fixture opts into the derivation contract without changing stored scenario data.
        self.pc["body"].update(zed_rules=dxd_character.CURRENT_ZED_RULES, affinity="INT")
        self.pc["attributes"]["ZED"] = -5
        self.pc["body"]["resistance"] = 10
        self.spec = {"attribute": "INT", "tn": 7, "significance": "routine", "decision": False}

    def action(self, spec=None, choice=None):
        return {"id": "zed-fixture", "test": copy.deepcopy(spec or self.spec),
                **({"dice_choice": choice} if choice is not None else {})}

    def test_luck_is_ordinary_unopposed_zed_test(self):
        spec = dict(self.spec, attribute="ZED", luck_test=True)
        mythos.resolve_dxd(self.state, self.rules, self.action(spec))
        event = self.pc["tests"][-1]
        self.assertTrue(event["luck_test"])
        self.assertEqual(event["gathered"]["attribute"][0]["dm"], -6)
        self.assertEqual(event["inputs"]["tn"], 7)
        self.assertIsNone(event["result"]["opponent"])
        for change in ({"tn": 10}, {"attribute": "INT"}, {"narrative": True},
                       {"npc_attribute": "INT"}, {"luck_test": False}):
            before = copy.deepcopy(self.state)
            with self.assertRaises(ValueError):
                mythos.resolve_dxd(self.state, self.rules, self.action(dict(spec, **change)))
            self.assertEqual(self.state, before)

    def test_affinity_is_explicit_and_charged_once_on_failure(self):
        spec = dict(self.spec, tn=100)
        comparison = copy.deepcopy(self.state)
        before = copy.deepcopy(self.state)
        self.assertTrue(dice_allocation.limits(self.state, self.rules, spec)["affinity"])
        self.assertEqual(self.state, before)
        mythos.resolve_dxd(comparison, self.rules, self.action(spec))
        mythos.resolve_dxd(self.state, self.rules, self.action(spec, {"affinity": True}))
        event = self.pc["tests"][-1]
        self.assertFalse(event["result"]["passed"])
        self.assertEqual(event["inputs"]["dm"], comparison["dxd"]["tests"][-1]["inputs"]["dm"] + 1)
        self.assertEqual(event["affinity"], {"attribute": "INT", "dm": 1, "fatigue": 1, "rads": 1})
        self.assertEqual(self.pc["concerns"]["fatigue"], before["dxd"]["concerns"]["fatigue"] + 1)
        self.assertEqual(self.pc["rads"], 1)
        self.assertNotIn("rads", comparison["dxd"])

    def test_radiation_uses_shared_magic_ledger_and_one_penalty(self):
        self.pc["magic"] = {"rads": 9}
        mythos.resolve_dxd(self.state, self.rules, self.action(choice={"affinity": True}))
        self.assertEqual(self.pc["magic"]["rads"], 10)
        self.assertNotIn("rads", self.pc)
        self.assertNotIn("radiation", self.pc["tests"][-1]["components"])
        mythos.resolve_dxd(self.state, self.rules, self.action())
        self.assertEqual(self.pc["tests"][-1]["components"]["radiation"], -1)
        self.assertEqual(dxd_zed.radiation_dm(self.pc, dict(self.spec, attribute="STR")), 0)
        self.assertEqual(dxd_zed.radiation_dm(self.pc, dict(self.spec, additional_attributes=["KNO"])), -1)

    def test_secondary_affinity_and_rejected_choices(self):
        self.pc["attributes"]["INT"] = 11
        secondary = dict(self.spec, attribute="REF", additional_attributes=["INT"])
        self.assertTrue(dice_allocation.limits(self.state, self.rules, secondary)["affinity"])
        mythos.resolve_dxd(self.state, self.rules, self.action(secondary, {"affinity": True}))
        self.assertEqual(self.pc["tests"][-1]["affinity"]["attribute"], "INT")
        for spec, choice in ((dict(self.spec, attribute="STR"), {"affinity": True}),
                             (self.spec, {"affinity": 1}), (self.spec, {"unknown": 1})):
            before = copy.deepcopy(self.state)
            with self.assertRaises(ValueError):
                mythos.resolve_dxd(self.state, self.rules, self.action(spec, choice))
            self.assertEqual(self.state, before)

    def test_legacy_and_declined_affinity_do_not_charge(self):
        mythos.resolve_dxd(self.state, self.rules, self.action(choice={"affinity": False}))
        self.assertNotIn("affinity", self.pc["tests"][-1])
        self.assertNotIn("rads", self.pc)
        self.pc["body"].pop("zed_rules")
        before = copy.deepcopy(self.state)
        self.assertNotIn("affinity", dice_allocation.limits(self.state, self.rules, self.spec))
        with self.assertRaises(ValueError):
            mythos.resolve_dxd(self.state, self.rules, self.action(choice={"affinity": True}))
        with self.assertRaises(ValueError):
            mythos.resolve_dxd(self.state, self.rules, self.action(dict(self.spec, attribute="ZED", luck_test=True)))
        self.assertEqual(self.state, before)

    def test_player_request_preserves_choice_and_does_not_enable_other_resources(self):
        rules = dict(self.rules, player_dice_allocation=False)
        request = {"action": "zed-fixture", "dice": {"affinity": True}}
        rest, choice = dice_allocation.split(request, rules)
        self.assertIsNone(rest)
        self.assertEqual(choice, {"affinity": True})
        dice_allocation.validate(self.state, rules, self.spec, choice)
        with self.assertRaises(ValueError):
            dice_allocation.split({"action": "zed-fixture", "dice": {"affinity": 1}}, rules)
        with self.assertRaises(ValueError):
            dice_allocation.split({"action": "zed-fixture", "dice": {"affinity": True, "favor": 0}}, rules)

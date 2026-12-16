import unittest
from age_runtime.mythos import native_items


class ReviewedItemTests(unittest.TestCase):
    def test_custody_is_not_ownership_and_charge_visibility(self):
        oid = "inc:radiance_lamp"
        rules = {"native_items": {oid: {"owner": "custodian", "permission_flag": "permission"}}}
        state = {"flags": [], "dxd": {"magic": {"items": {oid: {"owner": "custodian", "charges": 1}}}}}
        self.assertFalse(native_items.transfer_allowed(state, rules, oid, "custodian", "pc"))
        state["flags"].append("permission")
        self.assertTrue(native_items.transfer_allowed(state, rules, oid, "custodian", "pc"))
        entities = {oid: {"label": "Lamp", "custodian": "pc"}}
        self.assertNotIn("charges", native_items.project(state, entities)[0])
        self.assertEqual(native_items.project(state, entities)[0]["ownership"], "custodian")
        state["dxd"]["magic"]["identifications"] = [{"object": oid}]
        self.assertEqual(native_items.project(state, entities)[0]["charges"], 1)
        state["dxd"]["magic"]["items"][oid]["charges"] = 0
        self.assertEqual(native_items.project(state, entities)[0]["charges"], 0)
        entities[oid]["custodian"] = "custodian"
        self.assertEqual(native_items.project(state, entities), [])


    def test_carried_effect_ends_without_refund(self):
        from age_runtime.core import dxd_magic_effects
        oid = "inc:radiance_lamp"
        state = {"time": "0286-06-01T09:00:30", "dxd": {"magic": {
            "items": {oid: {"charges": 0}},
            "effects": [{"spell": "Radiance 1", "item": oid, "start": "0286-06-01T09:00:00",
                         "expires": "0286-06-01T09:01:00", "skills": {}, "traits": {}}]}}}
        native_items.end_carried_effect(state, oid)
        magic = state["dxd"]["magic"]
        self.assertEqual(dxd_magic_effects.active_effects(magic["effects"], state["time"]), [])
        self.assertEqual(magic["items"][oid]["charges"], 0)

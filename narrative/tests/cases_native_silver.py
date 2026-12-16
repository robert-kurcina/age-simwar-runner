"""D12: actual replayable purse/custody settlement, not a simulated market."""
import copy
import unittest

from age_runtime.mythos import mythos, establishment, native_silver

SID = "seal-beneath-city-dxd-economic-qualification"
OLD = "seal-beneath-city-dxd-hook-qualification"
NPC = "guild"


def fact(state, name, description, audience=None):
    return mythos.establish_step(state, {"gm_fact": {
        "id": "fact:" + name, "location": state["location"],
        "description": description, "basis": "Controlled mutually acknowledged settlement.",
        "known_by": ["pc", NPC] if audience is None else audience}})


def request(name, kind, silver, obj=None):
    payload = {"id": "txn:" + name, "fact": "fact:" + name, "npc": NPC,
               "kind": kind, "silver": silver, "pc_authorization": "PC accepts actual settlement.",
               "npc_confirmation": "Counterparty confirms payment and applicable delivery.",
               "basis": "GM verified agreed terms and actual settlement, not an authored reward."}
    if obj is not None:
        payload["object"] = obj
    return {"silver_transaction": payload}


def receive(state, name, amount):
    state = fact(state, name, f"The guild representative pays the PC {amount} Silver Pieces now.")
    return mythos.establish_step(state, request(name, "receipt", amount))


class NativeSilverTests(unittest.TestCase):
    def test_d12_purse_title_and_custody(self):
        state = mythos.initial(SID, 42)
        self.assertEqual(state["resources"]["silver_pieces"], 0)
        state = receive(state, "opening-credit", 3)
        self.assertEqual(state["resources"]["silver_pieces"], 3)
        state = receive(state, "paid-work", 10)
        self.assertEqual(state["resources"]["silver_pieces"], 13)
        state = mythos.establish_step(state, {"details": [{
            "id": "inc:mundane_lamp", "kind": "object", "label": "Ordinary oil lamp",
            "description": "A mundane lamp the guild representative owns and offers for sale.",
            "basis": "Controlled ordinary seller-owned object, no magical effect.",
            "custodian": NPC}]})
        state = fact(state, "lamp-purchase",
                     "PC and seller agree on two Silver Pieces and actual sale with title and delivery.")
        before = copy.deepcopy(state)
        req = request("lamp-purchase", "purchase", 2, "inc:mundane_lamp")
        result = mythos.establish_step(state, req)
        self.assertEqual(state, before)
        self.assertEqual(result["resources"]["silver_pieces"], 11)
        self.assertEqual(result["resources"]["cash_cents"], before["resources"]["cash_cents"])
        self.assertEqual(result["time"], state["time"])
        self.assertEqual(result["turn"], state["turn"])
        self.assertEqual(result["dxd"], state["dxd"])
        receipt = result["silver_transactions"][-1]
        self.assertEqual((receipt["before"], receipt["after"], receipt["change"]), (13, 11, -2))
        self.assertEqual(receipt["title_transferred_to"], "pc")
        self.assertEqual(establishment.local_entities(result)["inc:mundane_lamp"]["custodian"], "pc")
        self.assertEqual(receipt["custody_transfer"], result["custody_transfers"][-1]["transfer_id"])
        self.assertEqual([e["change"] for e in result["silver_transactions"]], [3, 10, -2])
        with self.assertRaises(ValueError):
            mythos.establish_step(result, req)
        repeat = request("paid-work", "receipt", 10)
        repeat["silver_transaction"]["id"] = "txn:recap"
        with self.assertRaises(ValueError):
            mythos.establish_step(result, repeat)
        for compact in (True, False):
            packet = mythos.gm_context(result, compact=compact)
            self.assertEqual(packet["referee"]["recent_silver_transactions"][-1]["after"], 11)
        public = mythos.view(result)
        self.assertEqual(public["recent_silver_transactions"][-1]["after"], 11)
        self.assertNotIn("basis", public["recent_silver_transactions"][-1])
        self.assertEqual(public["resources"]["silver_pieces"], 11)
        mythos.verify(result)

    def test_expense_and_atomic_rejections(self):
        state = receive(mythos.initial(SID, 42), "opening-credit", 3)
        state = fact(state, "expense", "PC and guild representative settle an actual service.")
        for kind, silver, obj in (("expense", 4, None), ("expense", 0, None),
                                  ("expense", True, None), ("purchase", 2, "inc:unknown")):
            before = copy.deepcopy(state)
            with self.subTest(kind=kind, silver=silver), self.assertRaises(ValueError):
                mythos.establish_step(state, request("expense", kind, silver, obj))
            self.assertEqual(state, before)
        result = mythos.establish_step(state, request("expense", "expense", 2))
        self.assertEqual(result["resources"]["silver_pieces"], 1)
        mythos.verify(result)

    def test_missing_private_and_legacy_authority(self):
        state = mythos.initial(SID, 42)
        with self.assertRaises(ValueError):
            mythos.establish_step(state, request("payment", "receipt", 10))
        hidden = fact(state, "payment", "Proposed payment.", ["pc"])
        with self.assertRaises(ValueError):
            mythos.establish_step(hidden, request("payment", "receipt", 10))
        state = fact(state, "payment", "Actual mutually acknowledged payment.")
        for changes in ({"npc": "custodian"}, {"kind": "promise"}, {"npc_confirmation": ""},
                        {"silver": -10}, {"delta": 100},
                        {"id": "txn:bad/id"}, {"id": "txn:Bad"}, {"id": "txn:-first"},
                        {"id": "txn:a" + "b" * 64}):
            req = request("payment", "receipt", 10)
            req["silver_transaction"].update(changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                mythos.establish_step(state, req)
        old = fact(mythos.initial(OLD, 42), "payment", "Actual payment.")
        self.assertFalse(native_silver.enabled(mythos.load(OLD)[1]))
        with self.assertRaises(ValueError):
            mythos.establish_step(old, request("payment", "receipt", 10))
        mythos.verify(old)

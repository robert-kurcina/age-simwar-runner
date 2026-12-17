"""Regression coverage for terminal accounting ledger identifiers."""
import unittest
from strategic.runtime.terminal_debrief import campaign_evidence


class TerminalLedgerTests(unittest.TestCase):
    def test_accounting_identifiers_include_property_suffix(self):
        scenario = {"end_minute": 10, "matrix_properties": {"influence": {}},
                    "initial": {"influence": 2, "free": 8, "stock": 10},
                    "reserve_accounts": {"a": {"owner": "a", "available": "free",
                                              "depleted": "spent", "commitments": {"hold": "slot"}}},
                    "stock_accounts": {"a": {"owner": "a", "key": "stock", "unit": "support"}}}
        requests = [{"actor": "a", "sequence": n, "fulfillment": result}
                    for n, result in enumerate(("spent", "reserved", "consumed", "released",
                                                "stock_expended", "stock_transferred"), 1)]
        requests.append({"actor": "b", "sequence": 7, "fulfillment": "stock_transferred"})
        ledger = [{"id": prefix + ":" + key, "key": key, "delta": delta}
                  for prefix, key, delta in (
                      ("reserve-request:1", "free", -3),
                      ("reserve-request:2", "free", -2),
                      ("reserve-request:3", "slot", -1),
                      ("reserve-request:4", "slot", -1),
                      ("reserve-recovery:a:10", "spent", -1),
                      ("stock-request:5", "stock", -2),
                      ("stock-request:6", "stock", -3),
                      ("stock-request:7", "stock", 1),
                      ("stock-flow:production", "stock", 2),
                      ("stock-flow:loss", "stock", -1))]
        observation = {"matrix": {}, "reports": {"influence": {"status": "current", "value": 4}},
                       "own_requests": [], "reserve_accounts": {"a": {
                           "available": 5, "reserved": 0, "depleted": 3, "commitments": {"hold": 0}}},
                       "stock_accounts": {"a": {"balance": 7}}}
        evidence = campaign_evidence(scenario, {"minute": 10, "requests": requests, "ledger": ledger},
                                     "a", observation)
        r = evidence["resource_accounting"]["reserve_accounts"]["a"]
        self.assertEqual([r[k] for k in ("directly_spent", "allocated", "consumed", "released", "recovered")],
                         [3, 2, 1, 1, 1])
        stock = evidence["resource_accounting"]["stock_accounts"]["a"]
        self.assertEqual([stock[k] for k in ("expended", "transferred_out", "received", "produced", "lost")],
                         [2, 3, 1, 2, 1])

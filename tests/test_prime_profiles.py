"""Generic provisioning from actual sources, not a registered scenario roster."""
import copy
from contextlib import closing
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import (mythos, prime_host as host, prime_profiles as profiles,
    prime_library as lib, prime_exchange as exchange, prime_reconciliation as review,
    prime_composition as comp, prime_affordances)


class GenericPrimeProfileTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.p = Path(self.tmp.name)
        self.cp = self.p / "native.json"
        self.db = self.p / "session.sqlite"
        self.lp = self.p / "library.sqlite"
        mythos.start("water-at-ediths-door", self.cp, 43)
        self.pin = lib.build(self.lp, profiles.records("Fear!"))

    def provision(self, **kwargs):
        return host.provision(self.cp, self.db, self.lp, self.pin, **kwargs)

    def test_composition_selected_only_and_portable_pair(self):
        state = mythos.read(self.cp)
        _, rules = mythos.load(state["scenario"])
        sources = profiles.sources(state, rules)
        result = self.provision()
        self.assertEqual(set(result["deck_sizes"]), set(sources) | {"scenario"})
        self.assertTrue(all(100 <= n <= 120 for n in result["deck_sizes"].values()))
        self.assertEqual(mythos.read(self.cp), state)
        records = lib.read(self.lp, self.pin)
        with closing(sqlite3.connect(self.db)) as db:
            for owner, rows in sources.items():
                by_id = {r["id"]: r for r in rows}
                seen = set()
                for prime, bindings in db.execute("SELECT prime,bindings FROM cards WHERE owner=?", (owner,)):
                    for key in json.loads(bindings):
                        seen.add(key)
                        self.assertIn(comp._selector(by_id[key]), records[prime]["metadata"]["sources"])
                self.assertEqual(seen, set(by_id))
            scenario = profiles.manifest(state, rules, mythos.digest(state))["scenario"]
            for (prime,) in db.execute("SELECT prime FROM cards WHERE owner='scenario'"):
                card = records[prime]
                self.assertTrue(prime_affordances.eligible(scenario, {
                    "id": prime, "text": card["text"], "tags": card["metadata"]["tags"],
                    "requires": card["metadata"]["requires"]}))
        baseline = [{"role": "user", "content": "Speak with Alice."}]
        with self.assertRaisesRegex(ValueError, "present available"):
            exchange.prepare(self.cp, self.db, baseline, exchange="away", participants=["pc", "foreperson"])
        receipt = exchange.prepare(self.cp, self.db, baseline, exchange="first", participants=["pc", "daughter"], trigger="request")
        self.assertEqual(receipt, exchange.prepare(self.cp, self.db, baseline, exchange="first", participants=["pc", "daughter"], trigger="request"))
        self.assertEqual(len(receipt["receipts"]), 3)
        packet = lib.canonical(receipt["packet"])
        for r in receipt["receipts"]:
            self.assertIn(r["text"], packet)
            self.assertNotIn(r["card"], packet)
        self.assertNotIn(self.pin, packet)
        exchange.settle(self.cp, self.db, "first")
        host.backup(self.cp, self.db, self.p / "backup")
        host.fork(self.p / "backup", self.p / "fork.json", self.p / "fork.sqlite", self.lp)
        self.assertEqual(mythos.read(self.p / "fork.json"), state)

    def test_mid_session_requires_quiescent_explicit_admission(self):
        mythos.narrative(self.cp, {"kind": "open", "id": "s1", "label": "Family"}, mythos.digest(mythos.read(self.cp)))
        with self.assertRaisesRegex(ValueError, "quiescent"):
            self.provision(allow_mid_session=True)
        mythos.act(self.cp, "move:Workers' Row", mythos.digest(mythos.read(self.cp)))
        mythos.narrative(self.cp, {"kind": "complete", "id": "s1"}, mythos.digest(mythos.read(self.cp)))
        before = self.cp.read_bytes()
        with self.assertRaisesRegex(ValueError, "mid-session"):
            self.provision()
        self.assertFalse(self.db.exists())
        result = self.provision(allow_mid_session=True)
        self.assertEqual(self.cp.read_bytes(), before)
        with closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM receipts").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT basis FROM prime_source_reviews").fetchone()[0], "Verified mid-session admission")
        self.assertEqual(result["revision"], mythos.digest(mythos.read(self.cp)))
        mythos.narrative(self.cp, {"kind": "open", "id": "s2", "label": "Help"}, result["revision"])
        host.synchronize(self.cp, self.db)
        self.assertEqual(review.review(self.cp, self.db)["revision"], mythos.digest(mythos.read(self.cp)))

    def test_second_actual_scenario_uses_same_library(self):
        other = self.p / "other.json"
        db = self.p / "other.sqlite"
        mythos.start("last-dry-road", other, 43)
        result = host.provision(other, db, self.lp, self.pin)
        self.assertTrue(all(n >= 100 for n in result["deck_sizes"].values()))
        self.assertEqual(set(result["deck_sizes"]), set(mythos.read(other)["character_profiles"]) | {"scenario"})

    def test_native_relationship_change_requires_reconciliation(self):
        self.provision()
        before = review.review(self.cp, self.db)
        for action in ("meet_alice", "confirm_alice_location", "ask_edith"):
            mythos.act(self.cp, action, mythos.digest(mythos.read(self.cp)))
            host.synchronize(self.cp, self.db)
        mythos.act(self.cp, "assist_household", mythos.digest(mythos.read(self.cp)),
                   {"action": "assist_household", "dice": {"favor": 0, "drama": 0}})
        with self.assertRaisesRegex(ValueError, "reviewed reconciliation"):
            host.synchronize(self.cp, self.db)
        after = review.review(self.cp, self.db)
        self.assertNotEqual(before["raw_pin"], after["raw_pin"])
        counts = review.reconcile(self.cp, self.db, self.lp, revision=after["revision"],
                                  raw_pin=after["raw_pin"], basis="Actual household relationship change")
        self.assertTrue(all(n >= 100 for n in counts.values()))
        self.assertEqual(host.synchronize(self.cp, self.db), after["revision"])

    def test_missing_coverage_fails_closed_and_scope_is_not_scenario_id(self):
        other = copy.deepcopy(mythos.read(self.cp))
        _, rules = mythos.load(other["scenario"])
        other["scenario"] = "another-verified-scenario"
        self.assertEqual(profiles.manifest(other, rules, "fixture")["scenario"]["capabilities"], ["ordinary_physical"])
        with self.assertRaisesRegex(ValueError, "setting scope"):
            profiles.manifest(other, dict(rules, setting="Unknown"), "fixture")
        records = [r for r in profiles.records("Fear!") if not any(
            s == {"family": "trait", "value": "[Emotional > Injury]"}
            for s in r["metadata"].get("sources", []))]
        bad = self.p / "short.sqlite"
        pin = lib.build(bad, records)
        with self.assertRaisesRegex(ValueError, "coverage shortage"):
            host.provision(self.cp, self.db, bad, pin)
        self.assertFalse(self.db.exists())

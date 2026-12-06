import sqlite3
import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import prime_composition as comp, prime_decks as decks, prime_library as lib


def semantic_fixture(n=110):
    return [{"id":str(i),"kind":"semantic","text":f"Fixture expression {i}!",
             "metadata":{"sources":[{"family":"skill","value":"A" if i%2 else "B"}]}}
            for i in range(n)]


class CompositionTests(unittest.TestCase):
    def test_minimum_coverage_and_repeatability(self):
        rows=[{"id":"skill:A","family":"skill","value":{"name":"A","level":1}},
              {"id":"skill:B","family":"skill","value":{"name":"B","level":2}}]
        records=semantic_fixture()
        cards=comp.semantic(records,rows,seed=1,owner="pc")
        self.assertEqual(len(cards),110)
        self.assertEqual(cards,comp.semantic(list(reversed(records)),rows,seed=1,owner="pc"))
        self.assertEqual({b for c in cards for b in c["bindings"]},{"skill:A","skill:B"})
        with self.assertRaisesRegex(ValueError,"full deck shortage"):
            comp.semantic(records[:99],rows,seed=1,owner="pc")
        with self.assertRaisesRegex(ValueError,"coverage shortage"):
            comp.semantic(records,rows+[{"id":"skill:C","family":"skill","value":{"name":"C"}}],seed=1,owner="pc")

    def test_dramatic_hard_requirements(self):
        p={"id":"f","affordances":{"genre":["horror"],"theme":["rescue"]},
           "capabilities":["biology"],"provenance":"fixture"}
        records=[{"id":str(i),"kind":"dramatic","text":f"Event {i}.",
                  "metadata":{"tags":["genre:horror","theme:rescue"],"requires":[[]]}}
                 for i in range(100)]
        records.append({"id":"ghost","kind":"dramatic","text":"A literal ghost arrives.",
                        "metadata":{"tags":["genre:horror"],"requires":[["ghost"]]}})
        cards=comp.dramatic(records,p,seed=4,owner="scenario")
        self.assertEqual(len(cards),100)
        self.assertNotIn("ghost",{c["prime"] for c in cards})

    def test_matching_not_greedy(self):
        rows=[{"id":"a","family":"skill","value":{"name":"A"}},
              {"id":"b","family":"skill","value":{"name":"B"}}]
        records=semantic_fixture(100)
        records[0]["metadata"]["sources"].append({"family":"skill","value":"A"})
        cards=comp.semantic(records,rows,seed=1,owner="pc")
        self.assertEqual(len(cards),100)


class ReconciliationTests(unittest.TestCase):
    def test_retirement_reactivation_preserves_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); lp=p/"library"; sp=p/"session"
            records=semantic_fixture(5)
            pin=lib.build(lp,records)
            decks.create(sp,"s",42,lp,pin)
            cards=[{"id":c["id"],"prime":c["id"],"bindings":["a"]} for c in records]
            decks.install(sp,"s","pc","semantic",cards[:4],lp,revision="r0")
            first=decks.reserve(sp,"s","pc","one","r0")
            with self.assertRaises(ValueError):
                decks.reconcile(sp,"s","pc",cards,lp,revision="r1")
            decks.settle(sp,"s","pc","one","r0")
            reduced=[c for c in cards if c["id"]!=first["card"]]
            with sqlite3.connect(sp) as db:
                before=[r[0] for r in db.execute("SELECT id FROM cards WHERE active=1 AND closed=0 ORDER BY ordinal")]
            decks.reconcile(sp,"s","pc",reduced,lp,revision="r1")
            decks.reconcile(sp,"s","pc",cards,lp,revision="r2")
            with sqlite3.connect(sp) as db:
                after=[r[0] for r in db.execute("SELECT id FROM cards WHERE active=1 AND closed=0 ORDER BY ordinal")]
                self.assertEqual([i for i in after if i in before],before)
                self.assertNotIn(first["card"],after)
                self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0],"ok")
            self.assertEqual(decks.reserve(sp,"s","pc","one","r0")["card"],first["card"])
            for i in range(4):
                row=decks.reserve(sp,"s","pc",str(i),"r2")
                self.assertNotEqual(row["card"],first["card"])
                decks.settle(sp,"s","pc",str(i),"r2")
            self.assertEqual(decks.reserve(sp,"s","pc","next","r2")["cycle"],1)

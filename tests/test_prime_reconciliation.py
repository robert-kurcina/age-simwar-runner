import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import (creative_exchange, mythos, prime_dramatic_library,
    prime_host, prime_library, prime_pilot, prime_reconciliation as rec, prime_semantic_library)


class PrimeReviewTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p=Path(self.tmp.name)
        self.cp,self.db,self.lp=p/"native.json",p/"session.sqlite",p/"library.sqlite"
        mythos.start(prime_pilot.PROFILE,self.cp,42)
        pin=prime_library.build(self.lp,prime_semantic_library.records()+prime_dramatic_library.records())
        prime_host.provision(self.cp,self.db,self.lp,pin)

    def cards(self,owner):
        with sqlite3.connect(self.db) as db:
            return [(i,json.loads(b),closed) for i,b,closed in db.execute(
                "SELECT id,bindings,closed FROM cards WHERE owner=? AND active=1 ORDER BY ordinal",(owner,))]

    def test_reviewed_retirement_preserves_unaffected(self):
        before=self.cards("helen")
        pc=self.cards("pc")
        review=rec.review(self.cp,self.db)
        args={"revision":review["revision"],"raw_pin":review["raw_pin"],"basis":"Fixture review"}
        with self.assertRaises(ValueError):
            rec.reconcile(self.cp,self.db,self.lp,**args,retire={"helen":{"skill:Leadership":"not allowed"}})
        self.assertEqual(self.cards("helen"),before)
        counts=rec.reconcile(self.cp,self.db,self.lp,**args,retire={"helen":{"secret:helen-warning":"Reviewed retirement fixture"}})
        self.assertEqual(counts["helen"],120)
        after=self.cards("helen")
        valid=[c for c in before if "secret:helen-warning" not in c[1]]
        self.assertEqual([c for c in after if c in valid],valid)
        self.assertFalse(any("secret:helen-warning" in b for _,b,_ in after))
        self.assertEqual(self.cards("pc"),pc)
        self.assertIn("secret:helen-warning",rec.review(self.cp,self.db)["retired"]["helen"])

    def test_realization_requires_new_fact(self):
        state=mythos.read(self.cp)
        revision=mythos.digest(state)
        fact={"id":"fact:prior","location":state["location"],"description":"A fixture observation.",
              "basis":"Test fixture.","known_by":[]}
        mythos.establish(self.cp,{"gm_fact":fact},revision)
        prime_host.synchronize(self.cp,self.db)
        creative_exchange.dispatch(self.cp,[{"role":"user","content":"Continue."}],lambda packet:"fixture",
                                   prime_session=self.db,exchange="one",participants=["pc"],trigger="request")
        with self.assertRaises(ValueError):
            rec.record(self.cp,self.db,"one","scenario","realized","fixture",fact="fact:prior")
        rec.record(self.cp,self.db,"one","scenario","deferred","Fixture delay")
        fact["id"]="fact:new"
        mythos.establish(self.cp,{"gm_fact":fact},mythos.digest(mythos.read(self.cp)))
        result=rec.record(self.cp,self.db,"one","scenario","realized","Fixture reviewed",fact="fact:new")
        self.assertEqual(result["seq"],1)
        self.assertEqual(rec.record(self.cp,self.db,"one","scenario","realized","Fixture reviewed",fact="fact:new"),result)
        rec.record(self.cp,self.db,"one","pc","unused","Not realized in response")
        with self.assertRaises(ValueError):
            rec.record(self.cp,self.db,"one","helen","used","Not selected")
        prime_host.synchronize(self.cp,self.db)
        with sqlite3.connect(self.db) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM receipts WHERE status='delivered'").fetchone()[0],2)
            self.assertEqual(db.execute("SELECT count(*) FROM prime_outcomes").fetchone()[0],3)

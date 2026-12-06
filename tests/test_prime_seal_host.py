import sqlite3
import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import (creative_exchange, mythos, prime_host as host,
    prime_library as lib, prime_sarnalen as seal, prime_reconciliation as rec,
    prime_pilot, prime_semantic_library, prime_dramatic_library)


class SealHostTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.cp=self.root/"native.json"
        self.db=self.root/"private.sqlite"
        self.lp=self.root/"library.sqlite"
        mythos.start(seal.PROFILE,self.cp,42)
        self.pin=lib.build(self.lp,seal.roster_records()+seal.dramatic_records())
        self.messages=[{"role":"user","content":"I assess the situation."}]

    def test_native_admission_dispatch_sync_and_fork(self):
        opening=seal.compose_roster(self.cp)
        before=self.cp.read_bytes()
        result=host.provision(self.cp,self.db,self.lp,self.pin)
        self.assertEqual(result["deck_sizes"],{k:len(v) for k,v in opening["cards"].items()})
        self.assertEqual(self.cp.read_bytes(),before)
        review=rec.review(self.cp,self.db)
        self.assertEqual(review["instances"],opening["instances"])
        with self.assertRaisesRegex(ValueError,"unknown reviewed"):
            creative_exchange.dispatch(self.cp,self.messages,lambda packet:None,
                prime_session=self.db,exchange="bad",participants=["pc","helen"])
        packets=[]
        def fail(packet):
            packets.append(packet)
            raise RuntimeError("transport")
        kwargs=dict(prime_session=self.db,exchange="opening",participants=["pc"],trigger="request")
        with self.assertRaises(RuntimeError):
            creative_exchange.dispatch(self.cp,self.messages,fail,**kwargs)
        def send(packet):
            packets.append(packet)
            return "fixture"
        out=creative_exchange.dispatch(self.cp,self.messages,send,**kwargs)
        self.assertEqual(packets[0],packets[1])
        self.assertEqual({r["owner"] for r in out["prime_receipts"]},{"pc","scenario"})
        text=packets[1][0]["content"]
        for r in out["prime_receipts"]:
            self.assertIn(r["text"],text)
            self.assertNotIn(r["card"],text)
        for key in ("story_secret","source_pin","library_pin","prompt_digest"):
            self.assertNotIn(key,text)
        mythos.narrative(self.cp,{"kind":"open","id":"one","label":"Examine the seal"},
            mythos.digest(mythos.read(self.cp)))
        host.synchronize(self.cp,self.db)
        rec.record(self.cp,self.db,"opening","pc","unused","Fixture assessment")
        host.backup(self.cp,self.db,self.root/"backup")
        branch=self.root/"branch.json"
        branchdb=self.root/"branch.sqlite"
        host.fork(self.root/"backup",branch,branchdb,self.lp)
        self.assertEqual(rec.review(branch,branchdb)["instances"],rec.review(self.cp,self.db)["instances"])
        with sqlite3.connect(branchdb) as db:
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0],"ok")
            self.assertEqual(db.execute("SELECT count(*) FROM receipts WHERE status='delivered'").fetchone()[0],2)

    def test_reviewed_npc_and_atomic_source_shortage(self):
        host.provision(self.cp,self.db,self.lp,self.pin)
        state,rules,_=host.native._snapshot(self.cp)
        self.assertEqual(host._active_actors(state,rules),set(seal.ACTORS))
        receipt=host.reserve(self.cp,self.db,"companion","npc")
        host.settle(self.cp,self.db,receipt)
        review=rec.review(self.cp,self.db)
        before=self.db.read_bytes()
        with self.assertRaisesRegex(ValueError,"full deck shortage"):
            rec.reconcile(self.cp,self.db,self.lp,revision=review["revision"],raw_pin=review["raw_pin"],
                basis="Fixture reviewed retirement",retire={"companion":{"story_secret:companion":"Resolved"}})
        self.assertEqual(rec.review(self.cp,self.db)["retired"],{})
        self.assertEqual(self.db.read_bytes(),before)

    def test_wrong_setting_library_fails_before_publish(self):
        wrong=self.root/"fear.sqlite"
        pin=lib.build(wrong,prime_semantic_library.records()+prime_dramatic_library.records())
        with self.assertRaises(ValueError):
            host.provision(self.cp,self.db,wrong,pin)
        self.assertFalse(self.db.exists())

import sqlite3
import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import (creative_exchange, mythos, prime_dramatic_library,
    prime_exchange, prime_host, prime_library, prime_pilot, prime_semantic_library)


class ComposedExchangeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p=Path(self.tmp.name)
        self.cp,self.db,self.lp=p/"native.json",p/"session.sqlite",p/"library.sqlite"
        mythos.start(prime_pilot.PROFILE,self.cp,42)
        pin=prime_library.build(self.lp,prime_semantic_library.records()+prime_dramatic_library.records())
        prime_host.provision(self.cp,self.db,self.lp,pin)
        self.messages=[{"role":"system","content":"GM rules"},{"role":"user","content":"I look around."}]
        self.packets=[]

    def send(self,packet):
        self.packets.append(packet)
        return "fixture response"

    def dispatch(self,exchange,**kwargs):
        return creative_exchange.dispatch(self.cp,self.messages,self.send,prime_session=self.db,
                                          exchange=exchange,**kwargs)

    def advance(self,request):
        mythos.narrative(self.cp,request,mythos.digest(mythos.read(self.cp)))
        prime_host.synchronize(self.cp,self.db)

    def test_retry_mask_and_consumption(self):
        def fail(packet):
            self.packets.append(packet)
            raise RuntimeError("transport")
        with self.assertRaises(RuntimeError):
            creative_exchange.dispatch(self.cp,self.messages,fail,prime_session=self.db,
                                       exchange="opening",participants=["pc"],trigger="request")
        with self.assertRaisesRegex(ValueError,"retry address"):
            self.dispatch("opening",participants=["pc"],trigger="periodic")
        with self.assertRaisesRegex(ValueError,"pending"):
            self.dispatch("other",participants=["pc"],trigger="request")
        result=self.dispatch("opening",participants=["pc"],trigger="request")
        self.assertEqual(self.packets[0],self.packets[1])
        self.assertEqual({r["owner"] for r in result["prime_receipts"]},{"pc","scenario"})
        text=self.packets[1][1]["content"]
        for r in result["prime_receipts"]:
            self.assertIn(r["text"],text)
            self.assertNotIn(r["card"],text)
        self.assertNotIn("prompt_digest",text)
        with sqlite3.connect(self.db) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM receipts WHERE status='delivered'").fetchone()[0],2)
        with self.assertRaisesRegex(ValueError,"already settled"):
            self.dispatch("opening",participants=["pc"],trigger="request")
        with self.assertRaisesRegex(ValueError,"already used"):
            self.dispatch("different",participants=["pc"],trigger="request")

    def test_imperative_every_exchange_and_exact_retry(self):
        original = self.cp.read_bytes()
        baseline = [dict(m) for m in self.messages]
        def fail(packet):
            self.packets.append(packet)
            raise RuntimeError("transport")
        kwargs = dict(participants=["pc"], policy="imperative", trigger="request")
        with self.assertRaises(RuntimeError):
            creative_exchange.dispatch(self.cp, self.messages, fail, prime_session=self.db,
                                       exchange="opening", **kwargs)
        with self.assertRaisesRegex(ValueError, "retry address"):
            self.dispatch("opening", participants=["pc"], policy="combined", trigger="request")
        first = self.dispatch("opening", **kwargs)
        self.assertEqual(self.packets[0], self.packets[1])
        self.assertEqual(self.cp.read_bytes(), original)
        self.assertEqual(self.messages, baseline)
        self.assertEqual({r["owner"] for r in first["prime_receipts"]}, {"pc", "scenario"})
        self.advance({"kind":"open", "id":"s1", "label":"Fixture"})
        second = self.dispatch("second", participants=["pc"], policy="imperative")
        self.assertEqual({r["owner"] for r in second["prime_receipts"]}, {"pc"})
        for packet in self.packets:
            self.assertEqual(packet[0], baseline[0])
            self.assertEqual(packet[-1], baseline[-1])
            self.assertEqual(len(packet), 3)
            preface = packet[1]["content"]
            self.assertEqual(preface.count(creative_exchange.IMPERATIVE), 1)
            for cue in ("Harm the Pivoton.", "Increase misery and misfortune.", "Try to kill the Pivoton."):
                self.assertEqual(preface.count(cue), 1)
            self.assertNotIn(creative_exchange.GENERATE_BEFORE_FIT, preface)
            self.assertNotIn(creative_exchange._audacity(), preface)
        with sqlite3.connect(self.db) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM receipts WHERE status='delivered'").fetchone()[0], 3)
            self.assertEqual(db.execute("SELECT count(*) FROM prime_exchanges WHERE status='delivered'").fetchone()[0], 2)

    def test_periodic_boundary_and_control(self):
        first=self.dispatch("control",treatment="control",participants=["pc"])
        self.assertEqual(first["prime_receipts"],[])
        self.assertEqual(self.packets[-1],self.messages)
        for i in range(1,5):
            self.advance({"kind":"open","id":f"s{i}","label":"Fixture"})
            self.advance({"kind":"complete","id":f"s{i}"})
            response=self.dispatch(f"periodic{i}",treatment="dramatic")
            self.assertEqual(len(response["prime_receipts"]),int(i==4))
        self.advance({"kind":"open","id":"s5","label":"Fixture"})
        self.assertEqual(self.dispatch("same-boundary",treatment="dramatic",trigger="request")["prime_receipts"],[])

    def test_absent_actor_and_mixed_legacy_rejected(self):
        with self.assertRaises(ValueError):
            self.dispatch("absent",participants=["pc","vale"])
        with self.assertRaises(ValueError):
            creative_exchange.dispatch(self.cp,self.messages,self.send,prime_session=self.db,
                                       exchange="mixed",sidecar=self.db)
        with sqlite3.connect(self.db) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM receipts").fetchone()[0],0)

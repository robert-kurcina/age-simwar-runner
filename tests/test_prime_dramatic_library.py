import sqlite3
import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import (mythos, prime_affordances, prime_composition,
                                prime_dramatic_library, prime_host, prime_library,
                                prime_pilot, prime_semantic_library, terse_primes)


class AuthoredDramaticPrimeTests(unittest.TestCase):
    def test_library_audit_and_coverage(self):
        records=prime_dramatic_library.records()
        self.assertEqual(len(records),212)
        self.assertEqual(sum(c["metadata"]["origin"]!="new" for c in records),53)
        self.assertEqual(len(terse_primes.rows()),60)
        for seed in (41,42,63):
            cards=prime_composition.dramatic(records,prime_pilot.SCENARIO,seed=seed,owner="scenario")
            self.assertEqual(len(cards),120)
            self.assertEqual({b for c in cards for b in c["bindings"]},
                             prime_affordances.validate_profile(prime_pilot.SCENARIO))
        no_biology=dict(prime_pilot.SCENARIO,capabilities=["ordinary_physical","industrial_machinery"])
        incompatible=[c for c in records if "alien_biology" in c["metadata"]["requires"][0]]
        self.assertTrue(incompatible)
        for c in incompatible:
            self.assertFalse(prime_affordances.eligible(no_biology,{
                "id":c["id"],"text":c["text"],"tags":c["metadata"]["tags"],"requires":c["metadata"]["requires"]}))

    def test_real_six_deck_admission(self):
        with tempfile.TemporaryDirectory() as root:
            root=Path(root)
            cp,lp,db=root/"native.json",root/"library.sqlite",root/"session.sqlite"
            mythos.start(prime_pilot.PROFILE,cp,42)
            before=cp.read_bytes()
            pin=prime_library.build(lp,prime_semantic_library.records()+prime_dramatic_library.records())
            result=prime_host.provision(cp,db,lp,pin)
            self.assertEqual(result["deck_sizes"],{a:120 for a in (*prime_pilot.ACTORS,"scenario")})
            with sqlite3.connect(db) as conn:
                self.assertEqual(conn.execute("SELECT count(*) FROM cards WHERE active=1 AND closed=0").fetchone()[0],720)
                self.assertEqual(conn.execute("PRAGMA integrity_check").fetchone()[0],"ok")
            self.assertEqual(cp.read_bytes(),before)
            receipt=prime_host.reserve(cp,db,"scenario","fixture-exchange")
            prime_host.settle(cp,db,receipt)
            self.assertEqual(cp.read_bytes(),before)

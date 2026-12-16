import sqlite3
import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import mythos, prime_pilot, prime_library as lib, prime_host as host, prime_composition as comp


def fixture_records(manifest):
    # Synthetic texts only; no claim of qualified creative vocabulary.
    records = {}
    for actor, entry in manifest["actors"].items():
        for row in entry["instances"]:
            selector = comp._selector(row)
            identity = lib.digest(selector)
            for i in range(120):
                key = f"{identity}:{i}"
                records[key] = {"id":key,"kind":"semantic","text":f"Fixture {identity} {i}.",
                                "metadata":{"sources":[selector]}}
    tags = sorted(f"{axis}:{value}" for axis,values in manifest["scenario"]["affordances"].items()
                  for value in values)
    for i in range(120):
        key=f"dramatic:{i}"
        records[key]={"id":key,"kind":"dramatic","text":f"Fixture Event {i}.",
                      "metadata":{"tags":tags,"requires":[[]]}}
    return list(records.values())


class NativePrimeHostTests(unittest.TestCase):
    def test_paired_admission_sync_and_fork(self):
        with tempfile.TemporaryDirectory() as root:
            p=Path(root); cp=p/"native.json"; db=p/"private.sqlite"; lp=p/"library.sqlite"
            mythos.start(prime_pilot.PROFILE,cp,41)
            manifest=prime_pilot.opening(cp)
            pin=lib.build(lp,fixture_records(manifest))
            result=host.provision(cp,db,lp,pin)
            self.assertEqual(result["deck_sizes"],{a:120 for a in (*prime_pilot.ACTORS,"scenario")})
            first=host.reserve(cp,db,"pc","opening")
            self.assertEqual(first,host.reserve(cp,db,"pc","opening"))
            with self.assertRaisesRegex(ValueError,"pending"):
                host.backup(cp,db,p/"blocked")
            host.settle(cp,db,first)
            host.backup(cp,db,p/"backup")
            branch=p/"branch.json"; branchdb=p/"branch.sqlite"
            host.fork(p/"backup",branch,branchdb,lp)
            self.assertEqual(host.reserve(branch,branchdb,"pc","opening")["card"],first["card"])
            a=host.reserve(cp,db,"pc","next")
            b=host.reserve(branch,branchdb,"pc","next")
            self.assertEqual(a["card"],b["card"])
            host.settle(cp,db,a)
            host.settle(branch,branchdb,b)
            mythos.narrative(cp,{"kind":"open","id":"one","label":"Assess the mill"},
                             result["revision"])
            with self.assertRaisesRegex(ValueError,"revision mismatch"):
                host.reserve(cp,db,"pc","later")
            host.synchronize(cp,db)
            self.assertEqual(host.reserve(cp,db,"pc","later")["revision"],mythos.digest(mythos.read(cp)))
            with self.assertRaises(ValueError):
                host.reserve(branch,db,"pc","wrong")
            with sqlite3.connect(branchdb) as conn:
                self.assertEqual(conn.execute("SELECT count(*) FROM receipts").fetchone()[0],2)

    def test_shortage_does_not_publish(self):
        with tempfile.TemporaryDirectory() as root:
            p=Path(root); cp=p/"native.json"; db=p/"private.sqlite"; lp=p/"library.sqlite"
            mythos.start(prime_pilot.PROFILE,cp,41)
            records=fixture_records(prime_pilot.opening(cp))
            pin=lib.build(lp,[r for r in records if r["kind"]=="dramatic"])
            with self.assertRaisesRegex(ValueError,"coverage shortage"):
                host.provision(cp,db,lp,pin)
            self.assertFalse(db.exists())

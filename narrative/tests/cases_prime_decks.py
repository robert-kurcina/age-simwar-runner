import concurrent.futures
import sqlite3
import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import mythos, prime_pilot, prime_library as lib, prime_decks as decks


class PrimeDeckTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.library = root / "library.sqlite"
        self.session = root / "session.sqlite"
        self.records = [{"id": str(i), "kind": "semantic", "text": text, "metadata": {}}
                        for i, text in enumerate(("Stop!", "Who did this?", "I know.", "Don't move."))]
        self.pin = lib.build(self.library, self.records)
        decks.create(self.session, "s", 42, self.library, self.pin)
        self.cards = [{"id": c["id"], "prime": c["id"], "bindings": ["fixture"]} for c in self.records]
        for owner in ("pc", "helen"):
            decks.install(self.session, "s", owner, "semantic", self.cards, self.library)

    def draw(self, owner, i):
        receipt = decks.reserve(self.session, "s", owner, str(i), "revision")
        self.assertEqual(receipt, decks.reserve(self.session, "s", owner, str(i), "revision"))
        settled = decks.settle(self.session, "s", owner, str(i), "revision")
        self.assertEqual(settled, decks.settle(self.session, "s", owner, str(i), "revision"))
        self.assertEqual(decks.project(settled), {"text": receipt["text"]})
        return receipt

    def test_cycles_and_independence(self):
        first = [self.draw("pc", i) for i in range(4)]
        self.assertEqual(len({r["card"] for r in first}), 4)
        with sqlite3.connect(self.session) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM cards WHERE owner='helen' AND closed=0").fetchone()[0], 4)
        second = [self.draw("pc", i) for i in range(4,8)]
        self.assertEqual(len({r["card"] for r in second}), 4)
        self.assertNotEqual(first[-1]["card"], second[0]["card"])
        self.assertTrue(all(r["cycle"] == 1 for r in second))
        self.assertEqual(self.draw("pc", 0)["card"], first[0]["card"])

    def test_pending_concurrent_and_abandon(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            rows = list(pool.map(lambda _: decks.reserve(self.session,"s","pc","x","r"), range(4)))
        self.assertTrue(all(r == rows[0] for r in rows))
        with self.assertRaises(ValueError):
            decks.reserve(self.session,"s","pc","y","r")
        with self.assertRaises(ValueError):
            decks.reserve(self.session,"s","pc","x","different")
        abandoned = decks.settle(self.session,"s","pc","x","r",status="abandoned")
        with self.assertRaises(ValueError):
            decks.project(abandoned)
        self.assertNotEqual(decks.reserve(self.session,"s","pc","y","r")["card"], rows[0]["card"])
        with self.assertRaises(ValueError):
            decks.reserve(self.session,"wrong","pc","z","r")

    def test_pin_and_duplicate_rejection(self):
        with self.assertRaises(FileExistsError):
            lib.build(self.library,self.records)
        with self.assertRaises(ValueError):
            lib.read(self.library,"wrong")
        with self.assertRaises(ValueError):
            decks.install(self.session,"s","dup","semantic",[self.cards[0],dict(self.cards[0],id="other")],self.library)
        with sqlite3.connect(self.library) as db:
            db.execute("UPDATE primes SET text='tampered' WHERE id='0'")
        with self.assertRaises(ValueError):
            lib.read(self.library,self.pin)


class PilotAdmissionTests(unittest.TestCase):
    def test_opening(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)/"session.json"
            mythos.start(prime_pilot.PROFILE,path,41)
            before = path.read_bytes()
            result = prime_pilot.opening(path)
            self.assertEqual(set(result["actors"]),set(prime_pilot.ACTORS))
            self.assertIn("beliefs",result["actors"]["pc"]["unknown"])
            skills = [r for r in result["actors"]["pc"]["instances"] if r["family"]=="skill"]
            self.assertEqual(len(skills),6)
            self.assertTrue(all(r["catalog_binding"].startswith("core-options:trait:") for r in skills))
            self.assertNotIn("literal_ghost",result["scenario"]["capabilities"])
            self.assertEqual(path.read_bytes(),before)

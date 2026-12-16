"""Composed Prime host: meaningful interactions need not be new Spotlights."""
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from age_runtime.mythos import (
    creative_exchange, mythos, prime_dramatic_library, prime_host,
    prime_library, prime_pilot, prime_reconciliation, prime_sarnalen,
    prime_semantic_library,
)


class PrimeInteractionBoundaryTests(unittest.TestCase):
    def exercise(self, profile, records, initial, newcomer, journey, renewal):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cp, db, library = (root / name for name in ("game.json", "private.sqlite", "library.sqlite"))
            mythos.start(profile, cp, 42)
            pin = prime_library.build(library, records)
            prime_host.provision(cp, db, library, pin)

            def revision():
                return mythos.digest(mythos.read(cp))

            def action(name):
                proposal = {"action": name, "dice": {"favor": 0, "drama": 0}} if name == "survey_lower_access" else None
                mythos.act(cp, name, revision(), proposal=proposal)
                prime_host.synchronize(cp, db)

            def send(exchange, actors, trigger="periodic", callback=lambda packet: packet):
                return creative_exchange.dispatch(
                    cp, [{"role": "user", "content": "Fixture interaction " + exchange}],
                    callback, prime_session=db, exchange=exchange, participants=actors,
                    treatment="combined", policy="ordinary", trigger=trigger,
                )

            def count():
                with closing(sqlite3.connect(db)) as conn:
                    return conn.execute("SELECT count(*) FROM receipts").fetchone()[0]

            def review(result, expected):
                self.assertEqual({r["owner"] for r in result["prime_receipts"]}, set(expected))
                packet = result["response"][0]["content"]
                associations = json.loads(packet.split("Selected character associations (data):\n", 1)[1].split("\n\n", 1)[0])
                self.assertEqual({a["actor"]: a["text"] for a in associations},
                                 {r["owner"]: r["text"] for r in result["prime_receipts"] if r["owner"] != "scenario"})
                for receipt in result["prime_receipts"]:
                    if receipt["owner"] == "scenario":
                        self.assertEqual(packet.split("Selected dramatic opportunity (data):\n", 1)[1], receipt["text"])
                    self.assertNotIn(receipt["card"], packet)
                    prime_reconciliation.record(cp, db, result["prime_exchange"], receipt["owner"],
                                                "unused", "Transport fixture, no creative realization")
                for field in ("prompt_digest", "source_pin", "library_pin", "candidate_counts"):
                    self.assertNotIn(field, packet)

            mythos.narrative(cp, {"kind": "open", "id": "one", "label": "Meaningful encounter"}, revision())
            prime_host.synchronize(cp, db)
            with self.assertRaisesRegex(ValueError, "present available"):
                send("absent", ["pc", newcomer])
            self.assertEqual(count(), 0)
            before = cp.read_bytes()
            opening = send("opening", initial, trigger="request")
            review(opening, [*initial, "scenario"])
            self.assertEqual(cp.read_bytes(), before)
            with self.assertRaisesRegex(ValueError, "already used"):
                send("redraw", initial)
            self.assertEqual(count(), len(initial) + 1)

            for name in journey:
                action(name)
            before = cp.read_bytes()
            failed_packets = []

            def fail(packet):
                failed_packets.append(packet)
                raise RuntimeError("transport interrupted")

            with self.assertRaisesRegex(RuntimeError, "transport interrupted"):
                send("arrival", ["pc", newcomer], callback=fail)
            pending_count = count()
            with self.assertRaisesRegex(ValueError, "retry address"):
                send("arrival", ["pc"])
            with self.assertRaisesRegex(ValueError, "pending"):
                send("replacement", ["pc", newcomer])
            arrival = send("arrival", ["pc", newcomer])
            self.assertEqual(arrival["response"], failed_packets[0])
            self.assertEqual(count(), pending_count)
            self.assertEqual(cp.read_bytes(), before)
            review(arrival, ["pc", newcomer])
            with self.assertRaisesRegex(ValueError, "delivered selected Prime required"):
                prime_reconciliation.record(cp, db, "arrival", "scenario", "unused", "No such draw")
            with self.assertRaisesRegex(ValueError, "already used"):
                send("unchanged", ["pc", newcomer])

            action(renewal)
            before = cp.read_bytes()
            renewed = send("renewed", ["pc", newcomer])
            review(renewed, ["pc", newcomer])
            self.assertEqual(cp.read_bytes(), before)
            self.assertEqual(count(), len(initial) + 5)
            for owner in ("pc", newcomer):
                prior = next(r for r in arrival["prime_receipts"] if r["owner"] == owner)
                later = next(r for r in renewed["prime_receipts"] if r["owner"] == owner)
                self.assertNotEqual(prior["card"], later["card"])
            state = mythos.read(cp)
            self.assertEqual([(s["id"], s["status"]) for s in state["pacing"]["spotlights"]], [("one", "active")])
            mythos.narrative(cp, {"kind": "complete", "id": "one"}, revision())
            prime_host.synchronize(cp, db)
            mythos.verify(mythos.read(cp))
            prime_host.backup(cp, db, root / "verified")
            with closing(sqlite3.connect(db)) as conn:
                self.assertEqual(conn.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
                self.assertEqual(conn.execute("PRAGMA foreign_key_check").fetchall(), [])
                self.assertEqual(conn.execute("SELECT count(*) FROM prime_exchanges WHERE status='delivered'").fetchone()[0], 3)
                self.assertEqual(conn.execute("SELECT count(*) FROM receipts WHERE status='pending'").fetchone()[0], 0)
                self.assertEqual(conn.execute("SELECT count(*) FROM prime_outcomes").fetchone()[0], len(initial) + 5)
                self.assertEqual(conn.execute("SELECT count(*) FROM receipts WHERE owner='scenario'").fetchone()[0], 1)

    def test_second_whistle_new_actor_and_renewal(self):
        self.exercise(prime_pilot.PROFILE,
                      prime_semantic_library.records() + prime_dramatic_library.records(),
                      ["pc"], "helen", ["arrange_shutdown", "move:Winding Room Ruins", "survey_lower_access", "move:Lower Platform"], "observe_lower")

    def test_seal_new_actor_and_renewal(self):
        self.exercise(prime_sarnalen.PROFILE,
                      prime_sarnalen.roster_records() + prime_sarnalen.dramatic_records(),
                      ["pc", "guild"], "examiner", ["accept_survey", "move:Approach", "move:Chamber", "inspect_seal"], "consult_examiner")

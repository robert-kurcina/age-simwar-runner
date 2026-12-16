"""Real native scheduler, terse projection, and unchanged historical behavior."""
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import creative_exchange as creative, dramatic_control as control, mythos, terse_primes


class TersePrimeTests(unittest.TestCase):
    def test_catalog(self):
        rows = terse_primes.rows()
        self.assertEqual(len(rows), 60)
        self.assertEqual(len({r[0] for r in rows}), 60)
        self.assertEqual(len({r[3] for r in rows}), 60)
        self.assertTrue(all(len(r[3].split()) <= 12 for r in rows))
        self.assertIn("The building blew up.", [r[3] for r in rows])

    def test_native_scheduler_and_masking(self):
        with tempfile.TemporaryDirectory() as directory:
            checkpoint = Path(directory) / "session.json"
            sidecar = Path(directory) / "private.sqlite"
            mythos.start("second-whistle-dxd-epistemic", checkpoint, 41)
            before = checkpoint.read_bytes()
            self.assertEqual(control.provision(checkpoint, sidecar, treatment="terse"), {})
            with sqlite3.connect(sidecar) as db:
                self.assertEqual(db.execute("SELECT count(*) FROM seeds").fetchone()[0], 60)
                self.assertEqual(db.execute("SELECT version FROM terse_treatment").fetchone()[0],
                                 terse_primes.VERSION)
                self.assertEqual(set(r[0] for r in db.execute("SELECT seed FROM eligible WHERE actor='pc'")),
                                 {r[0] for r in terse_primes.rows()})
            self.assertIsNone(control.gm_offer(checkpoint, sidecar))
            with self.assertRaises(ValueError):
                control.synchronize(checkpoint, sidecar, {"pc": []})
            with self.assertRaises(ValueError):
                control.gm_offer(checkpoint, sidecar, "request", actor="pc")
            selected = control.gm_offer(checkpoint, sidecar, "request")
            self.assertEqual(set(selected), {"event"})
            self.assertEqual(control.gm_offer(checkpoint, sidecar, "request"), selected)
            receipt = creative.prepare(checkpoint, sidecar=sidecar)["provocation"]
            self.assertEqual(control.model_event(sidecar, receipt), selected)
            self.assertEqual(checkpoint.read_bytes(), before)
            messages = [{"role": "system", "content": "GM baseline"},
                        {"role": "user", "content": "Continue"}]
            sent = []
            output = creative.dispatch(checkpoint, messages, lambda packet: sent.append(packet) or "GM",
                                       sidecar=sidecar)
            self.assertEqual(output["offer_id"], receipt["offer_id"])
            self.assertEqual(sent[0][1]["content"],
                             creative.EVENT_DIRECTION + "\n\nSelected dramatic opportunity (data):\n"
                             + selected["event"])
            self.assertEqual(len(messages), 2)
            self.assertNotIn(receipt["offer_id"], json.dumps(sent))
            self.assertEqual(checkpoint.read_bytes(), before)
            state, _, revision = control._snapshot(checkpoint)
            fact = {"id": "fact:terse_fixture", "location": state["location"],
                    "description": "A fixture event occurred.", "basis": "Test fixture.", "known_by": []}
            mythos.establish(checkpoint, {"gm_fact": fact}, revision)
            control.synchronize(checkpoint, sidecar)
            control.acknowledge(checkpoint, sidecar, receipt["offer_id"], "realized", fact["id"])
            self.assertIsNone(control.gm_offer(checkpoint, sidecar, "request"))
            for i in range(4):
                for request in ({"kind": "open", "id": f"terse_{i}", "label": "Fixture"},
                                {"kind": "complete", "id": f"terse_{i}"}):
                    _, _, revision = control._snapshot(checkpoint)
                    mythos.narrative(checkpoint, request, revision)
            control.synchronize(checkpoint, sidecar)
            second = control.gm_offer(checkpoint, sidecar)
            self.assertIsNotNone(second)
            self.assertNotEqual(selected, second)
            control._snapshot(checkpoint)

    def test_admission(self):
        with tempfile.TemporaryDirectory() as directory:
            checkpoint = Path(directory) / "session.json"
            sidecar = Path(directory) / "private.sqlite"
            mythos.start("the-unflooded-dxd-selective", checkpoint, 41)
            with self.assertRaises(ValueError):
                control.provision(checkpoint, sidecar, treatment="terse")
            self.assertFalse(sidecar.exists())

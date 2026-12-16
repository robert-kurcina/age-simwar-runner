import json
import tempfile
import subprocess
import sys
import unittest
from pathlib import Path

from age_runtime.mythos import interaction_primes as primes, mythos


class InteractionPrimeTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "session.json"
        self.state = mythos.initial("seal-beneath-city-dxd-economic-qualification", 42)
        self.path.write_text(json.dumps(self.state))

    def bind(self, **changes):
        address = dict(seed=63, exchange="interaction-1", participants=["pc", "companion"])
        return primes.InteractionPrimes(self.path, **(address | changes))

    def test_selected_only_retry_and_state_integrity(self):
        before = self.path.read_bytes()
        bound = self.bind()
        result = bound.request()
        receipt = bound.receipt()
        self.assertEqual(receipt["candidate_counts"], {"companion": 2, "pc": 10})
        self.assertEqual(len(result["associations"]), 2)
        self.assertEqual(set(result), {"direction", "associations"})
        for public, private in zip(result["associations"], receipt["selections"]):
            self.assertEqual(public, {"actor": private["actor"], "text": private["text"]})
        self.assertEqual(bound.request(), result)
        self.assertEqual(self.bind(participants=["companion", "pc"]).request(), result)
        self.assertEqual(self.bind(participants=["pc"]).request()["associations"],
                         [a for a in result["associations"] if a["actor"] == "pc"])
        receipt["selections"].clear()
        result["associations"].clear()
        self.assertEqual(len(bound.request()["associations"]), 2)
        self.assertEqual(self.path.read_bytes(), before)
        mythos.verify(self.state)

    def test_new_exchange_randomizes_and_does_not_advance_dice(self):
        draws = [self.bind(exchange=f"exchange-{i}").receipt()["selections"] for i in range(24)]
        self.assertGreater(len({d[1]["source"] for d in draws}), 1)
        self.assertEqual(mythos.read(self.path), self.state)
        self.assertEqual(self.bind(participants=[]).request()["associations"], [])

    def test_zero_one_and_many_entries_and_equal_hook_probability(self):
        self.assertIsNone(primes._draw({}, 1, "one", "pc"))
        pool = {"one": {"expressions": ("first",), "target": None}}
        self.assertEqual(primes._draw(pool, 1, "one", "pc")["text"], "first")
        pool.update({f"entry-{i}": {"expressions": tuple(str(j) for j in range(30)), "target": None}
                     for i in range(11)})
        a = [primes._draw(pool, 42, str(i), "pc")["source"] for i in range(250)]
        pool["one"]["expressions"] = tuple(str(i) for i in range(100))
        b = [primes._draw(pool, 42, str(i), "pc")["source"] for i in range(250)]
        self.assertEqual(a, b)
        self.assertEqual(set(a), set(pool))

    def test_private_optional_record_and_demeanor(self):
        optional = {"actor": "pc", "axis": "desire", "value": "Duty", "source_ref": "private:assigned-duty"}
        selected = False
        for i in range(80):
            bound = self.bind(exchange=f"duty-{i}", reviewed=[optional])
            self.assertEqual(bound.receipt()["candidate_counts"]["pc"], 11)
            self.assertNotIn(optional["source_ref"], repr(bound.request()))
            if any(d["source"] == "reviewed:" + optional["source_ref"] for d in bound.receipt()["selections"]):
                selected = True
                break
        self.assertTrue(selected)
        with self.assertRaises(ValueError):
            self.bind(reviewed=[optional, optional])
        with self.assertRaises(ValueError):
            self.bind(reviewed=[dict(optional, source_ref="")])
        self.state = mythos.initial("boothbay-integrated-s36-dxd-npc-morale", 42)
        self.path.write_text(json.dumps(self.state))
        _, rules = mythos.load(self.state["scenario"])
        pool = primes._pool(self.state, rules, "vane", ["pc", "vane"], [])
        self.assertEqual(pool["demeanor:pc"]["target"], "pc")
        self.assertNotIn("demeanor:pc", primes._pool(self.state, rules, "vane", ["vane"], []))

    def test_bad_scope_and_stale_snapshot(self):
        for participants in (["pc", "custodian"], ["pc", "unknown"], ["companion"], ["pc", "pc"]):
            with self.assertRaises(ValueError):
                self.bind(participants=participants)
        bound = self.bind()
        state = mythos.step(self.state, "accept_survey")
        mythos.verify(state)
        self.path.write_text(json.dumps(state))
        with self.assertRaises(ValueError):
            bound.request()

    def test_cli_selected_only_and_stale_request(self):
        config = self.path.parent / "private-request.json"
        payload = {"revision": mythos.digest(self.state), "seed": 63, "exchange": "interaction-1",
                   "participants": ["pc", "companion"], "reviewed": []}
        config.write_text(json.dumps(payload))
        command = [sys.executable, "game.py", "semantic-prime", str(self.path), str(config)]
        result = subprocess.run(command, capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(result.stdout), self.bind().request())
        payload["revision"] = "private-stale-marker"
        config.write_text(json.dumps(payload))
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("private-stale-marker", result.stderr)

"""Native replay and real contextual-pool integration (not mocked snapshots)."""
import sqlite3
import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import creative_exchange, dramatic_control as control, dramatic_hooks, mythos


class NativeDramaticControlTests(unittest.TestCase):
    def test_real_scenarios_and_native_receipts(self):
        for sid in ("the-unflooded-dxd-selective", "second-whistle-dxd-trial"):
            with self.subTest(scenario=sid), tempfile.TemporaryDirectory() as directory:
                checkpoint = Path(directory) / "session.json"
                sidecar = Path(directory) / "private.sqlite"
                mythos.start(sid, checkpoint, 41)
                state, rules, revision = control._snapshot(checkpoint)
                pool = [r[0] for r in dramatic_hooks.contextual_seeds(
                    control.TABLE.read_text(encoding="utf-8"), control.POOLS[sid])]
                # Fixture permits all rows to exercise storage and delivery.
                # It is not a gameplay claim that all contexts are eligible.
                review = {actor: pool for actor in ("pc", *rules["crucible_drives"])}
                self.assertEqual(len(pool), 80)
                raw = checkpoint.read_bytes()
                self.assertEqual(control.provision(checkpoint, sidecar, review), {})
                with sqlite3.connect(sidecar) as db:
                    self.assertEqual(db.execute("SELECT count(*) FROM hooks").fetchone()[0],
                                     3 + len(rules["crucible_drives"]))
                selected = control.gm_offer(checkpoint, sidecar, "request", actor="pc")
                self.assertEqual(set(selected), {"offer_id", "actor", "event", "scope"})
                self.assertEqual(checkpoint.read_bytes(), raw)
                self.assertEqual(control.gm_offer(checkpoint, sidecar, "request"), selected)
                with self.assertRaises(ValueError):
                    control.acknowledge(checkpoint, sidecar, selected["offer_id"],
                                        "realized", "fact:missing")
                fact = {"id": "fact:hook_fixture", "location": state["location"],
                        "description": "A fixture event occurred.",
                        "basis": "Native adapter integration fixture.", "known_by": []}
                mythos.establish(checkpoint, {"gm_fact": fact}, revision)
                with self.assertRaises(ValueError):
                    control.gm_offer(checkpoint, sidecar, "request")
                control.synchronize(checkpoint, sidecar, review)
                self.assertEqual(control.acknowledge(checkpoint, sidecar, selected["offer_id"],
                                                     "realized", fact["id"]), {})
                state, _, revision = control._snapshot(checkpoint)
                fact.update(id="fact:hook_closed", description="The fixture event ended.")
                mythos.establish(checkpoint, {"gm_fact": fact}, revision)
                control.synchronize(checkpoint, sidecar, review)
                self.assertEqual(control.close_hook(checkpoint, sidecar, selected["offer_id"],
                                                    fact["id"]), {})
                for i in range(4):
                    for request in ({"kind": "open", "id": f"fixture_{i}", "label": "Fixture"},
                                    {"kind": "complete", "id": f"fixture_{i}"}):
                        _, _, revision = control._snapshot(checkpoint)
                        mythos.narrative(checkpoint, request, revision)
                control.synchronize(checkpoint, sidecar, review)
                contribution = creative_exchange.prepare(checkpoint, policy="combined", sidecar=sidecar)
                self.assertIsNotNone(contribution["provocation"])
                self.assertIn(creative_exchange.GENERATE_BEFORE_FIT, contribution["preface"])
                self.assertEqual(contribution["provocation"],
                                 control.gm_offer(checkpoint, sidecar, "periodic"))
                self.assertEqual(creative_exchange.prepare(checkpoint),
                                 {"preface": None, "provocation": None})
                control._snapshot(checkpoint)


    def test_additional_scenario_pool_provisioning(self):
        for sid, prefix in (
            ("those-we-trust-dxd-trial", "T"),
            ("boothbay-integrated-s36-dxd-pivoton-unrestrained", "B"),
        ):
            with self.subTest(scenario=sid), tempfile.TemporaryDirectory() as directory:
                checkpoint = Path(directory) / "session.json"
                sidecar = Path(directory) / "private.sqlite"
                mythos.start(sid, checkpoint, 41)
                _, rules, _ = control._snapshot(checkpoint)
                source, pool = control.table_for(sid)
                self.assertEqual(pool, prefix)
                self.assertEqual(source, control.TRUST_BOOTHBAY_TABLE)
                rows = dramatic_hooks.contextual_seeds(source.read_text(encoding="utf-8"), pool)
                ids = [row[0] for row in rows]
                self.assertEqual(len(ids), 50)
                review = {actor: ids for actor in ("pc", *rules["crucible_drives"])}
                raw = checkpoint.read_bytes()
                self.assertEqual(control.provision(checkpoint, sidecar, review), {})
                with sqlite3.connect(sidecar) as db:
                    self.assertEqual(db.execute("SELECT id FROM seeds ORDER BY id").fetchall(),
                                     [(identity,) for identity in ids])
                selected = control.gm_offer(checkpoint, sidecar, "request", actor="pc")
                self.assertIn(selected["event"], [row[3] for row in rows])
                self.assertEqual(control.gm_offer(checkpoint, sidecar, "request"), selected)
                self.assertEqual(checkpoint.read_bytes(), raw)



    def test_shared_scenario_pool_provisioning(self):
        from age_runtime.mythos import dramatic_pools as pools

        sources = pools.load_sources(control.ROOT / "docs")
        for sid in pools.PROFILES:
            with self.subTest(scenario=sid), tempfile.TemporaryDirectory() as directory:
                checkpoint = Path(directory) / "session.json"
                sidecar = Path(directory) / "private.sqlite"
                mythos.start(sid, checkpoint, 41)
                state, rules, _ = control._snapshot(checkpoint)
                manifest = pools.manifest_for(sid)
                ids = sorted(i for layer in manifest["layers"].values() for i in layer)
                roster = pools.major_ids(sid)
                self.assertTrue(roster <= set(state["npcs"]))
                # All approved candidates for a synthetic import fixture only.
                review = {actor: ids for actor in roster | {"pc"}}
                before = checkpoint.read_bytes()
                self.assertEqual(control.provision(checkpoint, sidecar, review), {})
                with sqlite3.connect(sidecar) as db:
                    self.assertEqual(db.execute("SELECT id FROM seeds ORDER BY id").fetchall(),
                                     [(i,) for i in ids])
                    expected = {r[0]: r for markdown in sources.values()
                                for prefix in ("U", "W", "T", "B")
                                if any(line.startswith("| " + prefix) for line in markdown.splitlines())
                                for r in dramatic_hooks.contextual_seeds(markdown, prefix)}
                    self.assertEqual(db.execute("SELECT id,scope,emphasis,text FROM seeds ORDER BY id").fetchall(),
                                     [expected[i] for i in ids])
                    self.assertEqual(dict(db.execute("SELECT actor,count(*) FROM hooks GROUP BY actor")),
                                     {"pc": 3, **{a: 1 for a in roster}})
                event = control.gm_offer(checkpoint, sidecar, "request", actor="pc")
                self.assertEqual(set(event), {"offer_id", "actor", "event", "scope"})
                self.assertEqual(event, control.gm_offer(checkpoint, sidecar, "request"))
                self.assertEqual(checkpoint.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()

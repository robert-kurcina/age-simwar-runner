"""Validate the actual contextual source against the production SQLite loader."""
import sqlite3
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from age_runtime.mythos import dramatic_hooks as hooks

TABLE = Path(__file__).resolve().parents[1] / "docs/narrative-v15-fear-contextual-events.md"


class ContextualEventLibraryTests(unittest.TestCase):
    def test_actual_pools_and_expansion_diversity(self):
        markdown = TABLE.read_text(encoding="utf-8")
        all_text = set()
        for pool in ("U", "W"):
            rows = hooks.contextual_seeds(markdown, pool)
            self.assertEqual([row[0] for row in rows], [f"{pool}{i:02d}" for i in range(1, 81)])
            self.assertEqual(Counter(row[2] for row in rows[30:]), {
                "transformation": 5, "existential": 5, "trauma": 5, "weirdness": 5,
                "calamity": 5, "danger": 5, "conflict": 5, "irreversible change": 5,
                "audacious opportunity": 5, "triumph": 5,
            })
            for identity, scope, emphasis, seed in rows:
                self.assertTrue(scope.strip() and emphasis.strip() and seed.strip())
                self.assertNotIn(seed.casefold(), all_text)
                all_text.add(seed.casefold())

    def test_actual_sqlite_import_and_pinned_existing_pool(self):
        markdown = TABLE.read_text(encoding="utf-8")
        for pool in ("U", "W"):
            with self.subTest(pool=pool), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "private.sqlite"
                # Simulate earlier 30-row imports without mutating the source file.
                earlier = "\n".join(line for line in markdown.splitlines()
                                    if not (line.startswith("| " + pool) and
                                            line.split("|")[1].strip()[1:].isdigit() and
                                            int(line.split("|")[1].strip()[1:]) > 30))
                hooks.initialize(path, "existing", 41, earlier, pool)
                with sqlite3.connect(path) as db:
                    self.assertEqual(db.execute("SELECT count(*) FROM seeds").fetchone()[0], 30)
                    old_source = db.execute("SELECT source FROM meta").fetchone()[0]
                with self.assertRaises(FileExistsError):
                    hooks.initialize(path, "existing", 41, markdown, pool)
                with sqlite3.connect(path) as db:
                    self.assertEqual(db.execute("SELECT count(*) FROM seeds").fetchone()[0], 30)
                    self.assertEqual(db.execute("SELECT source FROM meta").fetchone()[0], old_source)
                fresh = Path(directory) / "fresh.sqlite"
                hooks.initialize(fresh, "new", 41, markdown, pool)
                rows = hooks.contextual_seeds(markdown, pool)
                with sqlite3.connect(fresh) as db:
                    self.assertEqual(db.execute("SELECT id,scope,emphasis,text FROM seeds ORDER BY id").fetchall(), rows)
                    self.assertNotEqual(db.execute("SELECT source FROM meta").fetchone()[0], old_source)
                ids = [row[0] for row in rows[30:]]
                self.assertEqual(hooks.sync(fresh, "new", "r1", 4, {
                    "pc": {"role": "pivoton", "eligible": ids},
                    "npc": {"role": "major", "eligible": ids},
                }), {})
                offer = hooks.offer(fresh, "new", "r1", actor="pc")
                self.assertIn(offer["event"], [row[3] for row in rows[30:]])
                self.assertEqual(offer, hooks.offer(fresh, "new", "r1", actor="pc"))
                self.assertEqual(set(offer), {"offer_id", "actor", "event", "scope"})


    def test_trust_and_boothbay_actual_source_and_isolation(self):
        new_table = TABLE.with_name("narrative-v15-fear-trust-boothbay-events.md")
        markdown = new_table.read_text(encoding="utf-8")
        old_texts = {row[3].casefold() for pool in ("U", "W")
                     for row in hooks.contextual_seeds(TABLE.read_text(encoding="utf-8"), pool)}
        for pool, other in (("T", "B"), ("B", "T")):
            rows = hooks.contextual_seeds(markdown, pool)
            ids = [row[0] for row in rows]
            self.assertEqual(ids, [f"{pool}{i:02d}" for i in range(1, 51)])
            for row in rows:
                self.assertNotIn(row[3].casefold(), old_texts)
                old_texts.add(row[3].casefold())
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "private.sqlite"
                hooks.initialize(path, "new", 41, markdown, pool)
                with sqlite3.connect(path) as db:
                    self.assertEqual(db.execute(
                        "SELECT id,scope,emphasis,text FROM seeds ORDER BY id").fetchall(), rows)
                with self.assertRaises(ValueError):
                    hooks.sync(path, "new", "r1", 4, {
                        "pc": {"role": "pivoton", "eligible": [other + "01"]}})
                self.assertEqual(hooks.sync(path, "new", "r1", 4, {
                    "pc": {"role": "pivoton", "eligible": ids},
                    "npc": {"role": "major", "eligible": ids},
                }), {})
                offer = hooks.offer(path, "new", "r1", actor="pc")
                self.assertIn(offer["event"], [row[3] for row in rows])
                self.assertEqual(offer, hooks.offer(path, "new", "r1", actor="pc"))
                self.assertEqual(set(offer), {"offer_id", "actor", "event", "scope"})


if __name__ == "__main__":
    unittest.main()

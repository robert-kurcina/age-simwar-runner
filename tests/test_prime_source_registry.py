import copy
import json
import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import prime_source_registry as registry


class PrimeSourceInventoryTests(unittest.TestCase):
    def test_pinned_inventory(self):
        data = registry.load()
        self.assertEqual(len(data["sources"]), 4)
        self.assertEqual(len(data["entries"]), 844)
        counts = {}
        for entry in data["entries"]:
            key = entry["source"] + ":" + entry["family"]
            counts[key] = counts.get(key, 0) + 1
        self.assertEqual(counts, {"core-options:trait":278,"sarnalen-traits:trait":306,"core-creation:environ":8,"core-creation:society":5,"core-creation:culture":8,"sarnalen-creation:environ":16,"sarnalen-creation:society":10,"sarnalen-creation:culture":10,"core-options:trade":8,"core-options:profession":31,"core-creation:desire":8,"core-creation:age_group":11,"core-creation:notable_feature":33,"core-creation:descriptor":36,"core-creation:blemish":36,"core-creation:tragedy_seed":36,"core-creation:belief":4})
        candidates = registry.label_candidates(data, "trait", "[Paranoid X]")
        self.assertEqual(len(candidates), 2)
        self.assertNotEqual(*candidates)
        self.assertEqual(registry.label_candidates(data, "trait", "unrecorded"), ())

    def test_bad_identity_and_pin(self):
        data = registry.load()
        for field in ("duplicate", "pin", "source"):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as root:
                invalid = copy.deepcopy(data)
                if field == "duplicate":
                    invalid["entries"].append(invalid["entries"][0])
                elif field == "pin":
                    invalid["sources"][0]["blob"] = "unknown"
                else:
                    invalid["entries"][0]["source"] = "unknown"
                path = Path(root) / "inventory.json"
                path.write_text(json.dumps(invalid), encoding="utf-8")
                with self.assertRaises(ValueError):
                    registry.load(path)

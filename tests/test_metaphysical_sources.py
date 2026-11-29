import copy
import json
import unittest
from pathlib import Path
from age_runtime.mythos import metaphysical_sources, mythos

LIBRARY = json.loads((Path(__file__).resolve().parents[1] / "frameworks/mythos/fear-metaphysical-sources.json").read_text(encoding="utf-8"))

class MetaphysicalSourcesTests(unittest.TestCase):
    def test_boothbay_runtime_binding(self):
        story, rules = mythos.load("boothbay-expanded")
        self.assertEqual(rules["metaphysical_sources"]["mechanisms"], ["q_shift", "memsics"])
        self.assertEqual(set(story["metaphysical_context"]["mechanisms"]), {"q_shift", "memsics"})
        self.assertNotIn("t_shift", story["metaphysical_context"]["mechanisms"])

    def test_reviewed_premises_project_without_state(self):
        selection = {"version": 1, "mechanisms": ["q_shift", "memsics"]}
        before = copy.deepcopy(selection), copy.deepcopy(LIBRARY)
        packet = metaphysical_sources.projection(selection, LIBRARY)
        self.assertEqual(set(packet["mechanisms"]), {"q_shift", "memsics"})
        self.assertEqual((selection, LIBRARY), before)
        packet["mechanisms"]["q_shift"]["established"].clear()
        self.assertTrue(LIBRARY["mechanisms"]["q_shift"]["established"])

    def test_name_only_cannot_be_selected(self):
        for ident in ("t_shift", "g_shift", "l_shift", "g_star_shift"):
            with self.assertRaises(ValueError):
                metaphysical_sources.validate_selection({"version": 1, "mechanisms": [ident]}, LIBRARY)

    def test_invalid_reference_or_duplicates_fail_closed(self):
        for ids in (["missing"], ["memsics", "memsics"], []):
            with self.assertRaises(ValueError):
                metaphysical_sources.validate_selection({"version": 1, "mechanisms": ids}, LIBRARY)

    def test_name_only_cannot_acquire_invented_effect(self):
        bad = copy.deepcopy(LIBRARY)
        bad["mechanisms"]["t_shift"]["established"] = ["Arbitrary time travel"]
        with self.assertRaises(ValueError):
            metaphysical_sources.validate_library(bad)

    def test_provenance_required(self):
        bad = copy.deepcopy(LIBRARY)
        bad["source"].pop("blob_sha")
        with self.assertRaises(ValueError):
            metaphysical_sources.validate_library(bad)

if __name__ == "__main__":
    unittest.main()

import copy
import json
import unittest
from pathlib import Path
from age_runtime.mythos import metaphysical_sources, mythos

LIBRARY = json.loads((Path(__file__).resolve().parents[1] / "narrative/frameworks/mythos/fear-metaphysical-sources.json").read_text(encoding="utf-8"))

class MetaphysicalSourcesTests(unittest.TestCase):
    def test_boothbay_runtime_binding(self):
        story, rules = mythos.load("boothbay-expanded")
        self.assertEqual(rules["metaphysical_sources"]["mechanisms"], ["q_shift", "boothbay_q_shift", "memsics"])
        self.assertEqual(set(story["metaphysical_context"]["mechanisms"]), {"q_shift", "boothbay_q_shift", "memsics"})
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
        library = copy.deepcopy(LIBRARY)
        library["mechanisms"]["reserved"] = {"label": "Reserved", "authority": "name-only", "section": "Test fixture"}
        with self.assertRaises(ValueError):
            metaphysical_sources.validate_selection({"version": 1, "mechanisms": ["reserved"]}, library)

    def test_g_star_is_documented_composite(self):
        packet = metaphysical_sources.projection({"version": 1, "mechanisms": ["g_star_shift"]}, LIBRARY)
        entry = packet["mechanisms"]["g_star_shift"]
        self.assertEqual(entry["authority"], "documented-premise")
        self.assertIn("GL, GQ, GT and GTQL", entry["established"][1])
        self.assertEqual(entry["source"], LIBRARY["mechanisms"]["g_shift"]["source"])

    def test_invalid_reference_or_duplicates_fail_closed(self):
        for ids in (["missing"], ["memsics", "memsics"], []):
            with self.assertRaises(ValueError):
                metaphysical_sources.validate_selection({"version": 1, "mechanisms": ids}, LIBRARY)

    def test_name_only_cannot_acquire_invented_effect(self):
        bad = copy.deepcopy(LIBRARY)
        bad["mechanisms"]["reserved"] = {"label": "Reserved", "authority": "name-only", "section": "Test fixture", "established": ["Arbitrary time travel"]}
        with self.assertRaises(ValueError):
            metaphysical_sources.validate_library(bad)

    def test_general_shift_does_not_import_boothbay(self):
        packet = metaphysical_sources.projection({"version": 1, "mechanisms": ["q_shift", "t_shift", "g_shift", "l_shift", "g_star_shift"]}, LIBRARY)
        for entry in packet["mechanisms"].values():
            self.assertEqual(entry["source"]["repository"], "robert-kurcina/vault-sh44ser")
            self.assertNotIn("Boothbay", str(entry))
        self.assertNotIn("boothbay_q_shift", packet["mechanisms"])

    def test_invalid_entry_source(self):
        bad = copy.deepcopy(LIBRARY)
        bad["mechanisms"]["q_shift"]["source"]["blob_sha"] = "unpinned"
        with self.assertRaises(ValueError):
            metaphysical_sources.validate_library(bad)

    def test_provenance_required(self):
        bad = copy.deepcopy(LIBRARY)
        bad["source"].pop("blob_sha")
        with self.assertRaises(ValueError):
            metaphysical_sources.validate_library(bad)

if __name__ == "__main__":
    unittest.main()

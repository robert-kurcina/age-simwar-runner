"""Synthetic qualification for pinned broad setting discovery (N98)."""
from pathlib import Path
import subprocess
import tempfile
import unittest

from age_runtime.core.setting_intelligence import discover, find, inspect


class SettingIntelligenceTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.roots = {}
        self.revisions = {}
        for owner in ("sh44ser", "sarnalen"):
            root = Path(self.temp.name) / owner
            root.mkdir()
            def git(*args):
                return subprocess.check_output(
                    ["git", "-C", str(root), *args], text=True).strip()
            git("init", "-q")
            git("config", "user.name", "Fixture")
            git("config", "user.email", "fixture@example.invalid")
            (root / "Cultures").mkdir()
            (root / "Cultures" / "Social_Laws.md").write_text(
                "# Social Laws\nCanonical claim A.\n## Duties\nDuty one.\n"
                "## Duties\nDuty two.\n```md\n# Not a heading\n```\n", encoding="utf-8")
            (root / "README.md").write_text("# Index\nDirectory only.\n")
            (root / "shortcut.md").symlink_to("README.md")
            git("add", ".")
            git("commit", "-qm", "synthetic canon")
            self.roots[owner] = root
            self.revisions[owner] = git("rev-parse", "HEAD")

    def test_discover_and_find_remain_descriptive(self):
        catalog = discover(self.roots, self.revisions)
        self.assertEqual(catalog, discover(self.roots, self.revisions))
        self.assertEqual(len(catalog["documents"]), 4)
        self.assertFalse(any(d["path"] == "shortcut.md" for d in catalog["documents"]))
        result = find(catalog, "social laws")
        self.assertEqual(result["matching_paths"], 2)
        self.assertEqual(result["search_scope"], "paths-and-title-hints-only")
        self.assertEqual(find(catalog, "unknown")["documents"], [])

    def test_inspection_requires_exact_pinned_source(self):
        catalog = discover(self.roots, self.revisions)
        document = find(catalog, "social laws", limit=1)["documents"][0]
        result = inspect(self.roots, document)
        self.assertIn("Canonical claim A.", result["text"])
        self.assertNotIn("Not a heading", result["headings"])
        self.assertEqual(result["status"], "source-inspected-not-reviewed")
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            inspect(self.roots, document, heading="Duties")
        selected = inspect(self.roots, document, heading="Social Laws", max_chars=20)
        self.assertTrue(selected["truncated"])
        self.assertEqual(selected["text"], "# Social Laws\nCanoni")

    def test_unpinned_or_changed_source_is_rejected(self):
        catalog = discover(self.roots, self.revisions)
        document = find(catalog, "social laws", limit=1)["documents"][0]
        root = self.roots[document["owner"]]
        (root / "Cultures" / "Social_Laws.md").write_text("changed working tree")
        self.assertIn("Canonical claim A.", inspect(self.roots, document)["text"])
        with self.assertRaises(ValueError):
            discover(self.roots, {document["owner"]: "HEAD"})
        with self.assertRaises(ValueError):
            discover(self.roots, {"unknown": document["revision"]})
        with self.assertRaises(ValueError):
            inspect(self.roots, {**document, "path": "../outside.md"})
        with self.assertRaises(ValueError):
            find(catalog, "laws", limit=0)


if __name__ == "__main__":
    unittest.main()

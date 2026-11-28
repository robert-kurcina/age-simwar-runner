"""Synthetic qualification for pinned broad setting discovery (N98)."""
import base64
import hashlib
import json
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import subprocess
import tempfile
import unittest

from age_runtime.core.setting_intelligence import discover, find, inspect, search_content, cross_references, main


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

    def test_body_search_and_explicit_coverage(self):
        catalog = discover(self.roots, self.revisions)
        self.assertEqual(find(catalog, "Canonical claim")["documents"], [])
        found = search_content(self.roots, catalog, "Canonical claim")
        self.assertEqual(found["matching_documents"], 2)
        self.assertEqual(found["results"][0]["heading_hint"], "Social Laws")
        self.assertEqual(found["results"][0]["line"], 2)
        self.assertEqual(found["results"][0]["excerpt"], "Canonical claim A.")
        self.assertEqual(search_content(self.roots, catalog, "heading")["matching_documents"], 0)
        limited = search_content(self.roots, catalog, "canonical", max_documents=1)
        self.assertTrue(limited["document_budget_exhausted"])
        self.assertEqual(limited["scanned_documents"], 1)
        doc = find(catalog, "social laws", limit=1)["documents"][0]
        with self.assertRaisesRegex(ValueError, "regular Markdown blob"):
            inspect(self.roots, {**doc, "path": "shortcut.md"})

    def test_cli_search_uses_explicit_pins_and_prefix(self):
        root = Path(self.temp.name)
        owners = root / "owners.json"
        revisions = root / "revisions.json"
        owners.write_text(json.dumps({k: str(v) for k, v in self.roots.items()}))
        revisions.write_text(json.dumps(self.revisions))
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(main([str(owners), str(revisions), "--prefix", "Cultures",
                                   "search", "Canonical claim"]), 0)
        result = json.loads(output.getvalue())
        self.assertEqual(result["matching_documents"], 2)
        self.assertEqual(result["scanned_documents"], 2)
        self.assertTrue(all("prefix-filtered" in v for v in result["coverage"].values()))

    def test_connector_content_and_cross_references(self):
        rev = "a" * 40
        def record(path, text):
            raw = text.encode()
            return {"revision": rev, "path": path,
                    "blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\\0" + raw).hexdigest(),
                    "content_base64": base64.b64encode(raw).decode()}
        owners = {"vault": {"kind": "connector-export-v1", "files": [
            record("Lore/A.md", "# A\n[history](../History/B.md)\n`Missing.md`\n[[Twin]]\n"),
            record("History/B.md", "# B\nRare capability\n[[Lore/A.md]]\n`C.md`\n"),
            record("History/C.md", "# C\nMore detail\n"),
            record("One/Twin.md", "# Twin\n"),
            record("Two/Twin.md", "# Twin\n")]}}
        catalog = discover(owners, {"vault": rev})
        self.assertEqual(catalog["coverage"], {"vault": "exported-files-only"})
        match = search_content(owners, catalog, "rare capability")["results"][0]
        self.assertEqual(match["document"]["path"], "History/B.md")
        self.assertEqual(inspect(owners, match["document"])["text"].splitlines()[1], "Rare capability")
        seed = next(d for d in catalog["documents"] if d["path"] == "Lore/A.md")
        result = cross_references(owners, catalog, [seed], max_depth=1, max_chars=4)
        self.assertEqual([d["document"]["path"] for d in result["documents"]], ["Lore/A.md", "History/B.md"])
        self.assertTrue(result["documents"][0]["truncated"])
        self.assertEqual({r["status"] for r in result["references"]},
                         {"resolved", "unresolved", "ambiguous", "depth-limit"})
        capped = cross_references(owners, catalog, [seed], max_documents=1)
        self.assertIn("document-limit", {r["status"] for r in capped["references"]})
        owners["vault"]["files"][0]["blob_sha"] = "0" * 40
        with self.assertRaisesRegex(ValueError, "blob mismatch"):
            inspect(owners, seed)


if __name__ == "__main__":
    unittest.main()

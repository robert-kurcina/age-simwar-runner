"""Synthetic evidence coverage tests; no private setting sources."""
import base64
import copy
import hashlib
import unittest

from age_runtime.core.configuration_evidence import review_configuration
from strategic.runtime.runner import digest


class ConfigurationEvidenceTest(unittest.TestCase):
    def setUp(self):
        raw = b"# History\n## Reception\nA reception district existed.\n"
        rev = "a" * 40
        self.owners = {"vault": {"kind": "connector-export-v1", "files": [{
            "revision": rev, "path": "History.md",
            "blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
            "content_base64": base64.b64encode(raw).decode()}]}}
        self.config = {"location": "Reception district", "characters": [{"name": "Example"}]}
        self.requirements = {"version": 1, "configuration_digest": digest(self.config),
                             "effective_date": "2044-11-01", "targets": [
            {"path": "/location", "domain": "history", "classification": "canonical"},
            {"path": "/characters/0/name", "domain": "character", "classification": "authored"}]}
        self.ref = {"owner": "vault", "revision": rev, "path": "History.md",
                    "heading": "Reception", "reviewed_for": "2044-11-01",
                    "classification": "canonical"}
        self.claims = {"version": 1, "requirements_digest": digest(self.requirements), "claims": [
            {"path": "/location", "domain": "history", "classification": "canonical",
             "rationale": "District exists at the selected date; review required.",
             "evidence": [self.ref]},
            {"path": "/characters/0/name", "domain": "character", "classification": "authored",
             "rationale": "New scenario character; native naming remains to be reviewed.",
             "evidence": []}]}

    def review(self):
        return review_configuration(self.config, self.requirements, self.claims, self.owners)

    def test_bound_report_is_deterministic_and_unapproved(self):
        before = copy.deepcopy((self.config, self.requirements, self.claims, self.owners))
        report = self.review()
        self.assertEqual(report, self.review())
        self.assertEqual(report["status"], "evidence-bound-unreviewed")
        self.assertEqual(report["semantic_review"], "pending")
        self.assertEqual(report["native_validation"], "not-performed")
        self.assertFalse(report["registered"])
        location = next(row for row in report["bindings"] if row["path"] == "/location")
        self.assertEqual(location["value_digest"], digest(self.config["location"]))
        self.assertEqual(len(location["evidence"][0]["section_sha256"]), 64)
        self.assertNotIn("A reception district existed.", str(report))
        self.assertEqual(before, (self.config, self.requirements, self.claims, self.owners))

    def test_missing_and_unresolved_block(self):
        self.claims["claims"].pop()
        self.assertEqual(self.review()["missing"], [{"path": "/characters/0/name", "domain": "character"}])
        self.claims["claims"][0].update(classification="unresolved", evidence=[])
        report = self.review()
        self.assertEqual(report["status"], "blocked")
        self.assertEqual(report["unresolved"], [{"path": "/location", "domain": "history"}])

    def test_cannot_reclassify_or_omit_required_evidence(self):
        claim = self.claims["claims"][0]
        claim["classification"] = "authored"
        with self.assertRaisesRegex(ValueError, "classification"):
            self.review()
        claim.update(classification="canonical", evidence=[])
        with self.assertRaisesRegex(ValueError, "requires evidence"):
            self.review()

    def test_changed_config_or_requirements_fail(self):
        self.config["location"] = "Different place"
        with self.assertRaisesRegex(ValueError, "configuration digest"):
            self.review()
        self.config["location"] = "Reception district"
        self.requirements["targets"].pop()
        with self.assertRaisesRegex(ValueError, "requirements digest"):
            self.review()

    def test_bad_evidence_rejected(self):
        for key, value in (("heading", "Missing"), ("reviewed_for", "2045-01-01"),
                           ("revision", "HEAD"), ("owner", "unapproved"),
                           ("classification", "historical")):
            with self.subTest(key=key):
                self.claims["claims"][0]["evidence"] = [{**self.ref, key: value}]
                with self.assertRaises(ValueError):
                    self.review()
        self.claims["claims"][0]["evidence"] = [self.ref]
        self.owners["vault"]["files"][0]["blob_sha"] = "0" * 40
        with self.assertRaisesRegex(ValueError, "blob mismatch"):
            self.review()

    def test_invalid_pointer_and_duplicates(self):
        for path in ("/characters/01/name", "/characters/1/name", "/location/other", "/~2"):
            with self.subTest(path=path):
                self.requirements["targets"][0]["path"] = path
                self.claims["requirements_digest"] = digest(self.requirements)
                with self.assertRaises(ValueError):
                    self.review()
        self.requirements["targets"][0]["path"] = "/location"
        self.requirements["targets"].append(copy.deepcopy(self.requirements["targets"][0]))
        self.claims["requirements_digest"] = digest(self.requirements)
        with self.assertRaisesRegex(ValueError, "duplicate review target"):
            self.review()


if __name__ == "__main__":
    unittest.main()

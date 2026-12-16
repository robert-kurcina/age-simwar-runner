"""Composition fixtures: structural controls, not actual trajectory proof."""
import copy
import unittest

from age_runtime.mythos import pattern_validation


def stage(name, seconds):
    return {"name": name, "source": "Reviewed fictional source", "seconds": seconds}


def fixture():
    rules = {"locations": ["Plant"], "npcs": {"operator": {}, "official": {}},
             "actions": [{"id": "warn", "requires_flags": ["overheat"], "grant": ["order"]},
                         {"id": "confide", "grant": ["confidence"]},
                         {"id": "delay", "requires_flags": ["received"], "grant": ["deferred"]},
                         {"id": "warn_party", "grant": ["warned"]}],
             "events": [{"id": "heat", "at": "1927-10-13T08:00:00", "grant": ["overheat", "route_hazard"]},
                        {"id": "lead", "at": "1927-10-13T08:01:00", "grant": ["lead"]}],
             "event_clocks": {}}
    catastrophe = {"id": "plant", "hazard": "overheat", "agreement": "order",
                   "effective": "shutdown", "disaster": "failure", "additional_losses": [],
                   "precaution": stage("Shutdown", 60),
                   "failure": dict(stage("Failure", 300), location="Plant", observation="The pump fails.")}
    rescue = {"id": "search", "trigger": "lead", "received": "received",
              "deferred": "deferred", "dispatched": "dispatched", "hazard": "route_hazard",
              "warning_received": "warned", "complication": "stranded",
              "safe_return": "returned", "recovered": "rescued"}
    for key, seconds in (("report", 10), ("dispatch", 60), ("exposure", 30),
                         ("return", 90), ("rescue", 120)):
        rescue[key] = stage(key, seconds)
    betrayal = {"id": "note", "confidence": "confidence", "breached": "breach",
                "restrained": None, "confidant": "operator", "recipient": "official",
                "terms": "Do not identify the witness.", "motive": "Secure support.",
                "scope": "Witness identity only.", "transmission": stage("Referral", 60)}
    return rules, [{"kind": k, "binding": b} for k, b in
                   (("catastrophe", catastrophe), ("rescue", rescue), ("betrayal", betrayal))]


class PatternCompositionTests(unittest.TestCase):
    def test_composition_and_no_mutation(self):
        rules, patterns = fixture()
        before = copy.deepcopy(rules)
        clocks = pattern_validation.compose(rules, patterns)
        self.assertEqual(len(clocks), 8)
        self.assertEqual(rules, before)
        # An explicit generated output can feed a different pattern.
        patterns[2]["binding"]["confidence"] = "failure"
        self.assertEqual(pattern_validation.compose(rules, patterns)["note_breach"]["requires_flags"],
                         ["failure"])

    def test_missing_and_cyclic_producers(self):
        rules, patterns = fixture()
        rules["actions"][0]["requires_flags"] = ["unknown"]
        with self.assertRaisesRegex(ValueError, "producer"):
            pattern_validation.compose(rules, patterns)
        rules, patterns = fixture()
        rules["actions"][0]["requires_flags"] = ["shutdown"]
        with self.assertRaisesRegex(ValueError, "producer"):
            pattern_validation.compose(rules, patterns)

    def test_duplicate_and_conflicting_output(self):
        rules, patterns = fixture()
        with self.assertRaisesRegex(ValueError, "duplicate"):
            pattern_validation.compose(rules, patterns + [patterns[0]])
        rules["actions"].append({"id": "fake_failure", "grant": ["failure"]})
        with self.assertRaisesRegex(ValueError, "conflicting"):
            pattern_validation.compose(rules, patterns)

    def test_late_route_and_duplicate_rescue(self):
        rules, patterns = fixture()
        rules["events"][0]["at"] = "1927-10-13T08:02:00"
        with self.assertRaisesRegex(ValueError, "after trigger"):
            pattern_validation.compose(rules, patterns)
        rules, patterns = fixture()
        rules["actions"].append({"id": "late_route", "grant": ["route_hazard"]})
        with self.assertRaisesRegex(ValueError, "dated producers"):
            pattern_validation.compose(rules, patterns)
        rules, patterns = fixture()
        rules["actions"].append({"id": "assist", "requires_flags": ["stranded"],
                                 "excludes_flags": ["rescued"], "grant": ["rescued"]})
        self.assertEqual(len(pattern_validation.compose(rules, patterns)), 8)
        rules["actions"][-1]["requires_flags"] = []
        with self.assertRaisesRegex(ValueError, "conflicting"):
            pattern_validation.compose(rules, patterns)

    def test_unproved_mutual_exclusion(self):
        rules, patterns = fixture()
        patterns[2]["binding"]["restrained"] = "failure"
        # Existing competing clock mutually excludes breach.
        rules["event_clocks"]["competing"] = dict(
            name="Alternate", source="Reviewed", segments=1, interval_seconds=60,
            requires_flags=["confidence"], excludes_flags=["breach"], grant=["alternative"])
        patterns[2]["binding"]["restrained"] = "alternative"
        with self.assertRaisesRegex(ValueError, "mutually exclusive"):
            pattern_validation.compose(rules, patterns)

    def test_realized_cause_can_supply_search_hazard_and_trigger(self):
        rules, patterns = fixture()
        rules["events"][0]["grant"] = ["overheat"]
        rules["events"].pop()
        patterns[0]["binding"]["additional_losses"] = ["route_hazard", "lead"]
        clocks = pattern_validation.compose(rules, patterns)
        self.assertIn("route_hazard", clocks["plant_failure"]["grant"])
        self.assertIn("lead", clocks["plant_failure"]["grant"])
        # An independent report without the route condition is not a proof.
        rules["actions"].append({"id": "unbound_report", "grant": ["lead"]})
        with self.assertRaises(ValueError):
            pattern_validation.compose(rules, patterns)

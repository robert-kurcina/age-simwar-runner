"""Distribution-safe indirect agency regression; no historical canon."""
import json
from pathlib import Path
import tempfile
import unittest

from strategic.runtime import private_play as play
from strategic.runtime.draft_rehearsal import start_rehearsal
from strategic.runtime.runner import digest


class IndirectAgencyTests(unittest.TestCase):
    def opening(self, root):
        s = json.loads((Path(__file__).resolve().parents[2] /
                        "strategic/scenarios/quarterly-matrix-synthetic.json").read_text())
        for key, value in {"regional_presence_a": 5, "institutional_pressure_a": 2,
                           "policy_accommodation": 0}.items():
            s["initial"][key] = value
            s["matrix_properties"][key] = {"minimum": 0, "maximum": 10}
        for actor in ("patron_a", "institution_a"):
            s["actors"][actor]["visible_keys"] += ["regional_presence_a",
                                                    "institutional_pressure_a"]
        s["actors"]["institution_a"]["visible_keys"].append("policy_accommodation")
        s["action_catalog"]["patron_a_cohesion"]["description"] = "Influence affiliated believers"
        s["matrix_effects"]["patron_a_cohesion"] = {"institutional_pressure_a": 2}
        s["action_catalog"]["institution_a_cohesion"]["description"] = "Independently accommodate pressure"
        s["matrix_effects"]["institution_a_cohesion"] = {"policy_accommodation": 2}
        s["matrix_effects"]["institution_a_routes"] = {"institutional_pressure_a": -1}
        s["matrix_requirements"] = {
            "patron_a_cohesion": {"regional_presence_a": {"comparison": "at_least", "threshold": 3}},
            "institution_a_cohesion": {"institutional_pressure_a": {"comparison": "at_least", "threshold": 4}}}
        (root / "spec.json").write_text(json.dumps({"version": 1,
            "effective_date": "-1524-01-01", "scenario": s, "initial_refs": {}}))
        inventory = root / "inventory.json"
        inventory.write_text(json.dumps({"version": 1, "id": "indirect-test", "title": "Indirect agency",
            "groups": [{"id": "opening", "title": "Opening", "status": "provisional",
                        "scenarios": [{"id": s["id"], "title": "Synthetic matrix",
                            "status": "draft-unreviewed", "spec": "spec.json",
                            "player_factions": ["patron_a"]}]}]}))
        return start_rehearsal(inventory, s["id"], "patron_a")

    def resolve(self, session, institutional_action=None):
        responses = {}
        for actor in play.pending_factions(session):
            packet = play.model_inference(session, actor)
            responses[actor] = {"packet_id": packet["packet_id"],
                                "action": institutional_action if actor == "institution_a" else None}
        return play.resolve_turn(session, digest(session), responses)

    def test_pressure_is_not_policy_or_authority(self):
        with tempfile.TemporaryDirectory() as tmp:
            opening = self.opening(Path(tmp))
            before = play.model_inference(opening, "institution_a")
            self.assertNotIn("patron_a_free", before["observation"]["reports"])
            staged = play.update(opening, request="patron_a_cohesion")
            self.assertEqual(play.model_inference(staged, "institution_a"), before)
            pressure = self.resolve(staged)
            values = pressure["state"]["values"]
            self.assertEqual(values["institutional_pressure_a"], 4)
            self.assertEqual(values["policy_accommodation"], 0)
            self.assertEqual(values["institution_a_stock"], 13)
            accommodate = self.resolve(pressure, "institution_a_cohesion")
            resist = self.resolve(pressure, "institution_a_routes")
            self.assertEqual(accommodate["state"]["values"]["policy_accommodation"], 2)
            self.assertEqual(resist["state"]["values"]["policy_accommodation"], 0)
            self.assertEqual(resist["state"]["values"]["institutional_pressure_a"], 3)
            self.assertEqual(accommodate["state"]["values"]["institution_a_stock"],
                             resist["state"]["values"]["institution_a_stock"])
            self.assertEqual(play.verify(accommodate), accommodate)
            self.assertEqual(play.verify(resist), resist)
            with self.assertRaises(ValueError):
                play.update(opening, request="institution_a_cohesion")

    def test_new_pressure_does_not_retroactively_enable_policy(self):
        with tempfile.TemporaryDirectory() as tmp:
            opening = self.opening(Path(tmp))
            staged = play.update(opening, request="patron_a_cohesion")
            resolved = self.resolve(staged, "institution_a_cohesion")
            self.assertEqual(resolved["state"]["values"]["institutional_pressure_a"], 4)
            self.assertEqual(resolved["state"]["values"]["policy_accommodation"], 0)
            self.assertEqual(resolved["state"]["values"]["institution_a_stock"], 13)

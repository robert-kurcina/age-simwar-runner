"""Bounded Magick support is not current availability or generic execution."""
import copy
import unittest
from unittest.mock import patch

from age_runtime.mythos import mythos

SID = "seal-beneath-city-dxd-qualification"
LAMP = "inc:radiance_lamp"


class CapabilityBookProjectionTests(unittest.TestCase):
    def book(self, state):
        before = copy.deepcopy(state)
        book = mythos.view(state)["capability_book"]
        self.assertEqual(mythos.gm_context(state)["player_surface"]["capability_book"], book)
        self.assertEqual(state, before)
        return book

    def check_spell(self, book, name, available):
        entry = next(e for e in book["entries"] if e["kind"] == "spell" and e["name"] == name)
        self.assertTrue(entry["execution_supported"])
        self.assertEqual(entry["execution_scope"], "bounded_profile")
        self.assertEqual(entry["availability"], "available" if available else "not currently available")

    def test_float_support_clearance_mana_and_landing(self):
        state = mythos.initial(SID, 43)
        book = self.book(state)
        self.check_spell(book, "Float", False)
        self.check_spell(book, "Identify", False)
        self.assertEqual(book["local_magic_actions"], [])
        self.assertNotIn("gallery_crossing", str(book))
        for entry in book["entries"]:
            if entry["kind"] == "spell" and entry["name"] not in ("Float", "Identify"):
                self.assertFalse(entry["execution_supported"])
                self.assertEqual(entry["execution_scope"], "not_advertised")
                self.assertEqual(entry["availability"], "not evaluated")
        state = mythos.step(state, "move:Chamber")
        self.check_spell(self.book(state), "Float", False)
        state = mythos.step(state, "survey_gallery_crossing")
        book = self.book(state)
        self.check_spell(book, "Float", True)
        self.assertIn({"kind": "float_crossing", "route": "gallery_crossing", "destination": "Gallery"},
                      book["local_magic_actions"])
        # Negative projection fixture only, never persisted as gameplay.
        depleted = copy.deepcopy(state)
        depleted["dxd"]["magic"]["living"]["current"] = 0
        book = self.book(depleted)
        self.check_spell(book, "Float", False)
        self.assertNotIn("gallery_crossing", str(book))
        state = mythos.narrative_step(state, {"kind": "float_crossing", "route": "gallery_crossing"})
        self.assertEqual(state["location"], "Gallery")
        self.check_spell(self.book(state), "Float", False)
        mythos.verify(state)

    def test_identify_support_custody_privacy_and_completion(self):
        state = mythos.initial(SID, 43)
        self.assertNotIn(LAMP, str(self.book(state)))
        state = mythos.step(state, "hear_custodian")
        state = mythos.step(state, "seek_custodian_access", {
            "action": "seek_custodian_access", "dice": {"favor": 0, "drama": 0}})
        state = mythos.step(state, "examine_recess")
        self.check_spell(self.book(state), "Identify", False)
        def transfer(current, source, destination):
            return mythos.establish_step(current, {"transfers": [{
                "id": LAMP, "from": source, "to": destination,
                "pc_authorization": "Accept or return examination loan",
                "npc_consent": "Permit temporary custody",
                "basis": "Reviewed examination permission"}]})
        state = transfer(state, "custodian", "pc")
        book = self.book(state)
        self.check_spell(book, "Identify", True)
        self.assertIn({"kind": "identify_magic", "object": LAMP}, book["local_magic_actions"])
        self.assertEqual(mythos.view(state)["magical_identifications"], [])
        self.assertNotIn("charges", book["held_magic_items"][0])
        self.assertNotIn("imbuements", book["held_magic_items"][0])
        depleted = copy.deepcopy(state)
        depleted["dxd"]["magic"]["living"]["current"] = 0
        self.check_spell(self.book(depleted), "Identify", False)
        state = transfer(state, "pc", "custodian")
        self.check_spell(self.book(state), "Identify", False)
        state = transfer(state, "custodian", "pc")
        self.check_spell(self.book(state), "Identify", True)
        state = mythos.narrative_step(state, {"kind": "identify_magic", "object": LAMP})
        self.check_spell(self.book(state), "Identify", False)
        self.assertEqual(mythos.view(state)["magical_identifications"][0]["facts"]["charges"], 1)
        state = transfer(state, "pc", "custodian")
        self.check_spell(self.book(state), "Identify", False)
        self.assertEqual(state["dxd"]["magic"]["items"][LAMP]["owner"], "custodian")
        self.assertEqual(state["dxd"]["magic"]["items"][LAMP]["charges"], 1)
        mythos.verify(state)

    def test_support_does_not_follow_unconfigured_adapter_or_unowned_spell(self):
        story, rules = mythos.load(SID)
        rules.pop("native_float")
        rules.pop("native_identify")
        rules.pop("native_items")
        with patch.object(mythos, "load", side_effect=lambda sid: (copy.deepcopy(story), copy.deepcopy(rules))):
            state = mythos.initial(SID, 43)
            for entry in self.book(state)["entries"]:
                if entry["kind"] == "spell":
                    self.assertFalse(entry["execution_supported"])
                    self.assertEqual(entry["execution_scope"], "not_advertised")
        state = mythos.initial(SID, 43)
        state = mythos.step(state, "survey_gallery_crossing")
        # Negative projection fixture only: no acquired Float, despite clear route.
        spells = state["character_profiles"]["pc"]["utilities"]["spells"]
        spells[:] = [s for s in spells if s["name"] != "Float"]
        book = self.book(state)
        self.assertNotIn("Float", [e["name"] for e in book["entries"]])
        self.assertFalse(any(a["kind"] == "float_crossing" for a in book["local_magic_actions"]))

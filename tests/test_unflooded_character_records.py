"""Authored roster arithmetic and executable profile binding, not a new chargen system."""
import json
from pathlib import Path
import unittest

from age_runtime.core import dxd, dxd_progression
from age_runtime.mythos import mythos

SID = "the-unflooded-dxd-trial"
ROOT = Path(__file__).resolve().parents[1]
RECORDS = ROOT / "narrative/campaigns/mythos/the-unflooded-character-records.json"
CAREERS = {
    "Academic": ["Read Reasoning Lore Investigate Language History Maths Science Teach", "Office Politics Suss §Letters §Academics", "Connections Leadership Medic Wares", "Engineer Design Sophistry"],
    "Artisan": ["Craft Design Labor Wares Maths Engineer Reasoning Barter Office", "Teach Domus Science Service §Academics", "Leadership Connections Read Navigation", "Politics Medic Persuade"],
    "Bureaucrat": ["Office Read History Suss Reasoning Language Politics Investigate Maths", "§Governance Persuade Connections Leadership Manners", "Lore Discipline Teach Service", "Mercantile Design §Letters"],
    "Service": ["Banter Barter Domus Labor Office Service Suss Wares Navigation", "Connections Gossip Persuade Read Reasoning", "Leadership Lore Teach Medic", "Politics §Commerce §Letters"],
}
PROFESSIONS = {
    "Hotelkeeper": ["Domus", "Service"], "Mechanic": ["Engineer", "Craft"],
    "Physician": ["Medic", "Science"], "Administrator": ["Office", "Leadership"],
    "Clerk": ["Office", "Read"], "Electrician": ["Engineer", "Craft"],
}


def career(rec):
    result = dict(zip(("ladder", "A", "B", "C"),
                      [v.split() for v in CAREERS[rec["trade"]]]))
    result["ladder"] = list(set(result["ladder"] + PROFESSIONS[rec["profession"]]))
    return result


def qualified_rank(skills, rec):
    return max(i for i in range(11)
               if dxd_progression.qualification(skills, career(rec), i)["qualified"])


class UnfloodedCharacterRecords(unittest.TestCase):
    def test_major_creation_and_native_binding(self):
        roster = json.loads(RECORDS.read_text())
        _, rules = mythos.load(SID)
        s = mythos.initial(SID, 42)
        self.assertEqual(set(roster["major"]), set(s["npcs"]))
        for key, rec in roster["major"].items():
            with self.subTest(key=key):
                attrs = rec["attributes"]
                self.assertEqual(sorted(attrs["array_assignment"].values()),
                                 [6, 7, 7, 8, 9, 9, 10, 10, 10])
                self.assertEqual(sorted(attrs["major_adjustments"].values()),
                                 [-2, -2, -2, 0, 0, 0, 2, 2, 2])
                for a, raw in attrs["raw"].items():
                    self.assertEqual(raw, attrs["array_assignment"][a] +
                                     attrs["major_adjustments"][a])
                self.assertEqual(rules["dxd"]["body_profiles"][key]["attribute_rolls"], attrs["raw"])
                self.assertEqual(rules["dxd"]["npc_attributes"][key], attrs["effective"])
                self.assertEqual(s["npcs"][key]["skills"], rec["skills"])
                self.assertEqual(set(rec["skill_sources"]), set(rec["skills"]))
                self.assertEqual(s["npcs"][key]["dxd_traits"][rec["age_disability"]["trait"]], 1)
                self.assertEqual(sum(rec["virtuosities"].values()), rec["age"] // 25)
                self.assertEqual(qualified_rank(rec["skills"], rec), rec["professional_rank"])
                budget = rec["creation_budget"]
                self.assertEqual(budget["age_skillpoints"], min(40, 24 + (rec["age"] - 24) // 4))
                self.assertEqual(budget["spent"] + budget["unspent"], budget["age_skillpoints"])
                self.assertEqual(budget["spent"], sum(p["cost"] for p in budget["purchases"]))
                current = {}
                base_dm = max(dxd.attribute_dm(attrs["effective"][a]) for a in ("INT", "KNO"))
                for k, grant in rec["grant_audit"].items():
                    self.assertEqual(grant["combined"], max(v["level"] for v in grant["sources"]) +
                                     len(grant["sources"]) - 1)
                    self.assertEqual(grant["conservative_limit"], max(1, base_dm +
                                     max(v["source_base"] for v in grant["sources"])))
                    current[k] = min(grant["combined"], grant["conservative_limit"])
                    self.assertEqual(current[k], grant["granted"])
                relevant = set().union(*map(set, career(rec).values()))
                for p in budget["purchases"]:
                    k = p["skill"]
                    self.assertEqual(p["prior"], current.get(k, 0))
                    self.assertEqual(p["level"], p["prior"] + 1)
                    rank = qualified_rank(current, rec)
                    self.assertEqual(p["rank_before"], rank)
                    limit = max(1, p["source_base"] + base_dm + (rank // 3 if k in relevant else 0))
                    self.assertEqual(p["soft_limit"], limit)
                    delta = p["level"] - limit
                    factor = 1 if delta < 0 else (2, 3, 5, 10)[delta]
                    self.assertEqual(p["cost"], p["IM"] * factor)
                    current[k] = p["level"]
                self.assertEqual(current, rec["skills"])
        self.assertEqual(rules["dxd"]["body_profiles"]["arthur"]["bodypoint_adjustment"], -1)
        self.assertEqual(rules["dxd"]["body_profiles"]["arthur"]["mov_adjustment"], -1)
        mythos.verify(s)

    def test_minor_reference_roster_is_not_native_registration(self):
        roster = json.loads(RECORDS.read_text())
        self.assertEqual(len(roster["minor"]), 22)
        ids = {r["id"] for r in roster["minor"]}
        self.assertEqual(len(ids), 22)
        self.assertFalse(ids & set(mythos.initial(SID, 42)["npcs"]))
        for rec in roster["minor"]:
            self.assertEqual(len(rec["raw_attributes"]), 9)
            self.assertTrue(all(5 <= v <= 9 for v in rec["raw_attributes"].values()))
            self.assertTrue(rec["skills"])

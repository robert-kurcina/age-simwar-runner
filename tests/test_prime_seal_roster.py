import tempfile
import unittest
from pathlib import Path
from age_runtime.mythos import mythos, prime_sarnalen as seal, prime_library, prime_composition, prime_affordances


class SealRosterTests(unittest.TestCase):
    def test_native_full_roster_and_private_sources(self):
        records=seal.roster_records()+seal.dramatic_records()
        self.assertEqual(len(records),776)
        by_id={c["id"]:c for c in records}
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            lp=root/"seal.sqlite"
            pin=prime_library.build(lp,records)
            self.assertEqual(len(prime_library.read(lp,pin)),len(records))
            for seed in (41,42,63):
                cp=root/f"seal-{seed}.json"
                mythos.start(seal.PROFILE,cp,seed)
                before=cp.read_bytes()
                result=seal.compose_roster(cp)
                self.assertEqual({k:len(v) for k,v in result["cards"].items()},{"companion":115,"guild":115,"examiner":115,"custodian":115,"purchaser":115,"pc":120,"scenario":120})
                for actor,rows in result["instances"].items():
                    self.assertEqual({r["id"] for r in rows},
                                     {b for c in result["cards"][actor] for b in c["bindings"]})
                    if actor!="pc":
                        self.assertEqual(len(rows),6)
                        private=next(r["value"] for r in rows if r["family"]=="story_secret")
                        for c in result["cards"][actor]:
                            for selector in by_id[c["prime"]]["metadata"]["sources"]:
                                if selector["family"]=="story_secret":
                                    self.assertEqual(selector["value"],private)
                self.assertEqual({b for c in result["cards"]["scenario"] for b in c["bindings"]},
                                 prime_affordances.validate_profile(seal.SCENARIO))
                self.assertEqual(cp.read_bytes(),before)

    def test_hard_magick_gate_and_fear_exclusion(self):
        from age_runtime.mythos import prime_pilot
        profile=dict(seal.SCENARIO,capabilities=["ordinary_physical","worked_masonry"])
        for row in seal.dramatic_records():
            card={"id":row["id"],"text":row["text"],"tags":row["metadata"]["tags"],
                  "requires":row["metadata"]["requires"]}
            if ["magick"] in card["requires"]:
                self.assertFalse(prime_affordances.eligible(profile,card))
                self.assertFalse(prime_affordances.eligible(prime_pilot.SCENARIO,card))

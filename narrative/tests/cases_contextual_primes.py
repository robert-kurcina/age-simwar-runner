"""Contextual expression qualification, not behavioral inference."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from age_runtime.mythos import contextual_primes as cp, interaction_primes as ip, mythos


def selection(label):
    return {"source": "trait:" + label, "text": label}


def profile(species, lineage=""):
    return {"intrinsics": {"species": species, "lineage": lineage}}


class ContextualPrimeTests(unittest.TestCase):
    def test_specializations_and_lineage(self):
        self.assertEqual(cp.identity("[Strange 3] > Unsettling"), ("strange", "Unsettling"))
        self.assertEqual(cp.identity("[Strange 3 > Disarming]"), ("strange", "Disarming"))
        self.assertEqual(cp.identity("[Hatred > Social Rank 3+]"), ("hatred", "Social Rank 3+"))
        strange = selection("[Strange > Unsettling]")
        alef = cp.expand(strange, profile("Alef", "Huaczwyk"))
        klenari = cp.expand(strange, profile("Klenari", "Jarmaran"))
        generic = cp.expand(strange, profile("Human"))
        self.assertEqual(len({alef, klenari, generic}), 3)
        self.assertIn("That color!", alef[0][1])
        self.assertEqual(alef[0][0], "observer")
        self.assertEqual(alef[2][0], "owner")
        self.assertEqual(cp.expand(selection("[Strange > Disarming]"), profile("Klenari", "Jarmaran")),
                         cp.SPECIES[("klenari", "disarming")])
        self.assertEqual(cp.expand(selection("[Strange > Disarming]"), profile("Alef", "Huaczwyk")),
                         cp.SPECIES[("alef", "disarming")])
        self.assertIsNone(cp.expand(selection("[Strange]"), profile("Alef", "Huaczwyk")))
        self.assertIsNone(cp.expand(selection("Brawn"), profile("Alef", "Huaczwyk")))
        self.assertIsNone(cp.expand(selection("[Unknown]"), profile("Klenari", "Jarmaran")))
        self.assertEqual(cp.expand(selection("[Strange > Odor]"), profile("Alef", "Huaczwyk")),
                         cp.STRANGE["odor"])

    def test_author_approved_klenari_and_distressing_expressions(self):
        self.assertEqual(cp.VERSION, "interaction-primes-v4")
        disarming = cp.expand(selection("[Strange > Disarming]"), profile("Klenari", "Jarmaran"))
        unsettling = cp.expand(selection("[Strange > Unsettling]"), profile("Klenari", "Jarmaran"))
        self.assertEqual(disarming, (("owner", "I'm not child!"),
                                     ("owner", "You think that is cute! I'll show you cute!"),
                                     ("observer", "You're just a kid!")))
        self.assertEqual(unsettling, (("observer", "Get away from me!"),
                                     ("observer", "You freak!"),
                                     ("observer", "I can't deal with this right now, midget.")))
        self.assertEqual(cp.expand(selection("[Reckless]"), {})[1],
                         ("owner", "To hell with the consequences!"))
        self.assertEqual(cp.expand(selection("[Paranoid]"), {})[1], ("owner", "You set me up!"))

    def test_referents_and_heritage(self):
        rows = cp.expand(selection("[Hatred 2 > Spellbinders]"), {})
        self.assertTrue(all("Spellbinders" in text for _, text in rows))
        self.assertIsNone(cp.expand(selection("[Hatred]"), {}))
        rows = cp.expand(selection("[Drama > Taren]"), {})
        self.assertTrue(all("Taren" in text for _, text in rows))
        heritage = {"source": "background:heritage", "text": "Jarmaran seafarer"}
        self.assertEqual(cp.expand(heritage, profile("Klenari", "Jarmaran")),
                         cp.HERITAGE[("klenari", "jarmaran")])
        self.assertIsNone(cp.expand(heritage, profile("Human", "Jarmaran")))
        self.assertIsNone(cp.expand(dict(heritage, text="Coastal"), profile("Klenari", "Jarmaran")))

    def test_real_native_draws_and_stability(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "checkpoint.json"
            state = mythos.initial("seal-beneath-city-dxd-economic-qualification", 42)
            path.write_text(json.dumps(state))
            before = path.read_bytes()
            seen = set()
            for n in range(48):
                address = dict(seed=63, exchange=f"contextual-{n}", participants=["pc", "companion"])
                old = ip.InteractionPrimes(path, **address, mode="expanded")
                ctx = ip.InteractionPrimes(path, **address, mode="contextual")
                comb = ip.InteractionPrimes(path, **address, mode="contextual-combined")
                v2 = ip.InteractionPrimes(path, **address, mode="combined")
                self.assertEqual(ctx.receipt()["candidate_counts"], old.receipt()["candidate_counts"])
                self.assertEqual(ctx.receipt()["version"], cp.VERSION)
                for a, b in zip(old.receipt()["selections"], ctx.receipt()["selections"]):
                    self.assertEqual({k: a[k] for k in ("actor", "source", "target", "text")},
                                     {k: b[k] for k in ("actor", "source", "target", "text")})
                    if "expression_roles" in b:
                        seen.add(b["source"])
                        self.assertEqual(len(b["expressions"]), len(b["expression_roles"]))
                self.assertEqual(ctx.request()["associations"], comb.request()["associations"])
                self.assertEqual(comb.request()["situational"], v2.request()["situational"])
                self.assertEqual(ctx.request(), ip.InteractionPrimes(path, **address, mode="contextual").request())
                self.assertNotIn("situational", ctx.request())
                self.assertNotIn("source", ctx.request()["associations"][0])
            self.assertTrue({"trait:[Doubt]", "trait:[Solitary]", "trait:[Paranoid]"} <= seen)
            self.assertEqual(path.read_bytes(), before)
            mythos.verify(state)

    def test_synthetic_lineage_binding_not_native_character_design(self):
        # The snapshot is intentionally mocked; do not pretend this is a
        # canonical playable Klenari/Alef sheet or bypass live verification.
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "checkpoint.json"
            state = mythos.initial("seal-beneath-city-dxd-economic-qualification", 42)
            _, rules = mythos.load(state["scenario"])
            state["character_profiles"]["pc"] = profile("Alef", "Huaczwyk")
            state["dxd"]["traits"] = {"[Strange > Unsettling]": 1}
            rules = dict(rules, character_hooks={})
            path.write_text(json.dumps(state))
            revision = mythos.digest(state)
            with patch.object(ip.dramatic_control, "_snapshot", return_value=(state, rules, revision)):
                bound = ip.InteractionPrimes(path, seed=63, exchange="lineage-fixture",
                                             participants=["pc"], mode="contextual")
                row = bound.request()["associations"][0]
                self.assertEqual(row["text"], "[Strange > Unsettling]")
                self.assertEqual(row["expression_roles"], ["observer", "observer", "owner"])
                self.assertIn("That color!", row["expressions"][0])
                self.assertNotIn("source", row)
                self.assertEqual(bound.receipt()["candidate_counts"], {"pc": 1})

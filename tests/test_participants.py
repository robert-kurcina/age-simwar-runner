import copy
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from age_runtime.core.participants import (compile_profile, compile_narrative_institutions,
    validate_narrative_institutions, narrative_institution_projection)

def example():
    return {"version":1,"world":"synthetic","id":"library","kind":"organization",
            "effective_date":"2000-01-01","label":"Library","rules_namespace":"civic",
            "properties":{"resources.credits":{"unit":"credits","value":2,
                "classification":"hypothetical","reason":"Illustrative budget"},
                "motivations.service":{"unit":"text","value":"Keep rooms available",
                "classification":"hypothetical","reason":"Authored goal"},
                "conditions.trust":{"unit":"unspecified","value":None,
                "classification":"unresolved","reason":"No source"}}}

class ParticipantTests(unittest.TestCase):
    def test_determinism_and_no_mutation(self):
        spec = example()
        prior = copy.deepcopy(spec)
        a = compile_profile(spec,{})
        self.assertEqual(a, compile_profile(spec,{}))
        self.assertEqual(spec,prior)
        spec["properties"]["resources.credits"]["value"] = 3
        self.assertNotEqual(a["profile_digest"],compile_profile(spec,{})["profile_digest"])

    def test_reject_unverified_and_unknown(self):
        for classification,value in [("canonical",2),("unresolved",0),("hypothetical",None)]:
            spec = example()
            spec["properties"]["resources.credits"].update(classification=classification,value=value)
            with self.assertRaises(ValueError):
                compile_profile(spec,{})

    def test_dated_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            def git(*args):
                return subprocess.check_output(["git","-C",tmp,*args],stderr=subprocess.DEVNULL).decode().strip()
            git("init")
            git("config","user.email","fixture@example.invalid")
            git("config","user.name","Fixture")
            Path(tmp,"source.json").write_text(json.dumps({"entities":{"library":{"fields":{"credits":{
                "value":4,"classification":"canonical","effective_date":"2000-01-01"}}}}}))
            git("add","source.json")
            git("commit","-m","synthetic source")
            ref={"owner":"fixture","revision":git("rev-parse","HEAD"),"path":"source.json",
                 "entity":"library","field":"credits","effective_date":"2000-01-01","classification":"canonical"}
            spec=example()
            spec["properties"]["resources.credits"]={"unit":"credits","reference":ref}
            result=compile_profile(spec,{"fixture":tmp})
            self.assertEqual(result["profile"]["properties"]["resources.credits"]["value"],4)
            spec["effective_date"]="2001-01-01"
            with self.assertRaises(ValueError):
                compile_profile(spec,{"fixture":tmp})


    def test_narrative_institution_context_scope_and_integrity(self):
        spec = example()
        spec.update(world="fear", rules_namespace="dxd", effective_date="1926-08-28")
        links = {"pc": [{"organization": "library", "role": "reader",
                         "basis": "Reviewed scenario assumption",
                         "known_properties": ["motivations.service"]}],
                 "eleanor": [{"organization": "library", "role": "volunteer",
                              "basis": "Reviewed scenario assumption",
                              "known_properties": ["conditions.trust"]}]}
        context = compile_narrative_institutions({"library": spec}, links, {},
                    world="fear", effective_date=spec["effective_date"])
        validate_narrative_institutions(context, spec["effective_date"], {"pc", "eleanor"})
        before = copy.deepcopy(context)
        private = narrative_institution_projection(context, set())
        self.assertEqual(set(private["affiliations"]), {"pc"})
        row = private["affiliations"]["pc"][0]
        self.assertEqual(set(row["known_properties"]), {"motivations.service"})
        self.assertNotIn("resources.credits", str(private))
        local = narrative_institution_projection(context, {"eleanor"})
        self.assertIsNone(local["affiliations"]["eleanor"][0]["known_properties"]["conditions.trust"]["value"])
        local["affiliations"]["pc"][0]["known_properties"].clear()
        self.assertEqual(context, before)
        with self.assertRaises(ValueError):
            validate_narrative_institutions(context, "1927-01-01")
        with self.assertRaises(ValueError):
            validate_narrative_institutions(context, spec["effective_date"], {"pc"})
        bad = copy.deepcopy(context)
        bad["organizations"]["library"]["profile"]["label"] = "Different institution"
        with self.assertRaisesRegex(ValueError, "binding mismatch"):
            validate_narrative_institutions(bad, spec["effective_date"])
        bad = copy.deepcopy(context)
        bad["affiliations"]["pc"][0]["known_properties"].append("unknown.property")
        with self.assertRaisesRegex(ValueError, "knowledge scope"):
            validate_narrative_institutions(bad, spec["effective_date"])

    def test_narrative_context_initialization_and_private_projection(self):
        from datetime import datetime
        from age_runtime.mythos import mythos, projections
        for sid in ("boothbay", "castine", "ram-island"):
            with self.subTest(sid=sid):
                story, rules = mythos.load(sid)
                date = datetime.fromisoformat(rules["start"]).date().isoformat()
                spec = example()
                spec.update(world="fear", rules_namespace="dxd", effective_date=date)
                links = {"pc": [{"organization": "library", "role": "reader",
                                 "basis": "Synthetic regression assumption",
                                 "known_properties": ["motivations.service"]}]}
                rules["institution_context"] = compile_narrative_institutions(
                    {"library": spec}, links, {}, world="fear", effective_date=date)
                state = mythos._initial(sid, 42, story, rules)
                before = copy.deepcopy(state)
                # Use the existing projection entry point with the reviewed
                # candidate rules, rather than reloading a catalog fixture.
                public = projections.player_view(state, rules, [], mythos.npc_available,
                                                  mythos.digest, mythos.DEMEANORS)
                self.assertNotIn("institution_context", public)
                for compact in (False, True):
                    packet = projections.referee_view(state, story, rules, [], mythos.npc_available,
                                                      mythos.digest, mythos.DEMEANORS, compact=compact)
                    self.assertEqual(packet["referee"]["institution_context"]["effective_date"], date)
                    self.assertNotIn("institution_context", packet["player_surface"])
                self.assertEqual(state, before)
                rules["institution_context"]["effective_date"] = "2000-01-01"
                with self.assertRaises(ValueError):
                    mythos._initial(sid, 42, story, rules)

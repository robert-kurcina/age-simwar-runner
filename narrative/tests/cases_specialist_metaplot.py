"""Native specialist task, private finding, actual receipt and objective review."""
import json
import unittest

from age_runtime.mythos import mythos, epistemic, improvisation, npc_agency


class SpecialistMetaplotTests(unittest.TestCase):
    def test_independent_maritime_examination_and_disclosure(self):
        _, rules = mythos.load("boothbay-expanded")
        for seed in range(40):
            state = mythos.initial("boothbay-expanded", seed)
            goal = {"operation":"create", "id":"goal:gear", "npc":"vane",
                    "goal":"Understand wear on my gear", "priority":"normal",
                    "intention":"Examine the gear", "basis":"Protect fishing operations", "sources":[]}
            state = mythos.establish_step(state, {"npc_objective":goal})
            state = mythos.establish_step(state, {"details":[{
                "id":"inc:gear", "kind":"object", "label":"Fishing gear",
                "description":"An old piece of fishing gear.", "basis":"Captain's own gear",
                "custodian":"vane", "properties":{"appearance":"Worn fishing gear markings"}}]})
            state = mythos.establish_step(state, {"mystery":{
                "operation":"commit", "id":"law:gear", "thread":"wet_ecology",
                "subject":"phen:gear", "property":"wear pattern",
                "conditions":"Intact gear", "value":"Consistent with a familiar fishing practice",
                "basis":"Ordinary physical explanation", "prior":[], "evidence":[]}})
            state = mythos.establish_step(state, {"npc_native_test":{
                "id":"evt:gear", "npc":"vane", "object":"inc:gear",
                "objective":"goal:gear", "basis":"Examine own gear"}})
            state = mythos.step(state, "wait:30")
            event = state["timed_detail_events"][-1]
            self.assertEqual(event["status"], "completed")
            self.assertEqual(event["work_seconds"], 900)
            if event["test"]["result"]["passed"]:
                break
        else:
            self.fail("No successful specialist examination")
        state = mythos.establish_step(state, {"mystery":{
            "operation":"npc_discover", "id":"obs:gear", "thread":"wet_ecology",
            "commitment":"law:gear", "event":"evt:gear",
            "text":"The wear is consistent with a familiar fishing practice.",
            "basis":"Completed maritime examination"}})
        self.assertTrue(epistemic.sources(state, rules, "vane", "obs:gear"))
        self.assertFalse(epistemic.sources(state, rules, "pc", "obs:gear"))
        self.assertNotIn("obs:gear", json.dumps(mythos.view(state, full_history=True)))
        state = mythos.dialogue_step(state, {"npc":"vane","speaker":"vane",
            "claim":"The wear is consistent with a familiar fishing practice.",
            "stance":"believes","intent":"sincere","proposition":"obs:gear","asserts":True})
        self.assertTrue(epistemic.sources(state, rules, "pc", "obs:gear"))
        self.assertIn("obs:gear", improvisation.thread_evidence(state, rules, "wet_ecology"))
        candidates = npc_agency.adaptation_candidates(state, rules)
        row = next(r for r in candidates if r["objective"] == "goal:gear")
        self.assertIn({"kind":"test","id":"evt:gear"}, [c["source"] for c in row["candidates"]])
        self.assertNotIn("objective_adaptation_candidates", mythos.view(state))
        self.assertEqual(mythos.gm_context(state)["referee"]["objective_adaptation_candidates"],
                         mythos.gm_context(state, compact=True)["referee"]["objective_adaptation_candidates"])
        review = {k:v for k,v in goal.items() if k != "goal"}
        review.update(operation="review", status="active", intention="Compare the gear with local practice",
                      sources=[{"kind":"test","id":"evt:gear"}])
        state = mythos.establish_step(state, {"npc_objective":review})
        self.assertEqual(npc_agency.project(state)["goal:gear"]["intention"], review["intention"])
        self.assertFalse(any(r["objective"] == "goal:gear" for r in npc_agency.adaptation_candidates(state, rules)))
        mythos.verify(state)


if __name__ == "__main__":
    unittest.main()

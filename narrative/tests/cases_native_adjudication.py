import copy
import tempfile
import unittest
from pathlib import Path

from age_runtime.mythos import mythos
from age_runtime.core import dxd, dxd_injury


class NativeAdjudicationTests(unittest.TestCase):
    SID = "boothbay-integrated-s36-extended"

    def fact_request(self, state, identity="hazard", known=True):
        return {"gm_fact": {"id": "fact:" + identity, "location": state["location"],
                            "description": "A damaged loading platform threatens collapse.",
                            "basis": "Controlled novel hazard fixture",
                            "known_by": ["pc"] if known else []}}

    def request(self, **kwargs):
        return {"kind": "native_adjudication", "fact": "fact:hazard",
                "basis": "Established local exposure and accepted intent",
                "stakes": "Failure could cause Injury and Stress.",
                "seconds": 60, "resolution": "test",
                "test": {"attribute": "REF", "tn": 7,
                         "significance": "important", "decision": True},
                "dice": {"favor": 0, "drama": 0},
                "on_failure": {"injury": 2, "concerns": {"stress": 2}}, **kwargs}

    def test_test_branches_and_replay(self):
        outcomes = set()
        for seed in range(1, 25):
            state = mythos.initial(self.SID, seed)
            state = mythos.establish_step(state, self.fact_request(state))
            before = copy.deepcopy(state)
            result = mythos.narrative_step(state, self.request())
            passed = result["dxd"]["tests"][-1]["result"]["passed"]
            outcomes.add(passed)
            self.assertEqual(state, before)
            self.assertEqual(result["dxd"]["injury"]["injury"], 0 if passed else 2)
            self.assertEqual(result["last_result"]["success"], passed)
            self.assertEqual(result["dxd"]["favor"], state["dxd"]["favor"])
            mythos.verify(result)
            with self.assertRaises(ValueError):
                mythos.narrative_step(result, self.request())
            if len(outcomes) == 2:
                break
        self.assertEqual(outcomes, {True, False})

    def test_full_standard_difficulty_scale_and_atomic_bounds(self):
        state = mythos.initial(self.SID, 42)
        state = mythos.establish_step(state, self.fact_request(state))
        before = copy.deepcopy(state)
        for tn in dxd.STANDARD_TNS:
            with self.subTest(tn=tn):
                request = self.request()
                request["test"]["tn"] = tn
                result = mythos.narrative_step(state, request)
                receipt = result["dxd"]["tests"][-1]
                self.assertEqual(receipt["inputs"]["tn"], tn)
                self.assertEqual(receipt["result"]["tn"], tn)
                self.assertEqual(state, before)
                mythos.verify(result)
        for tn in (0, max(dxd.STANDARD_TNS) + 1, True, 13.5):
            with self.subTest(invalid_tn=tn):
                request = self.request()
                request["test"]["tn"] = tn
                with self.assertRaises(ValueError):
                    mythos.narrative_step(state, request)
                self.assertEqual(state, before)
        for compact in (False, True):
            guidance = mythos.gm_context(state, compact=compact)["referee"]["native_adjudication_authority"]
            self.assertIn("Improbable 46", guidance)
            self.assertIn("Set task difficulty before character competence", guidance)
            self.assertIn("do not default every meaningful Test to 7", guidance)

    def test_certain_exposure_death_and_terminal(self):
        state = mythos.initial(self.SID, 42)
        state = mythos.establish_step(state, self.fact_request(state))
        pool = state["dxd"]["injury"]
        request = {k: v for k, v in self.request().items()
                   if k not in ("test", "dice", "on_failure")}
        request.update(resolution="certain", exposure={"injury": pool["capacity"] + 2 * pool["size"]})
        result = mythos.narrative_step(state, request)
        self.assertEqual(result["ending"]["reason"], "character_death")
        self.assertEqual(dxd_injury.projection(result["dxd"]["injury"])["status"], "dead")
        mythos.verify(result)
        with self.assertRaises(ValueError):
            mythos.narrative_step(result, request)

    def test_morale_and_actual_recovery(self):
        state = mythos.initial(self.SID, 42)
        state = mythos.establish_step(state, self.fact_request(state))
        request = {k: v for k, v in self.request().items()
                   if k not in ("test", "on_failure")}
        request.update(resolution="morale", morale={"kind": "shock", "trigger": "horrifying"})
        result = mythos.narrative_step(state, request)
        self.assertEqual(result["dxd"]["morale"]["events"][-1]["kind"], "shock")
        mythos.verify(result)
        state = mythos.establish_step(result, self.fact_request(result, "exertion"))
        request = {k: v for k, v in self.request().items()
                   if k not in ("test", "dice", "on_failure")}
        request.update(fact="fact:exertion", resolution="certain", exposure={"concerns": {"fatigue": 2}})
        state = mythos.narrative_step(state, request)
        before = state["dxd"]["concerns"]["fatigue"]
        state = mythos.narrative_step(state, {"kind": "abstract_elapsed",
            "minutes": 5, "basis": "Accepted quiet interval", "accepted": True})
        self.assertLess(state["dxd"]["concerns"]["fatigue"], before)
        mythos.verify(state)

    def test_private_fact_resource_and_atomic_guards(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "session.json"
            public = mythos.start(self.SID, path, 42)
            state = mythos.read(path)
            public = mythos.establish(path, self.fact_request(state, known=False), public["revision"])
            before = path.read_bytes()
            with self.assertRaises(ValueError):
                mythos.narrative(path, self.request(), public["revision"])
            self.assertEqual(path.read_bytes(), before)
            public = mythos.establish(path, {"gm_fact_disclosure": {
                "id": "fact:hazard", "known_by": ["pc"], "basis": "Direct observation"}}, public["revision"])
            before = path.read_bytes()
            missing = self.request()
            missing.pop("dice")
            for request in (missing, self.request(on_failure={"concerns": {"stress": -1}}),
                            self.request(dice={"favor": 999}),
                            self.request(test={"attribute": "REF", "tn": 7, "significance": "minor",
                                               "decision": True, "skill": "Unowned"})):
                with self.assertRaises(ValueError):
                    mythos.narrative(path, request, public["revision"])
                self.assertEqual(path.read_bytes(), before)
            with self.assertRaisesRegex(ValueError, "stale"):
                mythos.narrative(path, self.request(), "invalid")
            self.assertEqual(path.read_bytes(), before)
            state = mythos.read(path)
            state["pending_morale"] = {"fixture": True}
            with self.assertRaises(ValueError):
                mythos.narrative_step(state, self.request())
            self.assertNotIn("native_adjudication_authority", public)
            result = mythos.narrative(path, self.request(), public["revision"])
            self.assertEqual(result, mythos.inspect(path))

    def test_narrative_defense_uses_pc_test_and_objective_duration(self):
        # Actual native operation; source-reviewed opposition already
        # expressed as TN 7+3. This is not an NPC attack or Damage receipt.
        state = mythos.initial(self.SID, 42)
        state = mythos.establish_step(state, {"gm_fact": {
            "id": "fact:doorway", "location": state["location"],
            "description": "Hostile pressure reaches the doorway while an evacuee crosses.",
            "basis": "Controlled objective Beat; only immediate opposition contributes.",
            "known_by": ["pc"]}})
        request = {"kind": "native_adjudication", "fact": "fact:doorway",
                   "basis": "Player attempts to hold the doorway against immediate opposition.",
                   "stakes": "Hold the passage for the evacuee, or leave the crossing unresolved.",
                   "seconds": 60, "resolution": "test",
                   "test": {"attribute": "REF", "tn": 10, "significance": "important",
                            "decision": True, "narrative": True},
                   "dice": {"favor": 0, "drama": 0}}
        result = mythos.narrative_step(state, request)
        receipt = result["dxd"]["tests"][-1]
        self.assertEqual(receipt["inputs"]["tn"], 10)
        self.assertTrue(receipt["inputs"]["narrative"])
        self.assertIsNone(receipt["result"]["opponent"])
        self.assertEqual(result["last_result"]["elapsed_seconds"], 60)
        self.assertEqual(result["dxd"]["hitpoints"]["current"], state["dxd"]["hitpoints"]["current"])
        self.assertEqual(result["dxd"]["injury"]["injury"], state["dxd"]["injury"]["injury"])
        mythos.verify(result)

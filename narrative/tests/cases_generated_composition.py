"""Mechanical qualification of generated composition; not independent play."""
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from age_runtime.mythos import admission, mythos

ROOT = Path(__file__).resolve().parents[2]


class GeneratedCompositionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        env = patch.dict(os.environ, {"AGE_ADMITTED_SCENARIOS": str(self.root / "admitted")})
        env.start()
        self.addCleanup(env.stop)
        self.candidate = json.loads((ROOT / "narrative/candidates/phase-iii-cargo-platform.json").read_text())
        self.sid = admission.admit(self.candidate)

    def act(self, state, action, proposal=None):
        state = mythos.step(state, action, proposal)
        if state.get("pending_morale"):
            state = mythos.narrative_step(state, {
                "kind": "resolve_morale", "dice": {"favor": 0, "drama": 0}})
        return state

    def choices(self, state):
        return {a["id"]: a for a in mythos.view(state)["choices"]}

    def opening(self, seed):
        state = mythos.initial(self.sid, seed)
        state = self.act(state, "wait:10")
        return self.act(state, "gen_inspect_platform")

    def test_native_intervention_and_contrasting_outcomes(self):
        for seed in range(1, 41):
            common = self.opening(seed)
            protected = self.act(common, "gen_platform_intervene")
            if "gen_order" in protected["flags"]:
                break
        else:
            self.fail("no successful native intervention")
        self.assertTrue(protected["dxd"]["tests"])
        protected = self.act(protected, "wait:120")
        neglected = self.act(common, "wait:120")
        self.assertIn("gen_secured", protected["flags"])
        self.assertNotIn("gen_collapse", protected["flags"])
        self.assertIn("gen_collapse", neglected["flags"])
        self.assertNotIn("gen_secured", neglected["flags"])
        protected = self.act(protected, "wait:120")
        neglected = self.act(neglected, "wait:120")
        for flag in ("gen_route_hazard", "gen_lead", "gen_received", "gen_dispatched",
                     "gen_stranded", "gen_recovered"):
            self.assertNotIn(flag, protected["flags"])
            self.assertIn(flag, neglected["flags"])
        for state in (protected, neglected):
            mythos.verify(state)

    def test_neutral_inquiry_and_rescue(self):
        common = self.opening(42)
        common = self.act(common, "gen_confide")
        first = self.act(common, "gen_inquire")
        self.assertNotIn("gen_breach_known", first["flags"])
        self.assertIn("gen_inquire", self.choices(first))
        first = self.act(first, "wait:60")
        second = self.act(first, "gen_inquire")
        self.assertIn("gen_breach_known", second["flags"])
        self.assertNotIn("gen_inquire", self.choices(second))
        mythos.verify(second)
        for seed in range(1, 61):
            state = self.opening(seed)
            early = self.act(state, "gen_find_searcher")
            self.assertNotIn("gen_searcher_seen", early["flags"])
            self.assertIn("gen_find_searcher", self.choices(early))
            state = self.act(early, "wait:120")
            self.assertIn("gen_stranded", state["flags"])
            self.assertNotIn("gen_recovered", state["flags"])
            state = self.act(state, "gen_find_searcher")
            self.assertIn("gen_searcher_seen", state["flags"])
            proposal = {"action": "beat:gen_search_assist", "approach": "coordinate",
                        "intent": "Coordinate the rope extraction from the dry approach."}
            state = self.act(state, proposal["action"], proposal)
            mythos.verify(state)
            if "gen_recovered" in state["flags"]:
                break
        else:
            self.fail("no successful native rescue")

    def test_pinned_source_fresh_process_and_atomic_rejection(self):
        path = self.root / "session.json"
        public = mythos.start(self.sid, path, 42)
        public = mythos.act(path, "wait:10", public["revision"])
        code = ("from pathlib import Path; from age_runtime.mythos import mythos; "
                "import sys; p=Path(sys.argv[1]); "
                "mythos._load_catalog=lambda *a: (_ for _ in ()).throw(AssertionError('catalog drift')); "
                "v=mythos.inspect(p); mythos.act(p, 'gen_inspect_platform', v['revision']); "
                "mythos.verify(mythos.read(p))")
        subprocess.run([sys.executable, "-c", code, str(path)], cwd=ROOT, check=True)
        before = path.read_bytes()
        with self.assertRaises(ValueError):
            mythos.act(path, "wait:10", public["revision"])
        self.assertEqual(path.read_bytes(), before)
        package = json.loads(admission.path_for(self.sid).read_text())
        self.assertEqual(package["generation"], self.candidate["generation"])
        self.assertEqual(admission.identity(package), self.sid)

    def test_dramatic_timing_contrasting_committed_replay(self):
        # Ram Island's admitted overlay does not opt into GM proposals.
        # Preserve that authority boundary and qualify on the enabled catalog.
        common = self.opening(42)
        with self.assertRaises(ValueError):
            mythos.establish_step(common, {"dramatic_timing": {
                "clock": "gen_platform_failure", "seconds": 2700,
                "basis": "Slower water rise."}})
        common = mythos.step(mythos.initial("boothbay-integrated", 42), "wait:240")
        key = "lower_landing_failure"
        request = {"dramatic_timing": {"clock": key, "seconds": 3600,
                                       "basis": "The crew works at reduced loading."}}
        adjusted = mythos.establish_step(common, request)
        self.assertEqual(adjusted["time"], common["time"])
        self.assertEqual(adjusted["flags"], common["flags"])
        self.assertEqual(adjusted["dxd"], common["dxd"])
        normal = self.act(common, "wait:60")
        delayed = self.act(adjusted, "wait:60")
        self.assertIn("lower_landing_failed", normal["flags"])
        self.assertNotIn("lower_landing_failed", delayed["flags"])
        delayed = self.act(delayed, "wait:60")
        self.assertIn("lower_landing_failed", delayed["flags"])
        for state in (normal, delayed):
            mythos.verify(state)
        locked = mythos.establish_step(common, {
            "dramatic_timing_lock": {"clock": key,
                                     "basis": "The crew has established the available work interval."}})
        before = copy.deepcopy(locked)
        with self.assertRaises(ValueError):
            mythos.establish_step(locked, request)
        self.assertEqual(locked, before)
        mythos.verify(locked)

    def test_reject_unsupported_and_hidden_producers(self):
        for field, value in (("test", {"tn": 1}), ("grant", ["gen_strain"]),
                             ("requires_flags", ["gen_breached"])):
            candidate = copy.deepcopy(self.candidate)
            candidate["generation"]["evidence"][0][field] = value
            with self.assertRaises(ValueError):
                admission.admit(candidate)
        candidate = copy.deepcopy(self.candidate)
        candidate["generation"]["patterns"][0]["binding"]["failure"]["seconds"] = 60
        with self.assertRaises(ValueError):
            admission.admit(candidate)

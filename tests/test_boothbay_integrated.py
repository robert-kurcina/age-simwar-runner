"""Existing Boothbay adventure, reviewed integrated rules profile; no state injection."""
import contextlib
import copy
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from age_runtime.mythos import game, mythos


class BoothbayIntegratedTests(unittest.TestCase):
    def test_eleanor_search_has_independent_and_preventable_consequences(self):
        from age_runtime.mythos import events
        _, rules = mythos.load("boothbay-integrated")
        keys = ("eleanor_search_lead", "eleanor_search_dispatch",
                "eleanor_search_separation", "eleanor_search_safe_return",
                "eleanor_search_independent_rescue")
        isolated = {"event_clocks": {k: rules["event_clocks"][k] for k in keys}}
        for branch in ("defer", "warn", "neglect", "assist"):
            state = mythos.initial("boothbay-integrated", 42)
            origin = state["npcs"]["eleanor"]["location"]
            state["flags"].extend(["evening_warning", "pack_contested_margin"])
            before = list(state["observations"])
            events.advance_time(state, isolated, 600)
            self.assertIn("eleanor_lead_received", state["flags"])
            self.assertNotIn("eleanor_lead_known", state["flags"])
            if branch == "defer":
                state["flags"].append("eleanor_search_deferred")
            if branch == "warn":
                state["flags"].append("pack_warning_shared")
            events.advance_time(state, isolated, 3600)
            self.assertEqual("eleanor_search_dispatched" in state["flags"], branch != "defer")
            events.advance_time(state, isolated, 1800)
            self.assertEqual("eleanor_search_trouble" in state["flags"], branch in ("neglect", "assist"))
            self.assertEqual("eleanor_search_safe_return" in state["flags"], branch == "warn")
            if branch == "assist":
                state["flags"].append("eleanor_searcher_recovered")
            events.advance_time(state, isolated, 3600)
            self.assertEqual("eleanor_searcher_recovered" in state["flags"], branch in ("neglect", "assist"))
            self.assertEqual(state["narrative_events"]["clocks"]["eleanor_search_independent_rescue"]["resolved"], branch == "neglect")
            self.assertNotIn("eleanor_search_trouble_known", state["flags"])
            self.assertEqual(state["observations"], before)
            self.assertEqual(state["npcs"]["eleanor"]["location"], origin)

    def test_croft_recruitment_and_conditional_breach(self):
        from age_runtime.mythos import events
        for sid in ("boothbay-expanded", "boothbay-integrated"):
            _, rules = mythos.load(sid)
            actions = {a["id"]: a for a in rules["actions"]}
            cfg = rules["event_clocks"]["croft_confidential_referral"]
            isolated = {"event_clocks": {"croft_confidential_referral": cfg}}
            state = mythos.initial(sid, 42)
            state["flags"].extend(["croft_invitation_seen", "croft_proposal_heard",
                                   "catch_record", "croft_endorsement_declined"])
            self.assertFalse(mythos.action_prerequisites(state, rules,
                             actions["allow_croft_limited_endorsement"]))
            self.assertTrue(mythos.action_prerequisites(state, rules,
                            actions["share_croft_confidential_catch"]))
            before = list(state["observations"])
            events.advance_time(state, isolated, 3600)
            self.assertNotIn("croft_confidence_disclosed", state["flags"])
            state["flags"].append("croft_confidential_catch_shared")
            events.advance_time(state, isolated, 1799)
            self.assertNotIn("croft_confidence_disclosed", state["flags"])
            events.advance_time(state, isolated, 1)
            self.assertIn("croft_confidence_disclosed", state["flags"])
            self.assertNotIn("croft_breach_known", state["flags"])
            self.assertNotIn("croft_endorsement_given", state["flags"])
            self.assertEqual(state["observations"], before)
            self.assertFalse(mythos.action_prerequisites(state, rules,
                             actions["confront_croft_breach"]))
            state["flags"].append("croft_breach_known")
            self.assertTrue(mythos.action_prerequisites(state, rules,
                            actions["confront_croft_breach"]))
            permitted = mythos.initial(sid, 42)
            permitted["flags"].extend(["croft_proposal_heard", "catch_record",
                                       "croft_endorsement_given"])
            self.assertFalse(mythos.action_prerequisites(permitted, rules,
                             actions["share_croft_confidential_catch"]))
            events.advance_time(permitted, isolated, 3600)
            self.assertNotIn("croft_confidence_disclosed", permitted["flags"])

    def test_pack_confrontation_preserves_avoidance_and_native_stakes(self):
        from age_runtime.mythos import beats
        from age_runtime.core import dxd_injury
        for sid in ("boothbay-expanded", "boothbay-integrated"):
            _, rules = mythos.load(sid)
            key = "beat:pack_warning"
            cfg = rules["danger_beats"][key]
            self.assertIn("withdraw", cfg["approaches"])
            state = mythos.initial(sid, 42)
            self.assertFalse(any(x["action"] == key for x in beats.available(state, rules)))
            # Isolated contract fixture, not an integrated gameplay replay.
            state["location"] = cfg["location"]
            state["flags"].extend(cfg["requires_flags"])
            offers = {x["approach"] for x in beats.available(state, rules) if x["action"] == key}
            self.assertIn("withdraw", offers)
            self.assertIn("drive_off", offers)
            action = beats.compile_beat(state, rules, {"action": key,
                "approach": "drive_off", "intent": "Drive the animal back"})
            self.assertEqual(action["test"]["attribute"], "CCA")
            self.assertTrue(action["test"]["narrative"])
            for passed, dof in ((True, 0), (False, 0), (False, 1)):
                trial = copy.deepcopy(state)
                before = trial["dxd"]["injury"]["injury"]
                beats.record(trial, rules, action, {"passed": passed, "dof": dof, "dos": 0})
                self.assertEqual(trial["dxd"]["injury"]["injury"],
                    max(6, before + 1) if dof else before)
                self.assertNotEqual(dxd_injury.projection(trial["dxd"]["injury"])["status"], "dead")
            state["used"].append(key)
            self.assertFalse(any(x["action"] == key for x in beats.available(state, rules)))

    def test_landing_casualties_and_rescue_are_causally_bounded(self):
        from age_runtime.mythos import events, beats
        for sid in ("boothbay-expanded", "boothbay-integrated"):
            _, rules = mythos.load(sid)
            keys = ("lower_landing_failure", "landing_crew_rescue", "landing_body_recovery")
            isolated = {"event_clocks": {k: rules["event_clocks"][k] for k in keys}}
            for prevent, assist in ((True, False), (False, False), (False, True)):
                # Clock/Beat contract fixture, not a complete playthrough.
                state = mythos.initial(sid, 42)
                state["flags"].append("fouled_landing")
                state["location"] = "Harbor Diner"
                if prevent:
                    state["flags"].append("crew_clear_landing")
                before = list(state["observations"])
                events.advance_time(state, isolated, 7200)
                self.assertEqual("landing_worker_dead" in state["flags"], not prevent)
                self.assertEqual(state["observations"], before)
                self.assertNotIn("landing_survivor_recovered", state["flags"])
                if prevent:
                    events.advance_time(state, isolated, 3600)
                    self.assertNotIn("landing_body_recovered", state["flags"])
                    continue
                state["location"] = "Harbor Docks"
                self.assertFalse(any(x["action"] == "beat:landing_rescue"
                                     for x in beats.available(state, rules)))
                state["flags"].append("landing_rescue_seen")
                self.assertTrue(any(x["action"] == "beat:landing_rescue"
                                    for x in beats.available(state, rules)))
                if assist:
                    action = beats.compile_beat(state, rules, {
                        "action": "beat:landing_rescue", "approach": "haul",
                        "intent": "Help the crew"})
                    state["flags"].extend(action["grant"])
                    beats.record(state, rules, action, {"passed": True, "dof": 0, "dos": 0})
                events.advance_time(state, isolated, 1200)
                self.assertIn("landing_survivor_recovered", state["flags"])
                self.assertFalse(any(x["action"] == "beat:landing_rescue"
                                     for x in beats.available(state, rules)))
                self.assertEqual(state["narrative_events"]["clocks"]["landing_crew_rescue"]["resolved"], not assist)
                events.advance_time(state, isolated, 600)
                self.assertIn("landing_body_recovered", state["flags"])
                self.assertNotIn("landing_fatality_known", state["flags"])

    def test_lower_landing_failure_clock_and_prevention(self):
        # Isolate causal clock contract from travel, Tests and unrelated clocks.
        from age_runtime.mythos import events
        for sid in ("boothbay-expanded", "boothbay-integrated"):
            with self.subTest(scenario=sid):
                _, rules = mythos.load(sid)
                cfg = rules["event_clocks"]["lower_landing_failure"]
                isolated = {"event_clocks": {"lower_landing_failure": cfg}}
                for location, prevented in (
                        ("Harbor Docks", False), ("Harbor Diner", False),
                        ("Harbor Docks", True)):
                    state = {"time": rules["start"], "location": location,
                             "flags": [], "observations": [],
                             "narrative_events": {"clocks": {
                                 "lower_landing_failure": {
                                     "marks": 0, "resolved": False, "seconds": 0}},
                                 "ledger": []}}
                    events.advance_time(state, isolated, 7200)
                    self.assertFalse(state["narrative_events"]["ledger"])
                    state["flags"].append("fouled_landing")
                    events.advance_time(state, isolated, 7199)
                    self.assertNotIn("lower_landing_failed", state["flags"])
                    if prevented:
                        state["flags"].append("crew_clear_landing")
                    events.advance_time(state, isolated, 1)
                    self.assertEqual("lower_landing_failed" in state["flags"],
                                     not prevented)
                    expected = int(not prevented and location == "Harbor Docks")
                    self.assertEqual(len(state["observations"]), expected)
                    before = copy.deepcopy(state)
                    events.advance_time(state, isolated, 7200)
                    self.assertEqual(state, before)
                inspect = next(a for a in rules["actions"]
                               if a["id"] == "inspect_failed_lower_landing")
                self.assertIn("lower_landing_failed", inspect["requires_flags"])
                self.assertIn("lower_landing_failed",
                              rules["danger_beats"]["beat:fouled_landing"]["excludes_flags"])

    def test_portrayal_continuity_in_existing_boothbay_profiles(self):
        for sid in ("boothbay-expanded", "boothbay-integrated"):
            with self.subTest(scenario=sid):
                story, rules = mythos.load(sid)
                authored = {n["name"]: n["portrayal"] for n in story["antagonists"]["key_npcs"]}
                self.assertEqual(len(authored), 8)
                for profile in authored.values():
                    self.assertEqual(set(profile), {"physical", "behavior", "speech", "presentation"})
                    self.assertTrue(all(isinstance(v, str) and v for v in profile.values()))
                    self.assertIn("Interpretive tension (GM only; not prescribed conduct):", profile["behavior"])
                self.assertIn("livelihood", authored["Captain Arthur Vane"]["behavior"])
                state = mythos.initial(sid, 17)
                original = copy.deepcopy(state)
                for compact in (False, True):
                    packet = mythos.gm_context(state, compact=compact)
                    participants = {p["id"]: p for p in packet["referee"]["participants"]}
                    self.assertEqual(participants["vane"]["portrayal"], authored["Captain Arthur Vane"])
                    self.assertNotIn("hale", participants)
                    self.assertNotIn("portrayal", json.dumps(packet["player_surface"]))
                    participants["vane"]["portrayal"]["physical"] = "not authoritative"
                self.assertEqual(state, original)
                self.assertNotIn("portrayal", json.dumps(mythos.view(state)))
                with tempfile.TemporaryDirectory() as folder:
                    path = Path(folder) / "session.json"
                    mythos.save(path, state)
                    resumed = mythos._verified_read(path)
                    self.assertEqual(resumed, state)
                    packet = mythos.gm_context(resumed, compact=True)
                    vane = next(p for p in packet["referee"]["participants"] if p["id"] == "vane")
                    self.assertEqual(vane["portrayal"], authored["Captain Arthur Vane"])
                mythos.verify(state)

    def test_live_profile_and_replay(self):
        sid = "boothbay-integrated"
        _, rules = mythos.load(sid)
        _, baseline = mythos.load("boothbay-expanded")
        self.assertFalse(baseline.get("drama_dice"))
        self.assertTrue(rules["drama_dice"])
        self.assertEqual(rules["actions"], baseline["actions"])
        for seed in range(1, 41):
            state = mythos.initial(sid, seed)
            self.assertEqual(mythos.view(state)["leverage"], [])
            try:
                state = mythos.step(state, "inspect_returning_catch",
                                    {"action":"inspect_returning_catch","dice":{"favor":0}})
                state = mythos.step(state, "document_returning_catch",
                                    {"action":"document_returning_catch","dice":{"favor":0}})
            except ValueError:
                continue
            if not state.get("pending_morale"):
                continue
            public = mythos.view(state)
            self.assertEqual(public["pending_test"]["kind"], "morale")
            self.assertFalse(public["choices"])
            self.assertEqual(public["leverage"], [])
            mythos.verify(state)
            state = mythos.narrative_step(state, {"kind":"resolve_morale","dice":{"favor":0,"drama":0}})
            if (not state["ending"] and "catch_record" in state["flags"]
                    and "persuade_vane_hold" in {a["id"] for a in mythos.options(state, rules)}):
                break
        else:
            self.fail("no eligible integrated trajectory in bounded seed search")
        self.assertEqual(mythos.view(state)["leverage"][0]["id"], "catch")
        state = mythos.narrative_step(state, {"kind":"open","id":"hold","label":"Negotiate preservation"})
        state = mythos.step(state, "persuade_vane_hold",
                            {"action":"persuade_vane_hold","leverage":"catch","dice":{"favor":0}})
        last = state["dxd"]["tests"][-1]
        self.assertEqual(last["pc_leverage"], {"id":"catch","bonus":1})
        candidates = mythos.view(state)["drama"]["award_candidates"]
        eligible = next(c for c in candidates if "leverage" in c["affordances"])
        state = mythos.narrative_step(state, {"kind":"drama_award","test":eligible["test"],"affordance":"leverage"})
        self.assertEqual(state["dxd"]["drama"]["available"], 1)
        mythos.verify(state)
        # A committed checkpoint preserves awarded resources and source
        # identity independently of the current conversation.
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "session.json"
            mythos.save(path, state)
            public = mythos.inspect(path)
            self.assertEqual(public["drama"]["available"], 1)
            self.assertEqual(mythos._verified_read(path), state)
            private = mythos.gm_context(state, compact=True)
            self.assertIn("contextual_memory", private["referee"])
            self.assertNotIn("referee", public)
            self.assertNotIn("contextual_memory", public)
            before = path.read_bytes()
            with self.assertRaises(ValueError):
                mythos.narrative(path, {"kind":"drama_award","test":eligible["test"],"affordance":"leverage"}, public["revision"])
            self.assertEqual(path.read_bytes(), before)
            with self.assertRaises(ValueError):
                mythos.act(path, "observe", "stale-revision")
            self.assertEqual(path.read_bytes(), before)
        # Require an actual expenditure, not a silently skipped branch.
        for option in mythos.options(state, rules):
            if option.get("test", {}).get("attribute") not in ("INT", "KNO", "PRE", "POW"):
                continue
            try:
                spent = mythos.step(state, option["id"], {"action":option["id"],"dice":{"favor":0,"drama":1}})
            except ValueError:
                continue
            if spent["dxd"]["drama"]["available"] == 0:
                self.assertEqual(spent['dxd']['drama']['expenditures'][-1]['amount'], 1)
                self.assertEqual(spent['dxd']['favor'], state['dxd']['favor'])
                mythos.verify(spent)
                break
        else:
            self.fail('no resolved native Drama expenditure in integrated trajectory')
        # Explicit session closure expires the award; not checkpoint restore.
        state = mythos.narrative_step(state, {"kind":"complete","id":"hold"})
        state = mythos.narrative_step(state, {"kind":"close_session","confirmation":"end game session"})
        self.assertEqual(state["dxd"]["drama"]["available"], 0)
        mythos.verify(state)

    def test_cli_native_requests(self):
        def invoke(*args):
            output = io.StringIO()
            with patch("sys.argv", ["game", *map(str,args)]), contextlib.redirect_stdout(output):
                game.main()
            return json.loads(output.getvalue())
        with tempfile.TemporaryDirectory() as folder:
            session = Path(folder) / "session.json"
            request = Path(folder) / "request.json"
            public = invoke("start","boothbay-integrated",session,"--seed",17)
            request.write_text(json.dumps({"kind":"open","id":"first","label":"Inspect"}))
            public = invoke("narrative-request",session,request,"--revision",public["revision"])
            public = invoke("act",session,"inspect_returning_catch","--revision",public["revision"],"--favor",0)
            state = mythos._verified_read(session)
            self.assertEqual(state["dxd"]["tests"][-1]["inputs"]["favor"],0)
            self.assertEqual(public, mythos.inspect(session))

"""Compare generated clock behavior to the authored harbor baseline."""
import copy
import unittest

from age_runtime.mythos import events, mythos, pattern_compiler


def boothbay_binding(rules):
    p = rules["event_clocks"]["crew_route"]
    f = rules["event_clocks"]["lower_landing_failure"]
    return {
        "id": "landing", "hazard": "fouled_landing",
        "agreement": "landing_crew_warned", "effective": "crew_clear_landing",
        "disaster": "lower_landing_failed", "additional_losses": ["landing_worker_dead"],
        "precaution": {"name": p["name"], "source": p["source"], "seconds": 1800},
        "failure": {"name": f["name"], "source": f["source"], "seconds": 7200,
                    "observation": f["observation"], "location": "Harbor Docks"},
    }


class CatastropheCompilerTests(unittest.TestCase):
    def setUp(self):
        _, self.rules = mythos.load("boothbay-integrated")
        self.binding = boothbay_binding(self.rules)

    def compile(self, binding=None, **kwargs):
        return pattern_compiler.compile_catastrophe(
            self.binding if binding is None else binding,
            locations=self.rules["locations"], **kwargs)

    def test_exact_clock_equivalence_and_boundary_behavior(self):
        generated = self.compile()
        originals = self.rules["event_clocks"]
        self.assertEqual(generated["landing_precaution"], originals["crew_route"])
        self.assertEqual(generated["landing_failure"], originals["lower_landing_failure"])
        # Map the generated names for exact isolated ledger comparison.
        clocks = {"crew_route": generated["landing_precaution"],
                  "lower_landing_failure": generated["landing_failure"]}
        baseline = {"event_clocks": {k: originals[k] for k in clocks}}
        compiled = {"event_clocks": clocks}
        for warn_at in (None, 0, 5399, 5400, 5401):
            for location in ("Harbor Docks", "Harbor Diner"):
                state = mythos.initial("boothbay-integrated", 42)
                state["location"] = location
                state["flags"].append("fouled_landing")
                a, b = copy.deepcopy(state), copy.deepcopy(state)
                for elapsed in (0, 5399, 5400, 5401, 7199, 7200):
                    if elapsed == warn_at:
                        for current in (a, b):
                            current["flags"].append("landing_crew_warned")
                    stop = {0: 5399, 5399: 5400, 5400: 5401, 5401: 7199,
                            7199: 7200, 7200: 7201}[elapsed]
                    # Split at each native boundary; do not bulk-advance past a mark.
                    for current, cfg in ((a, baseline), (b, compiled)):
                        remaining = stop - elapsed
                        while remaining:
                            span = min(remaining, events.next_boundary(current, cfg) or remaining)
                            events.advance_time(current, cfg, span)
                            remaining -= span
                    self.assertEqual(a, b)
                failed = warn_at is None or warn_at >= 5400
                self.assertEqual("lower_landing_failed" in b["flags"], failed)
                self.assertEqual("landing_worker_dead" in b["flags"], failed)
                self.assertEqual(bool(b["observations"]), failed and location == "Harbor Docks")

    def test_invalid_bindings(self):
        for key, value in (("id", "../escape"), ("agreement", "fouled_landing"),
                           ("additional_losses", ["lower_landing_failed"]),
                           ("additional_losses", "loss"), ("rules", {})):
            candidate = copy.deepcopy(self.binding)
            candidate[key] = value
            with self.assertRaises(ValueError):
                self.compile(candidate)
        for key, value in (("seconds", True), ("seconds", 0), ("location", "unknown")):
            candidate = copy.deepcopy(self.binding)
            candidate["failure"][key] = value
            with self.assertRaises(ValueError):
                self.compile(candidate)
        with self.assertRaises(ValueError):
            self.compile(existing_clock_ids=["landing_failure"])

    def test_non_boothbay_binding(self):
        binding = {
            "id": "pump", "hazard": "pump_overheat", "agreement": "shutdown_order",
            "effective": "pump_stopped", "disaster": "pump_failed", "additional_losses": [],
            "precaution": {"name": "Shutdown", "source": "Operator", "seconds": 60},
            "failure": {"name": "Pump fails", "source": "Continued operation",
                        "seconds": 300, "observation": "The pump stops abruptly.",
                        "location": "Plant"},
        }
        clocks = pattern_compiler.compile_catastrophe(binding, locations=["Plant"])
        self.assertEqual(clocks["pump_failure"]["excludes_flags"], ["pump_stopped"])
        self.assertEqual(clocks["pump_precaution"]["grant"], ["pump_stopped"])


class RescueCompilerTests(unittest.TestCase):
    def binding(self):
        data = {"id": "search", "trigger": "lead_available", "received": "lead_received",
                "deferred": "search_deferred", "dispatched": "search_dispatched",
                "hazard": "route_hazard_at_dispatch", "warning_received": "party_warned",
                "complication": "party_stranded", "safe_return": "party_returned",
                "recovered": "party_rescued"}
        for name, seconds in (("report", 10), ("dispatch", 60), ("exposure", 30),
                              ("return", 90), ("rescue", 120)):
            data[name] = {"name": name, "source": "Reviewed local activity", "seconds": seconds}
        return data

    def test_rescue_paths_and_partitioning(self):
        clocks = pattern_compiler.compile_rescue(self.binding())
        rules = {"locations": ["Town"], "actions": [], "event_clocks": clocks}
        for route, warn, defer, assist in (
                (False, False, False, False), (True, True, False, False),
                (True, False, False, False), (True, False, False, True),
                (True, False, True, False)):
            flags = ["lead_available"]
            if route:
                flags.append("route_hazard_at_dispatch")
            if warn:
                flags.append("party_warned")
            if defer:
                flags.append("search_deferred")
            initial = {"flags": flags, "location": "Town", "observations": [],
                       "time": "1927-10-13T18:00:00",
                       "narrative_events": events.initial(rules)}
            results = []
            for partition in (1, 17, 300):
                current = copy.deepcopy(initial)
                elapsed = 0
                while elapsed < 300:
                    span = min(partition, 300 - elapsed,
                               events.next_boundary(current, rules) or 300)
                    events.advance_time(current, rules, span)
                    elapsed += span
                    if assist and "party_stranded" in current["flags"]:
                        if "party_rescued" not in current["flags"]:
                            current["flags"].append("party_rescued")
                results.append(current)
                self.assertEqual("search_dispatched" in current["flags"], not defer)
                self.assertEqual("party_stranded" in current["flags"], route and not warn and not defer)
                self.assertEqual("party_returned" in current["flags"], not defer and (not route or warn))
                self.assertEqual("party_rescued" in current["flags"], route and not warn and not defer)
                self.assertEqual(current["narrative_events"]["clocks"]["search_rescue"]["resolved"],
                                 route and not warn and not defer and not assist)
                self.assertFalse(current["observations"])
            self.assertEqual(results[0]["flags"], results[1]["flags"])
            self.assertEqual(results[0]["flags"], results[2]["flags"])

    def test_bad_rescue_bindings(self):
        data = self.binding()
        data["return"]["seconds"] = data["exposure"]["seconds"]
        with self.assertRaises(ValueError):
            pattern_compiler.compile_rescue(data)
        data = self.binding()
        data["warning_received"] = data["received"]
        with self.assertRaises(ValueError):
            pattern_compiler.compile_rescue(data)
        with self.assertRaises(ValueError):
            pattern_compiler.compile_rescue(self.binding(), existing_clock_ids=["search_report"])


class BetrayalCompilerTests(unittest.TestCase):
    def binding(self):
        _, rules = mythos.load("boothbay-integrated")
        source = rules["event_clocks"]["croft_confidential_referral"]
        return {
            "id": "confidence", "confidence": "croft_confidential_catch_shared",
            "breached": "croft_confidence_disclosed", "restrained": None,
            "confidant": "croft", "recipient": "gilman",
            "terms": "Do not identify the reporter.",
            "motive": "Seek municipal support.",
            "scope": "Reporter identity and the shared observations only.",
            "transmission": {"name": source["name"], "source": source["source"],
                             "seconds": 1800},
        }, rules

    def test_exact_private_clock_equivalence(self):
        binding, rules = self.binding()
        clocks = pattern_compiler.compile_betrayal(binding, npcs=rules["npcs"])
        self.assertEqual(clocks["confidence_breach"],
                         rules["event_clocks"]["croft_confidential_referral"])
        for shared in (False, True):
            cfg = {"locations": ["Town"], "actions": [], "event_clocks": clocks}
            state = {"flags": [binding["confidence"]] if shared else [],
                     "location": "Town", "observations": [],
                     "time": "1927-10-13T18:00:00",
                     "narrative_events": events.initial(cfg)}
            events.advance_time(state, cfg, 1799)
            self.assertNotIn(binding["breached"], state["flags"])
            events.advance_time(state, cfg, 1)
            self.assertEqual(binding["breached"] in state["flags"], shared)
            self.assertNotIn("croft_breach_known", state["flags"])
            self.assertEqual(state["observations"], [])
            self.assertEqual(events.projection(state, cfg)["clocks"], [])
            before = copy.deepcopy(state["narrative_events"]["ledger"])
            events.advance_time(state, cfg, 1800)
            self.assertEqual(state["narrative_events"]["ledger"], before)

    def test_actual_restraint_before_boundary(self):
        binding, rules = self.binding()
        binding["restrained"] = "confidence_preserved"
        clocks = pattern_compiler.compile_betrayal(binding, npcs=rules["npcs"])
        cfg = {"locations": ["Town"], "actions": [], "event_clocks": clocks}
        for restrain_at in (1799, 1800):
            state = {"flags": [binding["confidence"]], "location": "Town",
                     "observations": [], "time": "1927-10-13T18:00:00",
                     "narrative_events": events.initial(cfg)}
            events.advance_time(state, cfg, restrain_at)
            state["flags"].append(binding["restrained"])
            events.advance_time(state, cfg, 1800 - restrain_at + 60)
            self.assertEqual(binding["breached"] in state["flags"], restrain_at == 1800)

    def test_invalid_bindings(self):
        binding, rules = self.binding()
        for key, value in (("recipient", "croft"), ("recipient", "unknown"),
                           ("restrained", binding["confidence"]),
                           ("breached", binding["confidence"]),
                           ("scope", ""), ("observation", "secret")):
            bad = dict(binding, **{key: value})
            with self.assertRaises(ValueError):
                pattern_compiler.compile_betrayal(bad, npcs=rules["npcs"])
        with self.assertRaises(ValueError):
            pattern_compiler.compile_betrayal(binding, npcs=rules["npcs"],
                                              existing_clock_ids=["confidence_breach"])

    def test_other_setting_binding(self):
        binding, _ = self.binding()
        binding.update(id="patron", confidence="sealed_testimony_shared",
                       breached="testimony_referred", confidant="patron",
                       recipient="magistrate", terms="Keep the witness unnamed.",
                       motive="Secure protection of the household.",
                       scope="Witness identity only.",
                       transmission={"name": "Private letter", "source": "Courier",
                                     "seconds": 600})
        clocks = pattern_compiler.compile_betrayal(binding, npcs=["patron", "magistrate"])
        self.assertEqual(clocks["patron_breach"]["grant"], ["testimony_referred"])


class PrecautionActionTests(unittest.TestCase):
    def setUp(self):
        self.story, self.rules = mythos.load("boothbay-integrated")
        self.pattern = boothbay_binding(self.rules)
        self.binding = {"npc": "vane", "location": "Harbor Docks",
                        "evidence": "landing_pattern", "minutes": 15,
                        "label": "Ask Vane to redirect the crew",
                        "agreement_text": "Vane agrees to redirect the crew.",
                        "failure_text": "Vane does not agree to redirect the crew."}

    def test_native_action_shape_and_earned_evidence(self):
        a = pattern_compiler.compile_precaution_action(
            self.pattern, self.binding, rules=self.rules)
        self.assertEqual(a["grant"], ["landing_crew_warned"])
        self.assertEqual(a["requires_flags"], ["landing_pattern"])
        self.assertNotIn("crew_clear_landing", a["grant"])
        self.assertEqual(a["test"], next(x["test"] for x in self.rules["actions"]
                                        if x["id"] == "advise_vane_landing"))
        self.assertNotIn("excludes_flags", a)

    def test_actual_generated_action_and_replay(self):
        from unittest.mock import patch
        a = pattern_compiler.compile_precaution_action(
            self.pattern, self.binding, rules=self.rules)
        rules = copy.deepcopy(self.rules)
        # Replace only the authored intervention in this controlled source.
        # Original catastrophe clocks remain the comparison authority.
        rules["actions"] = [a if x["id"] == "advise_vane_landing" else x
                            for x in rules["actions"]]
        # Preserve the authored id for existing cross-references.
        a["id"] = "advise_vane_landing"
        source = (self.story, rules)
        with patch.object(mythos, "load", side_effect=lambda sid: copy.deepcopy(source)):
            successes = 0
            for seed in range(1, 21):
                state = mythos.initial("boothbay-integrated", seed)
                state = mythos.step(state, "wait:120")
                state = mythos.step(state, "wait:60")
                if "examine_fouled_landing" not in {x["id"] for x in mythos.options(state, rules)}:
                    continue
                state = mythos.step(state, "examine_fouled_landing")
                if a["id"] not in {x["id"] for x in mythos.options(state, rules)}:
                    continue
                state = mythos.step(state, a["id"])
                if state.get("pending_morale"):
                    state = mythos.narrative_step(state, {"kind": "resolve_morale",
                                                         "dice": {"favor": 0, "drama": 0}})
                mythos.verify(state)
                if "landing_crew_warned" in state["flags"]:
                    self.assertNotIn("crew_clear_landing", state["flags"])
                    state = mythos.step(state, "wait:30")
                    self.assertIn("crew_clear_landing", state["flags"])
                    self.assertNotIn("lower_landing_failed", state["flags"])
                    mythos.verify(state)
                    successes += 1
                    break
            self.assertGreater(successes, 0)

    def test_invalid_action_bindings(self):
        for key, value in (("npc", "unknown"), ("location", "Harbor Diner"),
                           ("evidence", "fouled_landing"), ("evidence", "unknown"),
                           ("minutes", True), ("test", {"tn": 1})):
            with self.assertRaises(ValueError):
                pattern_compiler.compile_precaution_action(
                    self.pattern, dict(self.binding, **{key: value}), rules=self.rules)


class RescueInterventionTests(unittest.TestCase):
    def setUp(self):
        _, self.rules = mythos.load("boothbay-integrated")
        self.pattern = RescueCompilerTests().binding()
        self.pattern.update(id="eleanor_generated", complication="eleanor_search_trouble",
                            recovered="eleanor_searcher_recovered")
        self.pattern["rescue"]["seconds"] = 3600
        self.binding = {
            "location": "The Hollow Crown", "evidence": "eleanor_searcher_seen",
            "objective": "Help the stranded volunteer", "stakes": "Independent help is being sought.",
            "terrain": "Open approach beside fallen timber", "objects": ["Fallen timber"],
            "description": "Coordinate from the open approach",
            "success_text": "The volunteer reaches the open approach.",
            "failure_text": "The volunteer remains stranded.",
            "reviewed_danger": None,
        }

    def test_native_rescue_shape_and_danger_template(self):
        result = pattern_compiler.compile_rescue_beat(self.pattern, self.binding, rules=self.rules)
        beat = result["beat:eleanor_generated_assist"]
        self.assertEqual(beat["requires_flags"], ["eleanor_search_trouble", "eleanor_searcher_seen"])
        self.assertEqual(beat["excludes_flags"], ["eleanor_searcher_recovered"])
        self.assertEqual(beat["grant"], ["eleanor_searcher_recovered"])
        self.assertEqual(beat["grant_failure"], [])
        self.assertEqual(set(beat["approaches"]), {"coordinate"})
        self.binding["reviewed_danger"] = {
            "beat": "beat:eleanor_search_rescue", "approach": "enter",
            "description": "Enter the defended margin",
            "success_text": "You help the volunteer reach the open approach.",
            "failure_text": "The attempt fails amid the animals.",
        }
        beat = pattern_compiler.compile_rescue_beat(self.pattern, self.binding,
                                                   rules=self.rules)["beat:eleanor_generated_assist"]
        enter = beat["approaches"]["enter"]
        self.assertEqual(enter["resolved_injury_on_dof"], 24)
        self.assertTrue(enter["allow_incapacity"])
        self.assertNotIn("grant", enter)
        self.assertNotIn("grant_failure", enter)
        self.assertEqual(enter["morale_on_injury"]["kind"], "fear")

    def test_local_offer_and_native_resolution(self):
        from age_runtime.mythos import beats
        rules = copy.deepcopy(self.rules)
        generated = pattern_compiler.compile_rescue_beat(self.pattern, self.binding, rules=rules)
        rules["danger_beats"].update(generated)
        key = "beat:eleanor_generated_assist"
        # Isolated local offer fixture; no claim of full journey replay.
        state = mythos.initial("boothbay-integrated", 42)
        state["location"] = self.binding["location"]
        state["flags"].append(self.pattern["complication"])
        self.assertFalse(any(x["action"] == key for x in beats.available(state, rules)))
        state["flags"].append(self.binding["evidence"])
        action = beats.compile_beat(state, rules, {"action": key, "approach": "coordinate",
                                                  "intent": "Help from the open approach"})
        self.assertEqual(action["grant"], [self.pattern["recovered"]])
        self.assertEqual(action["grant_failure"], [])
        state["flags"].append(self.pattern["recovered"])
        self.assertFalse(beats.completion_available(state, rules, action))
        self.assertFalse(any(x["action"] == key for x in beats.available(state, rules)))

    def test_invalid_local_and_danger_bindings(self):
        for key, value in (("location", "Harbor Diner"), ("evidence", "eleanor_search_trouble"),
                           ("objects", "timber"), ("test", {})):
            with self.assertRaises(ValueError):
                pattern_compiler.compile_rescue_beat(
                    self.pattern, dict(self.binding, **{key: value}), rules=self.rules)
        self.binding["reviewed_danger"] = {"beat": "unknown", "approach": "enter",
                                          "description": "Enter", "success_text": "Success",
                                          "failure_text": "Failure"}
        with self.assertRaises(ValueError):
            pattern_compiler.compile_rescue_beat(self.pattern, self.binding, rules=self.rules)


    def test_report_chain_rejects_unearned_alternative(self):
        rules = copy.deepcopy(self.rules)
        # Existing Boothbay report then local inspection is a valid chain.
        pattern_compiler.compile_rescue_beat(self.pattern, self.binding, rules=rules)
        rules["actions"].append({"id": "unearned_report",
                                 "grant": ["eleanor_search_trouble_known"],
                                 "discovery": "An unsupported report."})
        with self.assertRaisesRegex(ValueError, "earned local observation"):
            pattern_compiler.compile_rescue_beat(self.pattern, self.binding, rules=rules)

    def test_report_chain_rejects_optional_or_failure_basis(self):
        for mode in ("optional", "failure"):
            rules = copy.deepcopy(self.rules)
            report = next(a for a in rules["actions"] if a["id"] == "ask_eleanor_search_progress")
            if mode == "optional":
                report["requires_any_flags"] = report.pop("requires_flags")
            else:
                report["grant_failure"] = list(report["grant"])
            with self.assertRaisesRegex(ValueError, "earned local observation"):
                pattern_compiler.compile_rescue_beat(self.pattern, self.binding, rules=rules)

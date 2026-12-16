"""Unregistered authored candidate: structural review, not admission."""
import copy
import json
import unittest
from pathlib import Path
from unittest.mock import patch

from age_runtime.mythos import mythos, spatial

PATH = Path(__file__).resolve().parents[2] / "narrative/candidates/last-dry-road-configuration.json"


class TerminalRehearsalMixin:

    def assert_terminal(self, state, expected):
        state = mythos.step(state, "depart")
        self.assertEqual(state["ending"]["reason"], "depart")
        for flag, value in expected.items():
            self.assertEqual(state["ending"][flag], value)
        self.assertEqual(mythos.options(state, self.rules), [])
        before = copy.deepcopy(state)
        with self.assertRaises(ValueError):
            mythos.step(state, "wait:10")
        self.assertEqual(state, before)
        mythos.verify(state)
        return state


class LastDryRoadCandidateTests(TerminalRehearsalMixin, unittest.TestCase):
    def setUp(self):
        draft = json.loads(PATH.read_text())
        self.story = draft["story"]["story_config"]
        self.rules = draft["rules"]
        self.sid = "last-dry-road-review-only"

    def load(self, sid):
        self.assertEqual(sid, self.sid)
        return copy.deepcopy(self.story), copy.deepcopy(self.rules)


    def test_portrayal_is_authored_scoped_and_non_mechanical(self):
        from age_runtime.mythos import projections
        with patch.object(mythos, "load", self.load):
            state = mythos.initial(self.sid, 17)
            original = copy.deepcopy(state)
            for compact in (False, True):
                packet = mythos.gm_context(state, compact=compact)
                participants = packet["referee"]["participants"]
                mercer = next(p for p in participants if p["id"] == "foreperson")
                self.assertIn("Paragraph Packing", packet["rendering_contract"]["instruction"])
                self.assertIn("dialogue attribution", packet["rendering_contract"]["instruction"])
                self.assertIn("physical", mercer["portrayal"])
                self.assertIn("speech", mercer["portrayal"])
                self.assertFalse(any(p["id"] == "daughter" for p in participants))
                self.assertNotIn("portrayal", json.dumps(packet["player_surface"]))
            self.assertNotIn("portrayal", json.dumps(mythos.view(state)))
            self.assertEqual(state, original)
            profile = projections.npc_portrayal(self.story, "Thomas Mercer")
            profile["portrayal"]["physical"] = "changed"
            self.assertNotEqual(projections.npc_portrayal(self.story, "Thomas Mercer"), profile)
            self.assertEqual(projections.npc_portrayal(self.story, "unprofiled"), {})
            state = mythos.step(state, "move:High Road Refuge")
            packet = mythos.gm_context(state, compact=True)
            alice = next(p for p in packet["referee"]["participants"] if p["id"] == "daughter")
            self.assertIn("behavior", alice["portrayal"])
            mythos.verify(state)

    def test_curated_profiles_derive_and_match_bound_fixtures(self):
        from age_runtime.core import dxd_character
        fixtures = json.loads(PATH.with_name("last-dry-road-characters.json").read_text())["profiles"]
        for key, profile in fixtures.items():
            with self.subTest(profile=key):
                derived = dxd_character.derive(profile["attributes"], profile["body"])
                critical = dxd_character.CRITICAL[profile["body"]["trade"]]
                self.assertEqual(derived["attributes"]["ZED"],
                                 max(profile["body"]["attribute_rolls"][k] for k in critical))
                if key in self.rules["npcs"]:
                    self.assertEqual(self.rules["dxd"]["body_profiles"][key], profile["body"])
                    self.assertEqual(self.rules["dxd"]["npc_attributes"][key], profile["attributes"])

    def test_spectacle_is_independent_and_locally_observable(self):
        with patch.object(mythos, "load", self.load):
            state = mythos.initial(self.sid, 17)
            state = mythos.step(state, "wait:120")
            self.assertIn("coast_exposed", state["flags"])
            self.assertNotIn("coast_extent_observed", state["flags"])
            self.assertFalse(any("bands of translucent" in x for x in state["observations"]))
            state = mythos.step(state, "observe_exposed_coast")
            self.assertIn("coast_extent_observed", state["flags"])
            state = mythos.step(state, "meet_alice")
            state = mythos.step(state, "share_coast_observation")
            self.assertIn("alice_coast_discussed", state["flags"])
            self.assertNotIn("mercer_coast_warned", state["flags"])
            state = mythos.step(state, "warn_mercer_coast")
            self.assertIn("mercer_coast_warned", state["flags"])
            self.assertNotIn("drainage_restored", state["flags"])
            state = mythos.step(state, "move:High Road Refuge")
            self.assert_terminal(state, {"coast_extent_observed": True,
                                         "mercer_coast_warned": True,
                                         "drainage_restored": False})

    def test_daughter_is_independent_not_an_automatic_reunion(self):
        with patch.object(mythos, "load", self.load):
            state = mythos.initial(self.sid, 17)
            self.assertEqual(state["npcs"]["daughter"]["location"], "High Road Refuge")
            self.assertEqual(state["npcs"]["resident"]["location"], "Workers' Row")
            self.assertEqual(state["npcs"]["daughter"]["concerns"]["min_stress"], 0)
            state = mythos.step(state, "confirm_alice_location")
            self.assertIn("alice_location_confirmed", state["flags"])
            self.assertNotIn("edith_arrival_confirmed", state["flags"])
            state = mythos.establish_step(state, {"npc_travel": {
                "npc": "daughter", "destination": "Workers' Row",
                "basis": "Alice independently decides to look for her mother."}})
            state = mythos.step(state, "wait:60")
            self.assertEqual(state["npcs"]["daughter"]["location"], "Workers' Row")
            self.assertEqual(state["npcs"]["resident"]["location"], "Workers' Row")
            self.assertNotIn("edith_arrival_confirmed", state["flags"])
            self.assertNotIn("meet_alice", {a["id"] for a in mythos.options(state, self.rules)})
            mythos.verify(state)


    def test_participatory_mat_release_and_prevention(self):
        with patch.object(mythos, "load", self.load):
            for seed in range(1, 41):
                start = mythos.initial(self.sid, seed)
                start = mythos.step(start, "consult_mercer")
                start = mythos.step(start, "move:High Road Refuge")
                # 08:40 at refuge; advance to 10:30 without moving.
                for action in ("wait:60", "wait:30", "wait:10", "wait:10"):
                    start = mythos.step(start, action)
                self.assertEqual(start["time"], "1927-10-24T10:30:00")
                start = mythos.step(start, "inspect_landing_mat")
                secured = mythos.step(start, "secure_landing_mat")
                if "mat_secured" in secured["flags"]:
                    break
            else:
                self.fail("no successful securing in bounded seed search")
            early = mythos.step(start, "release_landing_mat")
            self.assertIn("mat_released_early", early["flags"])
            self.assertNotIn("landing_obstructed", early["flags"])
            early = mythos.step(early, "prepare_alternate_delivery")
            self.assertNotIn("landing_obstructed", early["flags"])
            early = mythos.step(early, "wait:30")
            self.assertIn("landing_obstructed", early["flags"])
            early = mythos.step(early, "inspect_landing_aftermath")
            self.assert_terminal(early, {"mat_released_early": True,
                                         "mat_secured": False,
                                         "landing_loss_observed": True,
                                         "alternate_delivery_prepared": True})
            natural = mythos.step(start, "wait:120")
            self.assertIn("mat_released", natural["flags"])
            self.assertIn("landing_obstructed", natural["flags"])
            self.assertNotIn("mat_released_early", natural["flags"])
            self.assert_terminal(natural, {"mat_secured": False,
                                            "mat_released_early": False,
                                            "landing_loss_observed": False})
            secured = mythos.step(secured, "wait:120")
            self.assertNotIn("mat_released", secured["flags"])
            self.assertNotIn("landing_obstructed", secured["flags"])
            self.assert_terminal(secured, {"mat_secured": True,
                                            "mat_released_early": False,
                                            "landing_loss_observed": False})

    def test_route_loss_and_dry_alternative(self):
        config = self.rules["spatial"]
        spatial.validate(config, self.rules["locations"])
        before = spatial.route(config, "Workers' Row", "Station Yard",
                               self.rules["start"], [])
        after = spatial.route(config, "Workers' Row", "Station Yard",
                              self.rules["start"], ["low_route_closed"])
        self.assertEqual(before["seconds"], 600)
        self.assertEqual(after["nodes"], ["Workers' Row", "High Road Refuge", "Station Yard"])
        self.assertEqual(after["seconds"], 3600)

    def test_native_profiles_and_independent_arrival(self):
        with patch.object(mythos, "load", self.load):
            state = mythos.initial(self.sid, 17)
            self.assertEqual(state["dxd"]["concerns"]["min_stress"], 2)
            for npc, floor in (("foreperson", 2), ("assistant", 1), ("resident", 2)):
                self.assertEqual(state["npcs"][npc]["concerns"]["min_stress"], floor)
            state = mythos.step(state, "ask_edith")
            # Edith's own stated objective, not automatic agreement or rescue.
            request = {"npc_travel": {"npc": "resident", "destination": "High Road Refuge",
                        "basis": "Edith independently decides to seek high ground."}}
            traveling = mythos.establish_step(state, request)
            self.assertEqual(traveling["npcs"]["resident"]["location"], "Workers' Row")
            self.assertEqual(traveling["npc_travel"][-1]["status"], "traveling")
            self.assertNotIn("edith_arrival_confirmed", traveling["flags"])
            after = mythos.step(traveling, "move:High Road Refuge")
            self.assertEqual(after["npc_travel"][-1]["status"], "completed")
            self.assertEqual(after["npcs"]["resident"]["location"], "High Road Refuge")
            self.assertNotIn("edith_arrival_confirmed", after["flags"])
            confirmed = mythos.step(after, "confirm_edith_arrival")
            self.assertIn("edith_arrival_confirmed", confirmed["flags"])
            self.assertNotIn("household_departure_agreed", confirmed["flags"])
            mythos.verify(confirmed)

    def test_unrestored_road_closes_at_crossing_boundary(self):
        with patch.object(mythos, "load", self.load):
            state = mythos.initial(self.sid, 17)
            for action in ("wait:120", "wait:60", "wait:30",
                           "wait:10", "wait:10"):
                state = mythos.step(state, action)
            self.assertEqual(state["time"], "1927-10-24T11:50:00")
            state = mythos.step(state, "move:Workers' Row")
            self.assertEqual(state["time"], "1927-10-24T12:00:00")
            self.assertIn("low_route_closed", state["flags"])
            self.assertEqual(state["location"], "Station Yard")
            self.assertEqual(state["last_result"]["interrupted"], "route_closed")
            route = next(a["route"] for a in mythos.options(state, self.rules)
                         if a["id"] == "move:Workers' Row")
            self.assertEqual(route["seconds"], 3600)
            mythos.verify(state)

    def test_early_clearance_preserves_road(self):
        with patch.object(mythos, "load", self.load):
            for seed in range(1, 41):
                state = mythos.initial(self.sid, seed)
                state = mythos.step(state, "consult_mercer")
                state = mythos.step(state, "inspect_intake")
                state = mythos.step(state, "clear_intake")
                if "drainage_restored" in state["flags"]:
                    break
            else:
                self.fail("no successful clearance in bounded seed search")
            for _ in range(3):
                state = mythos.step(state, "wait:120")
            self.assertNotIn("low_route_closed", state["flags"])
            self.assertIn("coast_exposed", state["flags"])
            state = mythos.step(state, "move:Station Yard")
            route = next(a["route"] for a in mythos.options(state, self.rules)
                         if a["id"] == "move:Workers' Row")
            self.assertEqual(route["seconds"], 600)
            state = mythos.step(state, "move:High Road Refuge")
            self.assert_terminal(state, {"drainage_restored": True,
                                         "low_route_closed": False,
                                         "edith_arrival_confirmed": False,
                                         "household_departure_agreed": False})

    def test_completed_edge_survives_later_closure(self):
        with patch.object(mythos, "load", self.load):
            state = mythos.initial(self.sid, 17)
            state = mythos.step(state, "move:Intake Platform")
            for action in ("wait:120", "wait:60", "wait:30", "wait:10", "wait:10"):
                state = mythos.step(state, action)
            self.assertEqual(state["time"], "1927-10-24T11:55:00")
            state = mythos.step(state, "move:Workers' Row")
            self.assertEqual(state["time"], "1927-10-24T12:00:00")
            self.assertEqual(state["location"], "Station Yard")
            self.assertEqual(state["last_result"]["interrupted"], "route_closed")
            self.assertEqual(state["last_result"]["transition"]["nodes"],
                             ["Intake Platform", "Station Yard"])
            self.assertEqual(state["last_result"]["transition"]["seconds"], 300)
            mythos.verify(state)

    def test_environmental_context_is_private_and_rebuildable(self):
        from contextlib import closing
        from age_runtime.mythos import narrative_memory
        with patch.object(mythos, "load", self.load):
            state = mythos.initial(self.sid, 17)
            for action in ("wait:120", "wait:120"):
                state = mythos.step(state, action)
            before = copy.deepcopy(state)
            public = mythos.view(state, full_history=True)
            with closing(narrative_memory.open_index(
                    state, public, mythos.digest(state), rules=self.rules)) as db:
                records = narrative_memory.retrieve(db, scope="gm", event_clock="route_loss")
                clock = next(r["data"] for r in records if r["kind"] == "environment_clock")
                self.assertTrue(clock["resolved"])
                self.assertFalse(clock["eligible_now"])
                self.assertEqual(clock["marks"], 4)
                self.assertEqual(clock["history"][-1]["at"], "1927-10-24T12:00:00")
                routes = [r["data"] for r in records if r["kind"] == "environment_route"]
                self.assertEqual(len(routes), 2)
                self.assertTrue(all(not r["available_for_pc_now"] for r in routes))
                self.assertFalse(narrative_memory.retrieve(db, scope="player", kind="environment_clock"))
                with self.assertRaises(ValueError):
                    narrative_memory.retrieve(db, scope="player", event_clock="route_loss")
                context = narrative_memory.contextual(db, state, [])
                self.assertTrue(any(r["kind"] == "environment_clock"
                                    for r in context["private_continuity"]))
                self.assertFalse(any(r["kind"].startswith("environment_")
                                     for r in context["player_recollections"]))
            self.assertEqual(state, before)
            mythos.verify(state)

    def test_optional_shock_and_safe_recovery(self):
        with patch.object(mythos, "load", self.load):
            for seed in range(1, 41):
                state = mythos.initial(self.sid, seed)
                state = mythos.step(state, "inspect_intake")
                state = mythos.step(state, "wait:60")
                # Ordinary distant animal observation is not itself a Morale event.
                state = mythos.step(state, "observe_forager")
                self.assertFalse(state["dxd"]["morale"]["events"])
                before = state["dxd"]["concerns"]["stress"]
                state = mythos.step(state, "observe_intake_response")
                self.assertIn("pending_morale", state)
                self.assertIn("intake_response_observed", state["flags"])
                self.assertFalse(mythos.options(state, self.rules))
                state = mythos.narrative_step(state, {
                    "kind": "resolve_morale", "dice": {"favor": 0, "drama": 0}})
                event = state["dxd"]["morale"]["events"][-1]
                self.assertEqual((event["kind"], event["trigger"]), ("shock", "surprise"))
                if not event["passed"] and state["dxd"]["concerns"]["stress"] > before:
                    break
            else:
                self.fail("no failed Shock with increased Stress in bounded seed search")
            stressed = state["dxd"]["concerns"]["stress"]
            self.assertEqual(state["dxd"]["morale"]["fear"], 0)
            state = mythos.step(state, "rest_high")
            self.assertLess(state["dxd"]["concerns"]["stress"], stressed)
            self.assertGreaterEqual(state["dxd"]["concerns"]["stress"], 2)
            self.assertIn("intake_response_observed", state["flags"])
            mythos.verify(state)

    def test_voluntary_support_and_assuaging_preserve_intrinsic_floor(self):
        with patch.object(mythos, "load", self.load):
            for seed in range(1, 41):
                state = mythos.initial(self.sid, seed)
                state = mythos.step(state, "inspect_intake")
                state = mythos.step(state, "wait:60")
                state = mythos.step(state, "observe_intake_response")
                state = mythos.narrative_step(state, {
                    "kind": "resolve_morale", "dice": {"favor": 0, "drama": 0}})
                if state["dxd"]["concerns"]["stress"] >= 5:
                    break
            else:
                self.fail("no eligible stressed protagonist in bounded seed search")
            old = state["dxd"]["concerns"]["stress"]
            traits = copy.deepcopy(state["dxd"]["traits"])
            self.assertNotIn("accept_mercer_support", state["used"])
            after = mythos.step(state, "accept_mercer_support")
            support = after["last_result"]["ameliorative"]
            self.assertEqual(support["source"], "foreperson")
            self.assertEqual(support["duration_index"], 3)
            self.assertEqual(support["stress_removed"], 3)
            self.assertEqual(after["dxd"]["concerns"]["stress"], old - 3)
            self.assertEqual(after["dxd"]["concerns"]["min_stress"], 2)
            self.assertEqual(after["dxd"]["traits"], traits)
            self.assertFalse(any(a["id"] == "accept_mercer_support"
                                 for a in mythos.options(after, self.rules)))
            recovered = mythos.step(after, "assuage_high")
            self.assertLessEqual(recovered["dxd"]["concerns"]["stress"], old - 3)
            self.assertGreaterEqual(recovered["dxd"]["concerns"]["stress"], 2)
            mythos.verify(recovered)

    def test_ameliorative_configuration_rejects_unowned_skill(self):
        rules = copy.deepcopy(self.rules)
        action = next(a for a in rules["actions"] if a["id"] == "accept_mercer_support")
        action["ameliorative"]["skill"] = "Banter"
        from age_runtime.mythos import morale_support
        with self.assertRaises(ValueError):
            morale_support.validate_recovery(rules)


def relief_candidate():
    """Review-only materialization; freeze a full story/rules pair before admission."""
    draft = json.loads(PATH.read_text())
    story, rules = draft["story"]["story_config"], draft["rules"]
    variant = json.loads(PATH.with_name("last-dry-road-relief.json").read_text())
    if story["version"] != variant["base_version"]:
        raise ValueError("relief review inputs require reconciliation with base version")
    profile = json.loads(PATH.with_name("last-dry-road-characters.json").read_text())["profiles"][variant["profile"]]
    story["version"] += "-relief"
    story["protagonist"] = variant["protagonist"]
    story["dramatic_guidance"]["pivoton"] = "Support voluntary assistance, investigation, withdrawal and changed priorities; do not prescribe guilt or heroism."
    rules["opening"] = variant["opening"]
    rules["start_location"] = variant["start_location"]
    rules["scene"]["initial_frame"] = variant["initial_frame"]
    cfg = rules["dxd"]
    cfg["attributes"] = profile["attributes"]
    cfg["skills"] = profile["profile"]["proficiencies"]["skills"]
    cfg["traits"] = profile["profile"]["proficiencies"]["traits"]
    cfg["body_profiles"]["pc"] = profile["body"]
    cfg["character_profiles"]["pc"] = profile["profile"]
    cfg["character_profiles"]["pc"]["intrinsics"]["attribute_profile"] = "pc"
    cfg["character_profiles"]["pc"]["properties"]["body_profile"] = "pc"
    rules["actions"] = [a for a in rules["actions"] if a["id"] not in variant["remove_actions"]] + variant["add_actions"]
    for guard in variant["edge_requires"]:
        edge = next(e for e in rules["spatial"]["edges"] if (e["from"], e["to"]) == (guard["from"], guard["to"]))
        edge["requires_flags"] = guard["requires_flags"]
    return story, rules


class LastDryRoadReliefTests(TerminalRehearsalMixin, unittest.TestCase):
    def setUp(self):
        self.story, self.rules = relief_candidate()
        self.sid = "last-dry-road-relief-review-only"

    def load(self, sid):
        self.assertEqual(sid, self.sid)
        return copy.deepcopy(self.story), copy.deepcopy(self.rules)

    def test_role_access_and_native_capability(self):
        with patch.object(mythos, "load", self.load):
            state = mythos.initial(self.sid, 17)
            self.assertEqual(state["location"], "High Road Refuge")
            self.assertEqual(state["inventory"], ["First aid supplies"])
            self.assertEqual(state["dxd"]["skills"]["Medic > First aid"], 2)
            self.assertEqual(state["dxd"]["skills"]["Persuade"], 2)
            self.assertNotIn("Craft > Pump maintenance", state["dxd"]["skills"])
            self.assertEqual(state["dxd"]["concerns"]["min_stress"], 1)
            self.assertNotIn("[Selfless > Residents]", state["dxd"]["traits"])
            ids = {a["id"] for a in mythos.options(state, self.rules)}
            self.assertFalse(ids & {"clear_intake", "consult_mercer", "inspect_intake",
                                    "relief_inspect_intake", "move:Intake Platform"})
            before = copy.deepcopy(state)
            with self.assertRaises(ValueError):
                mythos.step(state, "clear_intake")
            self.assertEqual(state, before)
            state = mythos.step(state, "ask_mercer_relief_access")
            self.assertIn("relief_station_briefed", state["flags"])
            self.assertNotIn("repair_authorized", state["flags"])
            state = mythos.step(state, "relief_inspect_intake")
            self.assertIn("obstruction_seen", state["flags"])
            self.assertNotIn("drainage_restored", state["flags"])
            mythos.verify(state)

    def test_practical_preparation_is_not_rescue(self):
        with patch.object(mythos, "load", self.load):
            for seed in range(1, 41):
                state = mythos.initial(self.sid, seed)
                state = mythos.step(state, "prepare_refuge")
                state = mythos.step(state, "ask_edith")
                state = mythos.step(state, "assist_household")
                if "household_departure_agreed" in state["flags"]:
                    break
            else:
                self.fail("no agreement in bounded seed search")
            self.assertIn("relationship_changes", state)
            self.assertTrue(any(r["npc"] == "resident" for r in state["relationship_changes"]) or state["dxd"]["tests"][-1]["result"]["margin"] == 0)
            state = mythos.step(state, "help_edith_prepare")
            self.assertIn("relief_supplies_prepared", state["flags"])
            self.assertIn("edith_belongings_prepared", state["flags"])
            self.assertEqual(state["npcs"]["resident"]["location"], "Workers' Row")
            self.assertNotIn("edith_arrival_confirmed", state["flags"])
            self.assertNotIn("drainage_restored", state["flags"])
            mythos.verify(state)


    def test_actual_exchange_preparation_and_independent_departure(self):
        from age_runtime.mythos import agreements
        with patch.object(mythos, "load", self.load):
            for seed in range(1, 41):
                state = mythos.initial(self.sid, seed)
                state = mythos.step(state, "ask_edith")
                # Contextual Discipline is appropriate when the declared method relies on composure; stakes and consent remain unchanged.
                request = {"action": "assist_household", "approach": "practical_reassurance",
                           "intent": "Stay calm and discuss manageable steps with Edith rather than pressure her."}
                state = mythos.step(state, request["action"], request)
                if "household_departure_agreed" in state["flags"]:
                    break
            else:
                self.fail("no agreement in bounded seed search")
            for speaker, claim in (("pc", "I can help prepare your belongings."),
                                   ("resident", "Yes, please help me get them ready.")):
                state = mythos.dialogue_step(state, {"npc": "resident", "speaker": speaker,
                    "claim": claim, "stance": "unstated" if speaker == "pc" else "believes",
                    "intent": "unstated" if speaker == "pc" else "sincere"})
            state = mythos.establish_step(state, {"agreement": {
                "operation": "create", "id": "agr:belongings", "kind": "commitment",
                "npc": "resident", "issuer": "pc", "terms": "Help prepare Edith's belongings.",
                "condition": None, "claim_ids": [1, 2]}})
            state = mythos.step(state, "help_edith_prepare")
            self.assertEqual(agreements.project(state)["agr:belongings"]["status"], "active")
            for speaker, claim in (("pc", "The belongings are ready."),
                                   ("resident", "Thank you, that is what I needed.")):
                state = mythos.dialogue_step(state, {"npc": "resident", "speaker": speaker,
                    "claim": claim, "stance": "unstated" if speaker == "pc" else "believes",
                    "intent": "unstated" if speaker == "pc" else "sincere"})
            state = mythos.establish_step(state, {"agreement": {
                "operation": "resolve", "id": "agr:belongings", "status": "fulfilled",
                "claim_ids": [3, 4]}})
            self.assertEqual(agreements.project(state)["agr:belongings"]["status"], "fulfilled")
            self.assertEqual(state["npcs"]["resident"]["location"], "Workers' Row")
            self.assertNotIn("edith_arrival_confirmed", state["flags"])
            state = mythos.dialogue_step(state, {"npc": "resident", "speaker": "resident",
                "claim": "I am worried about my daughter, but I will take the high road now.",
                "stance": "believes", "intent": "sincere"})
            # The GM adjudicates actual NPC distress from this exchange, not PC guilt.
            before = state["npcs"]["resident"]["concerns"]["stress"]
            pc_before = state["dxd"]["concerns"]["stress"]
            state = mythos.establish_step(state, {"emotion": {"id": "emo:departure_worry",
                "npc": "resident", "claim_ids": [5], "emotion": "Worry",
                "intensity": "elevated", "expression": "Edith speaks anxiously about her daughter.",
                "cause": "Uncertainty about her daughter's whereabouts during departure.",
                "stress": {"resident": "minor"}}})
            self.assertEqual(state["npcs"]["resident"]["concerns"]["stress"], before + 1)
            self.assertEqual(state["dxd"]["concerns"]["stress"], pc_before)
            state = mythos.establish_step(state, {"npc_travel": {
                "npc": "resident", "destination": "High Road Refuge",
                "basis": "Edith explicitly decides to take the high road."}})
            self.assertEqual(state["npc_travel"][-1]["status"], "traveling")
            state = mythos.step(state, "move:High Road Refuge")
            self.assertEqual(state["npc_travel"][-1]["status"], "completed")
            state = mythos.step(state, "confirm_edith_arrival")
            self.assertIn("edith_arrival_confirmed", state["flags"])
            self.assertNotIn("drainage_restored", state["flags"])
            while state["time"] < "1927-10-24T12:00:00":
                state = mythos.step(state, "wait:30")
            self.assert_terminal(state, {"drainage_restored": False,
                                         "low_route_closed": True,
                                         "edith_arrival_confirmed": True,
                                         "edith_belongings_prepared": True,
                                         "household_departure_agreed": True})

    def test_non_menu_local_survey_and_rejected_intent(self):
        with patch.object(mythos, "load", self.load):
            state = mythos.initial(self.sid, 17)
            request = {"action": "local:survey:High Road Refuge", "approach": "survey",
                       "intent": "Walk around the refuge and observe the approach before helping anyone."}
            self.assertNotIn(request["action"], {a["id"] for a in mythos.options(state, self.rules)})
            state = mythos.step(state, request["action"], request)
            self.assertEqual(state["local_records"][-1]["established"], "local_route_observation")
            self.assertEqual(state["discoveries"], [])
            self.assertEqual(state["time"], "1927-10-24T08:10:00")
            before = copy.deepcopy(state)
            impossible = {"action": "local:survey:Intake Platform", "approach": "survey",
                          "intent": "Survey the restricted intake from here."}
            with self.assertRaises(ValueError):
                mythos.step(state, impossible["action"], impossible)
            self.assertEqual(state, before)
            for _ in range(2):
                state = mythos.step(state, "wait:120")
            self.assertIn("low_route_closed", state["flags"])
            state = mythos.step(state, "move:Station Yard")
            route = next(a["route"] for a in mythos.options(state, self.rules)
                         if a["id"] == "move:Workers' Row")
            self.assertEqual(route["seconds"], 3600)
            state = mythos.step(state, "move:High Road Refuge")
            self.assert_terminal(state, {"drainage_restored": False,
                                         "low_route_closed": True,
                                         "edith_arrival_confirmed": False,
                                         "edith_belongings_prepared": False,
                                         "household_departure_agreed": False})

    def test_late_relief_preparation_after_independent_landing_loss(self):
        with patch.object(mythos, "load", self.load):
            state = mythos.initial(self.sid, 17)
            for action in ("wait:120", "wait:30", "inspect_landing_mat", "wait:120"):
                state = mythos.step(state, action)
            self.assertIn("mat_released", state["flags"])
            self.assertIn("landing_obstructed", state["flags"])
            self.assertNotIn("mat_released_early", state["flags"])
            self.assertNotIn("alternate_delivery_prepared", state["flags"])
            self.assertNotIn("repair_authorized", state["flags"])
            state = mythos.step(state, "inspect_landing_aftermath")
            state = mythos.step(state, "prepare_alternate_delivery")
            self.assertIn("landing_obstructed", state["flags"])
            self.assertIn("low_route_closed", state["flags"])
            self.assert_terminal(state, {"alternate_delivery_prepared": True,
                                         "landing_loss_observed": True,
                                         "mat_secured": False,
                                         "drainage_restored": False,
                                         "edith_arrival_confirmed": False})

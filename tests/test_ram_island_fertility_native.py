"""Native catalog, separate counterpart, matched masked controls and dispatch fixture."""
import json
import tempfile
import unittest
from pathlib import Path

from age_runtime.core.scenario_profile import profile
from age_runtime.core import dxd_character
from age_runtime.mythos import (mythos, dramatic_pools, dramatic_control,
                                private_pacing, creative_exchange, pacing)

FERTILE = "ram-island-fertile-dxd-private-pacing"
CONTROL = "ram-island-revised-dxd-private-pacing"
LEGACY = "ram-island-revised-s24-dxd-responsive"


class RamIslandFertilityTests(unittest.TestCase):
    def test_authored_intervals_and_counterpart_duration(self):
        for sid in (CONTROL, FERTILE):
            _, rules = mythos.load(sid)
            for action in rules["actions"]:
                with self.subTest(scenario=sid, action=action["id"]):
                    self.assertIn(action.get("interval_seconds", 600), pacing.INTERVALS)
        _, rules = mythos.load(FERTILE)
        action = next(a for a in rules["actions"] if a["id"] == "meet_counterpart")
        self.assertEqual(pacing.duration(action), 300)
        self.assertEqual(action["interval_seconds"], 600)

    def test_counterpart_affinity_matches_original_service_rolls(self):
        _, rules = mythos.load(FERTILE)
        body = rules["dxd"]["body_profiles"]["counterpart"]
        rolls = body["attribute_rolls"]
        self.assertEqual(body["affinity"], "KNO")
        self.assertEqual(rolls[body["affinity"]],
                         max(rolls[k] for k in dxd_character.CRITICAL[body["trade"]]))
        dxd_character.derive(rules["dxd"]["npc_attributes"]["counterpart"], body,
                             affinity_optional=True)

    def test_matched_native_baselines_and_counterpart(self):
        old_story, old_rules = mythos.load(CONTROL)
        legacy_story, legacy_rules = mythos.load(LEGACY)
        story, rules = mythos.load(FERTILE)
        self.assertEqual(old_story, legacy_story)
        self.assertEqual(old_rules, legacy_rules | {"pacing": {"private": True}})
        self.assertEqual(rules["pacing"], old_rules["pacing"])
        for key in ("start", "end", "events", "event_clocks",
                    "clock_response_windows", "injury_accounting",
                    "native_injury", "native_injury_lifecycle", "native_hitpoints"):
            self.assertEqual(rules[key], old_rules[key])
        self.assertEqual(rules["dxd"]["body_profiles"]["pc"],
                         old_rules["dxd"]["body_profiles"]["pc"])
        self.assertEqual(dramatic_pools.manifest_for(FERTILE)["layers"],
                         dramatic_pools.manifest_for(CONTROL)["layers"])
        self.assertEqual(dramatic_pools.major_ids(CONTROL), {"matteo", "keeper", "clerk"})
        self.assertEqual(dramatic_pools.major_ids(FERTILE),
                         {"matteo", "keeper", "clerk", "counterpart"})
        state = mythos.initial(FERTILE, 41)
        self.assertEqual(state["npcs"]["counterpart"]["location"], "Landing")
        self.assertEqual(state["npcs"]["counterpart"]["name"], "Other Keeper")
        self.assertEqual(state["npcs"]["keeper"]["name"], "Alistair Ward")
        self.assertEqual(state["relationships"]["counterpart"], 0)
        self.assertNotIn("tender_approaching", state["flags"])
        self.assertEqual(state["npcs"]["counterpart"]["encounters"], 0)
        self.assertNotIn("counterpart", mythos.initial(CONTROL, 41)["npcs"])
        public = json.dumps(mythos.view(state))
        self.assertNotIn("fertility_truth", public)
        self.assertNotIn(state["npcs"]["counterpart"]["secret"], public)
        for compact in (False, True):
            packet = mythos.gm_context(state, compact=compact)
            actors = {p["id"]: p for p in packet["referee"]["participants"]}
            self.assertIn("counterpart", actors)
            self.assertEqual(packet["referee"]["dramatic_guidance"], story["dramatic_guidance"])
            self.assertNotIn("fertility_truth", json.dumps(packet["player_surface"]))
            control_packet = mythos.gm_context(mythos.initial(CONTROL, 41), compact=compact)
            self.assertEqual(control_packet["referee"]["dramatic_guidance"], old_story["dramatic_guidance"])
            legacy_packet = mythos.gm_context(mythos.initial(LEGACY, 41), compact=compact)
            self.assertNotIn("dramatic_guidance", legacy_packet["referee"])
        met = mythos.step(state, "meet_counterpart")
        self.assertEqual(met["time"], "1926-08-28T08:05:00")
        self.assertEqual(met["pacing"]["interval_seconds"], 600)
        self.assertIn("counterpart_met", met["flags"])
        self.assertEqual(met["npcs"]["counterpart"]["encounters"], 1)
        self.assertEqual(met["npcs"]["keeper"]["encounters"], 0)
        mythos.verify(met)
        left = mythos.step(met, "depart")
        self.assertIsNotNone(left["ending"])
        self.assertTrue(left["ending"]["counterpart_met"])
        mythos.verify(left)
        self.assertNotIn("dramatic_guidance", mythos.gm_context(left)["referee"])
        # An immediate departure is still legitimate; no mandatory identity quest.
        early = mythos.step(state, "depart")
        self.assertIsNotNone(early["ending"])
        self.assertFalse(early["ending"]["counterpart_met"])
        mythos.verify(early)

    def test_private_pacing_and_actual_transport_callback(self):
        for sid in (CONTROL, FERTILE):
            with self.subTest(scenario=sid), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "session.json"
                pacing_db = Path(directory) / "pacing.sqlite"
                hooks_db = Path(directory) / "hooks.sqlite"
                mythos.start(sid, path, 41)
                private_pacing.provision(path, pacing_db, target=None)
                self.assertEqual(private_pacing.completion_status(path, pacing_db), private_pacing.NO)
                for packet in (mythos.inspect(path), mythos.inspect_gm(path),
                               mythos.inspect_gm(path, compact=True), profile("mythos", sid)):
                    for private in ("target_spotlights", "remaining_spotlights", "completed_spotlights"):
                        self.assertNotIn(private, json.dumps(packet))
                manifest = dramatic_pools.manifest_for(sid)
                ids = sorted(i for group in manifest["layers"].values() for i in group)
                # Synthetic storage/transport fixture only, NOT actual scene eligibility.
                review = {a: ids for a in dramatic_pools.major_ids(sid) | {"pc"}}
                self.assertEqual(dramatic_control.provision(path, hooks_db, review), {})
                for i in range(4):
                    for req in ({"kind": "open", "id": f"fixture_{i}", "label": "Fixture"},
                                {"kind": "complete", "id": f"fixture_{i}"}):
                        mythos.narrative(path, req, mythos.digest(mythos.read(path)))
                dramatic_control.synchronize(path, hooks_db, review)
                packet = mythos.inspect_gm(path, compact=True)
                self.assertIn("dramatic_guidance", packet["referee"])
                baseline = [{"role": "system", "content": json.dumps(packet)},
                            {"role": "user", "content": "Fixture continuation"}]
                sent = []
                before = path.read_bytes()
                def transport(messages):
                    sent.append(messages)
                    return "fixture response"
                result = creative_exchange.dispatch(path, baseline, transport,
                                                    policy="combined", sidecar=hooks_db)
                self.assertEqual(result["response"], "fixture response")
                self.assertIsNotNone(result["offer_id"])
                selected = dramatic_control.gm_offer(path, hooks_db, "request")
                self.assertEqual(result["offer_id"], selected["offer_id"])
                self.assertEqual(sent[0][0], baseline[0])
                content = sent[0][1]["content"]
                self.assertIn(json.dumps(selected["event"], ensure_ascii=False), content)
                self.assertNotIn(result["offer_id"], content)
                self.assertNotIn("target_spotlights", content)
                self.assertEqual(sent[0][-1], baseline[-1])
                self.assertEqual(path.read_bytes(), before)
                mythos.verify(mythos.read(path))
                self.assertEqual(private_pacing.completion_status(path, pacing_db), private_pacing.NO)


if __name__ == "__main__":
    unittest.main()

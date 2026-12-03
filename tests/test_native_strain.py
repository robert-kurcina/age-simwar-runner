"""Source-backed active exertion and hostile exposure; no new persisted clock."""
import copy
import unittest
from datetime import datetime, timedelta
from age_runtime.core import dxd_conditions
from age_runtime.mythos import mythos, native_adjudication

SID = "boothbay-integrated-s36-dxd-cumulative"


def prepare(seed=42, sid=SID):
    state = mythos.initial(sid, seed)
    return mythos.establish_step(state, {"gm_fact": {
        "id": "fact:rescue", "description": "A volunteer is trapped in the damaged landing.",
        "basis": "Controlled pressure fixture", "location": state["location"], "known_by": ["pc"]}})


def request(**extra):
    return {"kind": "native_adjudication", "fact": "fact:rescue", "basis": "Accepted continuous hazardous work",
            "stakes": "Strenuous rescue under sustained pressure", "seconds": 60, "resolution": "test",
            "test": {"attribute": "STR", "tn": 7, "significance": "important", "decision": True},
            "dice": {"favor": 0, "drama": 0}, "strain": {"exertion": True, "stress_interval_seconds": 60}, **extra}


class NativeStrainTests(unittest.TestCase):
    def test_strain_before_test_and_replay(self):
        state = prepare()
        before = copy.deepcopy(state)
        result = mythos.narrative_step(state, request())
        receipt = result["last_result"]["strain"]
        self.assertEqual(receipt["elapsed_seconds"], 60)
        self.assertEqual(len(receipt["fatigue_dice"]), 6)
        self.assertEqual(receipt["fatigue"], sum(receipt["fatigue_dice"]))
        self.assertEqual(receipt["stress"], 1)
        concerns = result["dxd"]["concerns"]
        self.assertEqual(concerns["fatigue"], receipt["fatigue"])
        self.assertEqual(concerns["weariness"], dxd_conditions.degrees(concerns)["fatigue"])
        self.assertGreaterEqual(result["dxd"]["tests"][-1]["components"]["condition_penalty_dice"], 1)
        self.assertEqual(state, before)
        mythos.verify(result)
        with self.assertRaises(ValueError):
            mythos.narrative_step(result, request())

    def test_success_also_incurred_strain(self):
        outcomes = set()
        for seed in range(1, 25):
            state = prepare(seed)
            result = mythos.narrative_step(state, request())
            outcomes.add(result["last_result"]["success"])
            self.assertEqual(len(result["last_result"]["strain"]["fatigue_dice"]), 6)
            self.assertEqual(result["dxd"]["concerns"]["stress"], 1)
            mythos.verify(result)
            if len(outcomes) == 2:
                break
        self.assertEqual(outcomes, {True, False})

    def test_split_and_interruption_actual_elapsed(self):
        state = prepare()
        a, b = copy.deepcopy(state), copy.deepcopy(state)
        spec = request()["strain"]
        sa, sb = (native_adjudication.Strain(spec, "fixture") for _ in range(2))
        sa.advance(a["dxd"], 65)
        for span in (3, 27, 29, 6):
            sb.advance(b["dxd"], span)
        self.assertEqual(sa.receipt(), sb.receipt())
        self.assertEqual(a["dxd"]["concerns"], b["dxd"]["concerns"])
        # Synthetic dated visible interruption, exercising actual clock authority.
        _, rules = mythos.load(SID)
        rules["events"].append({"id": "fixture_notice", "at": (datetime.fromisoformat(state["time"]) + timedelta(seconds=65)).isoformat(),
                                 "observation": "A rescuer calls for everyone to stop.", "interrupt_activity": True})
        native_adjudication.execute(state, rules, request(seconds=120), mythos.activity_segment,
                                    mythos.resolve_dxd, mythos.ending_projection)
        result = state["last_result"]
        self.assertEqual(result["interrupted"], "event")
        self.assertEqual(result["elapsed_seconds"], 65)
        self.assertEqual(result["strain"]["elapsed_seconds"], 65)
        self.assertEqual(len(result["strain"]["fatigue_dice"]), 6)
        self.assertEqual(result["strain"]["stress"], 1)
        self.assertFalse(state["dxd"]["tests"])

    def test_exposure_recovery_and_guards(self):
        state = prepare()
        req = request(seconds=12*60, strain={"stress_interval_seconds": 60})
        for key in ("test", "dice"):
            del req[key]
        req.update(resolution="certain", exposure={})
        result = mythos.narrative_step(state, req)
        self.assertEqual(result["dxd"]["concerns"]["stress"], 12)
        self.assertEqual(dxd_conditions.degrees(result["dxd"]["concerns"])["stress"], 1)
        self.assertEqual(result["dxd"]["concerns"]["weariness"], 1)
        mythos.verify(result)
        # Actual authored quiet recovery, not arbitrary subtraction.
        rested = mythos.narrative_step(result, {"kind": "abstract_elapsed", "minutes": 10,
                                               "basis": "Accepted quiet interval", "accepted": True})
        self.assertEqual(rested["dxd"]["concerns"]["stress"], 12)
        mythos.verify(rested)
        safe = mythos.step(rested, "rest_room")
        self.assertEqual(safe["dxd"]["concerns"]["stress"], 0)
        mythos.verify(safe)
        for invalid in ({}, {"exertion": False}, {"stress_interval_seconds": 1}, {"stress_interval_seconds": True}):
            with self.assertRaises(ValueError):
                mythos.narrative_step(state, request(strain=invalid))
        for concern in ("fatigue", "stress"):
            with self.assertRaises(ValueError):
                mythos.narrative_step(state, request(on_failure={"concerns": {concern: 1}}))
        with self.assertRaises(ValueError):
            mythos.narrative_step(prepare(sid="boothbay-integrated-s36-extended"), request())
        self.assertEqual(state["dxd"]["concerns"]["stress"], 0)


    def test_additional_ap_cost_is_native_and_replayable(self):
        for kind in ("rushing", "hasty"):
            state = prepare()
            before = copy.deepcopy(state)
            req = request(seconds=5, strain={"additional_ap": kind})
            result = mythos.narrative_step(state, req)
            receipt = result["last_result"]["strain"]
            self.assertEqual(receipt["additional_ap"], kind)
            self.assertEqual(receipt["fatigue_dice"], [])
            self.assertIn(receipt["additional_ap_fatigue_die"], range(1, 7))
            self.assertEqual(receipt["fatigue"], receipt["additional_ap_fatigue_die"])
            self.assertEqual(result["dxd"]["concerns"]["fatigue"], receipt["fatigue"])
            self.assertEqual(receipt["stress"], 0)
            self.assertEqual(state, before)
            mythos.verify(result)

    def test_additional_ap_and_elapsed_exertion_are_independent(self):
        state = prepare()
        result = mythos.narrative_step(state, request(seconds=10,
            strain={"additional_ap": "rushing", "exertion": True}))
        receipt = result["last_result"]["strain"]
        self.assertEqual(len(receipt["fatigue_dice"]), 1)
        self.assertEqual(receipt["fatigue"],
                         sum(receipt["fatigue_dice"]) + receipt["additional_ap_fatigue_die"])
        self.assertEqual(result["dxd"]["concerns"]["fatigue"], receipt["fatigue"])
        mythos.verify(result)

    def test_additional_ap_once_and_interruption(self):
        state = prepare()
        strain = native_adjudication.Strain({"additional_ap": "hasty"}, "fixture")
        strain.start(state["dxd"])
        fatigue = state["dxd"]["concerns"]["fatigue"]
        strain.start(state["dxd"])
        strain.advance(state["dxd"], 2)
        strain.advance(state["dxd"], 3)
        self.assertEqual(state["dxd"]["concerns"]["fatigue"], fatigue)
        self.assertIsNone(strain.boundary())
        self.assertEqual(strain.receipt()["fatigue"], fatigue)

        state = prepare()
        _, rules = mythos.load(SID)
        rules["events"].append({"id": "fixture_stop",
            "at": (datetime.fromisoformat(state["time"]) + timedelta(seconds=3)).isoformat(),
            "observation": "The work is interrupted.", "interrupt_activity": True})
        native_adjudication.execute(state, rules, request(seconds=10,
            strain={"additional_ap": "rushing", "exertion": True}), mythos.activity_segment,
            mythos.resolve_dxd, mythos.ending_projection)
        result = state["last_result"]
        self.assertEqual(result["interrupted"], "event")
        self.assertEqual(result["strain"]["elapsed_seconds"], 3)
        self.assertEqual(result["strain"]["fatigue_dice"], [])
        self.assertEqual(result["strain"]["fatigue"], result["strain"]["additional_ap_fatigue_die"])
        self.assertFalse(state["dxd"]["tests"])

    def test_additional_ap_guards(self):
        state = prepare()
        for value in (True, 1, None, "", "exert"):
            with self.assertRaises(ValueError):
                mythos.narrative_step(state, request(seconds=5, strain={"additional_ap": value}))
        with self.assertRaises(ValueError):
            mythos.narrative_step(state, request(seconds=11, strain={"additional_ap": "rushing"}))
        with self.assertRaises(ValueError):
            mythos.narrative_step(state, request(seconds=5, strain={"additional_ap": "hasty"},
                on_failure={"concerns": {"fatigue": 1}}))
        self.assertEqual(state["dxd"]["concerns"]["fatigue"], 0)

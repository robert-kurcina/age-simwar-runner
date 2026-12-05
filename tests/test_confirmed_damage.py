"""Native controlled confirmed-Hit integration, not a Technical Hit simulator."""
import copy
import unittest

from age_runtime.mythos import mythos, confirmed_damage
from age_runtime.core import dxd, dxd_damage

SID = "boothbay-integrated-s36-dxd-confirmed-damage"
OLD = "boothbay-integrated-s36-dxd-fear"


def hit(state, ident="fact:confirmed-hit", known=True):
    return mythos.establish_step(state, {"gm_fact": {
        "id": ident, "location": state["location"],
        "description": "The reviewed fictional impact has actually hit the unarmored PC.",
        "basis": "Controlled already confirmed Hit; ordinary whole-body impact.",
        "known_by": ["pc"] if known else []}})


def request(ident="fact:confirmed-hit"):
    return {"kind": "confirmed_damage", "fact": ident,
            "source": "reviewed_impact",
            "confirmation": "confirmed hit; ordinary unarmored impact"}


class ConfirmedDamageTests(unittest.TestCase):
    def test_native_damage_fear_and_replay(self):
        # Select an actual deterministic seed whose receipt has a Fear
        # trigger. Do not inject dice, HP, or Test outcomes into checkpoint.
        outcomes = set()
        for seed in range(1, 65):
            state = hit(mythos.initial(SID, seed))
            before = copy.deepcopy(state)
            result = mythos.narrative_step(state, request())
            receipt = result["dxd"]["confirmed_damage"][-1]
            expected = dxd_damage.unopposed(
                f"{seed}:{state['turn']}:damage:fact:confirmed-hit",
                **confirmed_damage.RATING)
            self.assertEqual(receipt["roll"], expected)
            self.assertEqual(result["time"], state["time"])
            self.assertEqual(result["turn"], state["turn"])
            self.assertEqual(result["dxd"]["hitpoints"]["current"],
                             receipt["allocation"]["remaining_hitpoints"])
            self.assertEqual(result["dxd"]["injury"]["injury"],
                             receipt["allocation"]["bodypoint_loss"])
            self.assertEqual(result["dxd"]["concerns"]["weariness"],
                             before["dxd"]["concerns"]["weariness"] + int(receipt["allocation"]["bodypoint_loss"] > 0))
            self.assertEqual(state, before)
            self.assertEqual(result["dxd"]["favor"], state["dxd"]["favor"])
            mythos.verify(result)
            if not result.get("pending_morale"):
                continue
            outcomes.add(result["pending_morale"]["compiled"]["morale_success"]["trigger"])
            public = mythos.view(result)
            self.assertEqual(public["pending_test"]["kind"], "morale")
            with self.assertRaises(ValueError):
                mythos.narrative_step(result, request())
            with self.assertRaises(ValueError):
                mythos.step(result, "observe")
            with self.assertRaises(ValueError):
                mythos.narrative_step(result, {"kind": "resolve_morale",
                                               "dice": {"favor": 999}})
            before_fear = copy.deepcopy(result)
            result = mythos.narrative_step(result, {"kind": "resolve_morale",
                                                  "dice": {"favor": 0, "drama": 0}})
            self.assertNotIn("pending_morale", result)
            fear = result["dxd"]["morale"]["events"][-1]
            self.assertEqual(fear["kind"], "fear")
            self.assertEqual(fear, result["dxd"]["confirmed_damage"][-1]["morale"])
            test = result["dxd"]["tests"][-1]["result"]
            self.assertEqual(result["dxd"]["concerns"]["stress"] -
                             before_fear["dxd"]["concerns"]["stress"],
                             max(0, -test["margin"]) if not test["passed"] else 0)
            self.assertEqual(result["dxd"]["hitpoints"], before_fear["dxd"]["hitpoints"])
            self.assertEqual(result["dxd"]["injury"], before_fear["dxd"]["injury"])
            self.assertEqual(result["time"], before_fear["time"])
            mythos.verify(result)
            with self.assertRaises(ValueError):
                mythos.narrative_step(result, request())
            if "injury" in outcomes:
                break
        self.assertIn("injury", outcomes)

    def test_confirmed_fact_scope_and_legacy_guards(self):
        state = mythos.initial(SID, 42)
        with self.assertRaises(ValueError):
            mythos.narrative_step(state, request())
        hidden = hit(state, known=False)
        with self.assertRaises(ValueError):
            mythos.narrative_step(hidden, request())
        state = hit(state)
        for changes in ({"source": "arbitrary"}, {"rating_dice": 99},
                        {"confirmation": "failed objective"}, {"fact": "fact:unknown"}):
            r = dict(request(), **changes)
            before = copy.deepcopy(state)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                mythos.narrative_step(state, r)
            self.assertEqual(state, before)
        old = hit(mythos.initial(OLD, 42))
        with self.assertRaises(ValueError):
            mythos.narrative_step(old, request())
        mythos.verify(old)
        for compact in (True, False):
            packet = mythos.gm_context(state, compact=compact)
            self.assertIn("confirmed_damage_authority", packet["referee"])
            self.assertNotIn("confirmed_damage_authority", packet["player_surface"])

    def test_no_double_hit_in_same_turn(self):
        state = hit(mythos.initial(SID, 42))
        state = mythos.narrative_step(state, request())
        if state.get("pending_morale"):
            state = mythos.narrative_step(state, {"kind": "resolve_morale",
                                                "dice": {"favor": 0, "drama": 0}})
        state = hit(state, "fact:second-hit")
        with self.assertRaisesRegex(ValueError, "one reviewed incoming exchange"):
            mythos.narrative_step(state, request("fact:second-hit"))
        mythos.verify(state)

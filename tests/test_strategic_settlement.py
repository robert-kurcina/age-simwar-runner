import json
from copy import deepcopy
from pathlib import Path
import unittest
from unittest.mock import patch

from age_runtime.core import runner, faction_deliberation as fd
from age_runtime.core import strategic_interaction as gm, strategic_settlement as ss
from age_runtime.core.observations import observe


class StrategicSettlementTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[1] / "strategic/scenarios/qualification"
        self.s = json.loads((root / "strait-compact-s5a.json").read_text())
        opening = json.loads((root / "strait-compact-s5a-opening.json").read_text())
        state = runner.initialize(self.s)
        self.state = runner.establish_context(self.s, state, runner.digest(state), opening)
        self.w = fd.open_window(self.s, self.state, ["maris", "league", "ridge"])
        self.c = {a: {"packet_id": p["packet_id"], "intent": None,
                      "limits": [], "messages": []} for a, p in self.w["packets"].items()}
        self.c["league"]["intent"] = "PRIVATE_LEAGUE_PLAN"
        self.c["league"]["limits"] = ["PRIVATE_LEAGUE_LIMIT"]
        self.e = gm.exchange(self.s, self.state, self.w, self.c)
        self.p = {"exchange_id": self.e["exchange_id"],
                  "actors": {a: {"disposition": "restraint", "assessment": "No action.",
                                 "proposed_terms": None, "evidence": []} for a in self.c},
                  "interactions": [{"actors": ["league", "ridge", "guild"],
                                    "assessment": "PRIVATE_GM_ANALYSIS",
                                    "possible_consequence": "Possible survey.",
                                    "evidence": ["intent:league"]}]}
        self.p["actors"]["league"] = {"disposition": "proposed", "assessment": "Possible survey.",
            "proposed_terms": "PRIVATE_GM_TERMS", "evidence": ["intent:league"]}
        self.offer = {"id": "inc:survey_agreement", "initiator": "league",
                      "parties": ["league", "ridge", "guild"], "label": "Survey agreement",
                      "terms": "The parties agree to discuss a joint survey. No spending or work is authorized."}

    def args(self, state=None):
        return (self.s, self.state if state is None else state, self.w, self.c, self.e, self.p)

    def prepare(self):
        return ss.prepare(*self.args(), self.offer)

    def approved(self, release):
        packets = ss.consent_packets(*self.args(), release, release["release_id"])
        return {a: {"packet_id": p["packet_id"], "approved": True, "reason": "Terms accepted."}
                for a, p in packets.items()}

    def test_scope_and_release(self):
        release = self.prepare()
        before = runner.digest(self.state)
        with self.assertRaises(ValueError):
            ss.consent_packets(*self.args(), release, "wrong")
        packets = ss.consent_packets(*self.args(), release, release["release_id"])
        self.assertEqual(set(packets), {"league", "ridge", "guild"})
        for actor in ("ridge", "guild"):
            text = ss.consent_prompt(packets[actor])
            for secret in ("PRIVATE_LEAGUE_PLAN", "PRIVATE_LEAGUE_LIMIT", "PRIVATE_GM_ANALYSIS",
                           "PRIVATE_GM_TERMS", release["revision"], release["review_id"], "inc:league"):
                self.assertNotIn(secret, text)
            self.assertIn(self.offer["terms"], text)
        self.assertIn("PRIVATE_LEAGUE_LIMIT", ss.consent_prompt(packets["league"]))
        self.assertIsNone(packets["guild"]["own_choice"])
        self.assertEqual(runner.digest(self.state), before)

    def test_missing_party_and_initiator(self):
        for parties in (["league", "ridge"], ["ridge", "guild"], ["league", "league", "ridge", "guild"]):
            offer = {**self.offer, "parties": parties}
            with self.assertRaises(ValueError):
                ss.prepare(*self.args(), offer)
        with self.assertRaises(ValueError):
            ss.prepare(*self.args(), {**self.offer, "initiator": "ridge"})

    def test_decline_missing_and_wrong_packet(self):
        release = self.prepare()
        args = (*self.args(), release, release["release_id"])
        responses = self.approved(release)
        bad = deepcopy(responses)
        del bad["guild"]
        with self.assertRaises(ValueError):
            ss.review_consent(*args, bad)
        bad = deepcopy(responses)
        bad["ridge"] = bad["league"]
        with self.assertRaises(ValueError):
            ss.review_consent(*args, bad)
        responses["ridge"]["approved"] = False
        receipt = ss.review_consent(*args, responses)
        self.assertEqual(receipt["status"], "declined")
        before = runner.digest(self.state)
        with self.assertRaises(ValueError):
            ss.confirm(*args, responses, receipt["confirmation_id"])
        self.assertEqual(runner.digest(self.state), before)

    def test_confirmed_native_agreement_replay_and_scope(self):
        release = self.prepare()
        args = (*self.args(), release, release["release_id"])
        responses = self.approved(release)
        receipt = ss.review_consent(*args, responses)
        before = runner.digest(self.state)
        with self.assertRaises(ValueError):
            ss.confirm(*args, responses, "wrong")
        result = ss.confirm(*args, responses, receipt["confirmation_id"])
        candidate = result["checkpoint"]
        runner.verify_checkpoint(self.s, candidate)
        self.assertEqual(candidate["minute"], self.state["minute"])
        self.assertEqual(candidate["values"], self.state["values"])
        self.assertEqual(runner.digest(self.state), before)
        self.assertEqual(len(candidate["requests"]), len(self.state["requests"]) + 1)
        detail = observe(self.s, candidate, "ridge")["established_context"][self.offer["id"]]
        self.assertEqual(detail["description"], self.offer["terms"])
        self.assertNotIn("basis", detail)
        self.assertNotIn(self.offer["id"], observe(self.s, candidate, "maris")["established_context"])
        self.assertIn(receipt["confirmation_id"], result["command"]["details"][0]["basis"])
        self.assertNotIn("PRIVATE_LEAGUE_PLAN", json.dumps(candidate))
        with self.assertRaises(ValueError):
            ss.confirm(*self.args(candidate), release, release["release_id"], responses,
                       receipt["confirmation_id"])

    def test_altered_offer_and_stale_revision(self):
        release = self.prepare()
        changed = deepcopy(release)
        changed["offer"]["terms"] = "Different terms."
        with self.assertRaises(ValueError):
            ss.consent_packets(*self.args(), changed, release["release_id"])
        later = runner.advance(self.s, self.state)
        with self.assertRaises(ValueError):
            ss.consent_packets(*self.args(later), release, release["release_id"])

    def test_separate_consent_calls_explicit_human(self):
        release = self.prepare()
        args = (*self.args(), release, release["release_id"])
        responses = self.approved(release)
        seen = []
        def infer(prompt, model, base, timeout, **kwargs):
            data = json.loads(prompt.split("\n", 1)[1])
            seen.append(data["actor"])
            self.assertNotIn("PRIVATE_GM_ANALYSIS", prompt)
            self.assertNotIn("HUMAN_PRIVATE_REASON", prompt)
            return responses[data["actor"]]
        human = {**responses["ridge"], "reason": "HUMAN_PRIVATE_REASON"}
        with patch("age_runtime.interfaces.local_model.complete_json", side_effect=infer) as call:
            result = ss.collect_local(*args, player_actor="ridge", player_response=human, model="test")
        self.assertEqual(call.call_count, 2)
        self.assertEqual(seen, ["guild", "league"])
        self.assertEqual(result["ridge"], human)
        with patch("age_runtime.interfaces.local_model.complete_json") as call:
            with self.assertRaises(ValueError):
                ss.collect_local(*args, player_actor="ridge", player_response=None, model="test")
            call.assert_not_called()

    def test_native_failure_leaves_original_unchanged(self):
        release = self.prepare()
        args = (*self.args(), release, release["release_id"])
        responses = self.approved(release)
        receipt = ss.review_consent(*args, responses)
        before = runner.digest(self.state)
        with patch.object(runner, "establish_context", side_effect=ValueError("native rejection")):
            with self.assertRaises(ValueError):
                ss.confirm(*args, responses, receipt["confirmation_id"])
        self.assertEqual(runner.digest(self.state), before)

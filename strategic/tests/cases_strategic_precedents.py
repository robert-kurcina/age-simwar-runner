import copy
import json
import unittest
from pathlib import Path

from strategic.runtime import runner
from strategic.runtime.observations import observe
from strategic.runtime.institutional_memory import recall
from strategic.runtime.inference_context import project, orders_at_turn, developments_at_minute


class StrategicPrecedentTests(unittest.TestCase):
    def test_scoped_history_and_supersession(self):
        s = json.loads((Path(__file__).resolve().parents[2] /
                        "strategic/scenarios/quarterly-matrix-synthetic.json").read_text())
        s["strategic_establishment"] = True
        t = s["turn_minutes"]
        s["dependent_events"] = [
            {"id": "local-%s" % i, "minute": i*t, "participant": "patron_a",
             "requires": [{"key": "transit_access", "at_least": 7}],
             "updates": {"regional_security": 1}}
            for i in range(1, 8)]
        state = runner.initialize(s)
        detail = {"id": "inc:office", "kind": "administrative_detail",
                  "label": "Office", "description": "Routine filings accepted here.",
                  "audience": ["patron_a"], "basis": "Local administrative practice."}
        state = runner.establish_context(s, state, runner.digest(state), {"details": [detail]})
        ruling = {"id": "route-precedent", "intent": "Improve transit",
                  "assessment": "Existing route capability applies in this position.",
                  "risks": [], "orders": ["patron_a_routes"]}
        state = runner.submit_reviewed(s, state, "patron_a", runner.digest(state), ruling)
        for i in range(7):
            if i == 1:
                change = {"id": detail["id"], "before": detail["description"],
                          "after": "Filings relocated.", "basis": "Changed circumstances."}
                state = runner.establish_context(s, state, runner.digest(state),
                                                 {"changes": [change]})
                with self.assertRaises(ValueError):
                    runner.establish_context(s, state, runner.digest(state), {"changes": [change]})
                before = copy.deepcopy(state)
                with self.assertRaises(ValueError):
                    runner.submit_reviewed(s, state, "patron_a", runner.digest(state),
                        {**ruling, "id": "unsupported", "orders": ["patron_b_routes"]})
                self.assertEqual(state, before)
            for actor in s["model_factions"]:
                packet = runner.faction_packet(s, state, actor)
                state = runner.accept_faction_choice(s, state, actor, packet,
                    {"packet_id": packet["packet_id"], "action": None})
            state = runner.advance(s, state)
        resumed = json.loads(json.dumps(state))
        runner.verify_checkpoint(s, resumed)
        own = observe(s, resumed, "patron_a")
        rival = observe(s, resumed, "patron_b")
        history = recall(own)["matrix_development_history"]
        self.assertEqual(len(history), 7)
        self.assertEqual(history[0]["outcome"], "completed")
        self.assertEqual(developments_at_minute(own, t), history[:1])
        self.assertEqual(developments_at_minute(rival, t), [])
        self.assertEqual(recall(rival)["matrix_development_history"], [])
        self.assertEqual(own["matrix"]["recent_developments"], history[-1:])
        compact = project(own)
        self.assertEqual(compact["matrix"]["development_history"], history[-5:])
        self.assertEqual(compact["history_scope"]["omitted_counts"]["matrix.development_history"], 2)
        self.assertEqual(orders_at_turn(own, 0)[0]["ruling"], ruling)
        self.assertEqual(orders_at_turn(own, 0)[0]["fulfillment"], "spent")
        context = recall(own)["established_context"][detail["id"]]
        self.assertEqual(context["description"], "Filings relocated.")
        self.assertEqual(context["history"][0]["before"], detail["description"])
        self.assertNotIn("basis", context["history"][0])
        self.assertEqual(rival["established_context"], {})
        self.assertEqual(orders_at_turn(rival, 0)[0].get("ruling"), None)
        with self.assertRaises(ValueError):
            developments_at_minute(own, 8*t)

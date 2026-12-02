import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from age_runtime.interfaces import strategic_agent_pilot as pilot
from age_runtime.core import runner


class StrategicAgentPilotTests(unittest.TestCase):
    def test_quiet_complete_fixture_with_separate_role_calls(self):
        roles = []
        def infer(prompt, model, base, timeout, *, max_tokens):
            if prompt.startswith("Return exactly one JSON object with key briefing"):
                roles.append("staff")
                return {"briefing": "No new information warrants an immediate commitment."}
            if prompt.startswith("Act only as the named faction"):
                data = json.loads(prompt.split("\n", 1)[1].split(
                    "\nActor-local staff advice", 1)[0])
                roles.append(data["actor"])
                self.assertNotIn("contextual_direction", data)
                return {"packet_id": data["packet_id"], "intent": None,
                        "limits": [], "messages": []}
            if prompt.startswith("Act as trusted Strategic GM. Draft"):
                roles.append("draft")
                return {"kind": "unilateral", "actions": {}}
            # GM guidance is multiline; the canonical packet is the final line.
            data = json.loads(prompt.rsplit("\n", 1)[1])
            roles.append("gm")
            self.assertIn("contextual_direction", data)
            return {"exchange_id": data["exchange_id"], "interactions": [],
                    "actors": {actor: {"disposition": "restraint", "assessment": "Quiet.",
                                      "proposed_terms": None, "evidence": []}
                               for actor in data["choices"]}}
        answers = iter(["yes", "yes", "yes", "yes", "advance", "[]",
                        "All factions considered; no outstanding material window.", "yes"])
        with TemporaryDirectory() as directory:
            output = Path(directory) / "private"
            with patch.object(pilot, "complete_json", side_effect=infer):
                result = pilot.run("mock", output, months=1, source_revision="test",
                                   input_fn=lambda _: next(answers), display=lambda _: None)
            self.assertEqual(result["completed_months"], 1)
            self.assertEqual(result["status"], "pilot_horizon")
            self.assertFalse(result["campaign_terminal"])
            self.assertEqual(len(roles), 9)
            self.assertEqual(set(roles), {"staff", "bank", "guild", "league",
                                          "maris", "ridge", "towns", "gm", "draft"})
            state = pilot.read_json(output / "month-01.json")
            self.assertEqual(result["last_committed_revision"], runner.digest(state))
            self.assertTrue((output / "private-trace.jsonl").is_file())

    def test_inference_failure_retains_opening_not_a_false_advance(self):
        with TemporaryDirectory() as directory:
            output = Path(directory) / "private"
            with patch.object(pilot, "complete_json", side_effect=TimeoutError("fixture")):
                with self.assertRaises(TimeoutError):
                    pilot.run("mock", output, months=1, source_revision="test",
                              input_fn=lambda _: "yes", display=lambda _: None)
            result = pilot.read_json(output / "result.json")
            self.assertEqual(result["completed_months"], 0)
            self.assertEqual(result["status"], "failed")
            self.assertFalse((output / "month-01.json").exists())
            self.assertIn("inference_failure", (output / "private-trace.jsonl").read_text())

    def test_chatgpt_relay_exports_only_current_role_and_requires_attestation(self):
        with TemporaryDirectory() as directory:
            output = Path(directory) / "private"
            seen = []
            def answer(label):
                self.assertIn("Attest fresh isolated chat", label)
                prompts = sorted((output / "relay").glob("*-prompt.txt"))
                current = prompts[-1]
                if not seen:
                    self.assertIn("001-faction-bank", current.name)
                    packet = json.loads(current.read_text().rsplit("\n", 1)[1])
                    self.assertEqual(packet["actor"], "bank")
                    self.assertNotIn("inc:league", json.dumps(packet))
                    self.assertNotIn("contextual_direction", packet)
                    response = {"packet_id": packet["packet_id"], "intent": None,
                                "limits": [], "messages": []}
                    current.with_name(current.name.replace("-prompt.txt", "-response.json")).write_text(
                        json.dumps(response))
                    seen.append(current.name)
                    return "yes"
                return "stop"

            with patch.object(pilot, "complete_json") as local, patch.object(pilot, "endpoint") as endpoint:
                result = pilot.run("ChatGPT test label", output, months=1,
                                   source_revision="test", backend="chatgpt-relay",
                                   input_fn=answer, display=lambda _: None)
            local.assert_not_called()
            endpoint.assert_not_called()
            self.assertEqual(result["status"], "stopped")
            self.assertEqual(result["completed_months"], 0)
            self.assertEqual(result["backend"], "chatgpt-relay")
            self.assertEqual(result["requested_calls"], 2)
            trace = [json.loads(line) for line in (output / "private-trace.jsonl").read_text().splitlines()]
            config = trace[0]
            self.assertIsNone(config["temperature"])
            self.assertIsNone(config["timeout_seconds"])
            self.assertTrue(config["elapsed_time_includes_operator_relay"])
            self.assertEqual(len([row for row in trace if row["kind"] == "inference_output"]), 1)
            self.assertFalse((output / "month-01.json").exists())

import copy
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest.mock import patch

from age_runtime.interfaces import crucible_local
from age_runtime.mythos import crucible, mythos


class CrucibleLocalTests(unittest.TestCase):
    def setUp(self):
        self.state = mythos.initial("boothbay-integrated-s36-extended", 42)

    def test_separate_http_requests_and_detached_review(self):
        requests = []

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                requests.append(body)
                packet = json.loads(body["messages"][0]["content"].split("\n", 1)[1])
                response = {"packet_id": packet["packet_id"], "intent": None if packet["actor"] == "hale" else "Ask for advice."}
                raw = json.dumps({"choices": [{"message": {"content": json.dumps(response)}}]}).encode()
                self.send_response(200)
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

        before = copy.deepcopy(self.state)
        with HTTPServer(("127.0.0.1", 0), Handler) as server:
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                result = crucible_local.deliberate(self.state, ["vane", "hale"], "fixture-model",
                                                  f"http://127.0.0.1:{server.server_port}/v1")
            finally:
                server.shutdown()
                worker.join()
        self.assertEqual(self.state, before)
        self.assertEqual(result["calls"], 2)
        self.assertEqual(result["authority"], "uncommitted_intentions")
        self.assertEqual(result["intentions"]["vane"]["intent"], "Ask for advice.")
        self.assertIsNone(result["intentions"]["hale"]["intent"])
        opening = crucible.packets(self.state, ["hale", "vane"])
        for request, actor in zip(requests, ("hale", "vane")):
            self.assertEqual(request["messages"], [{"role": "user", "content": crucible_local.actor_prompt(opening[actor])}])
            self.assertEqual(request["model"], "fixture-model")
        self.assertNotIn("Ask for advice.", requests[0]["messages"][0]["content"])

    def test_missing_or_invalid_response_no_fallback(self):
        before = copy.deepcopy(self.state)
        opening = crucible.packets(self.state, ["hale", "vane"])
        hale = {"packet_id": opening["hale"]["packet_id"], "intent": None}
        for failure in (OSError("unavailable"), {"packet_id": opening["vane"]["packet_id"], "intent": "", "execute": True}):
            with patch.object(crucible_local, "complete_json", side_effect=[hale, failure]):
                with self.assertRaises((OSError, ValueError)):
                    crucible_local.deliberate(self.state, ["vane", "hale"], "fixture")
            self.assertEqual(self.state, before)
        with self.assertRaises(ValueError):
            crucible_local.review(self.state, ["hale", "vane"], {"hale": hale})
        with self.assertRaises(ValueError):
            crucible_local.deliberate(self.state, ["hale"], "fixture", "https://example.com/v1")

    def test_manual_review_stale_after_world_change(self):
        opening = crucible.packets(self.state, ["vane", "hale"])
        responses = {a: {"packet_id": p["packet_id"], "intent": None} for a, p in opening.items()}
        result = crucible_local.review(self.state, ["vane", "hale"], responses)
        self.assertEqual(result["revision"], mythos.digest(self.state))
        later = mythos.step(self.state, "wait:60")
        with self.assertRaisesRegex(ValueError, "stale"):
            crucible_local.review(later, ["vane", "hale"], responses)


if __name__ == "__main__":
    unittest.main()

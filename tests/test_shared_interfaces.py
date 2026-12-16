"""Shared catalog and transport seams, without new adjudication authority."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

from age_runtime.core import campaign, campaign_catalog
from age_runtime.interfaces import local_model, model_transport


class SharedInterfaceTests(unittest.TestCase):
    def test_legacy_exports(self):
        import campaign as legacy_campaign
        self.assertIs(legacy_campaign, campaign)
        self.assertIs(campaign.bundled_manifest_paths, campaign_catalog.bundled_manifest_paths)
        for name in ("NoRedirect", "endpoint", "complete_json"):
            self.assertIs(getattr(local_model, name), getattr(model_transport, name))

    def test_manifest_order_and_legacy_rejection(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for rel in ("campaigns/z/campaign.json", "campaigns/a/campaign.json",
                        "narrative/campaigns/mythos/campaign.json",
                        "narrative/campaigns/sarna-len/campaign.json",
                        "narrative/campaigns/unapproved/campaign.json"):
                path = root / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("{}")
            paths = campaign_catalog.bundled_manifest_paths(root)
            self.assertEqual([p.parent.name for p in paths], ["a", "mythos", "sarna-len", "z"])
            stale = root / "campaigns/mythos/campaign.json"
            stale.parent.mkdir(parents=True)
            stale.write_text("{}")
            with self.assertRaisesRegex(ValueError, "legacy Narrative campaign manifest present"):
                campaign_catalog.bundled_manifest_paths(root)

    def test_transport_restrictions(self):
        for base in ("https://127.0.0.1/v1", "http://localhost/v1", "http://127.0.0.1/v1?x=1",
                     "http://user@127.0.0.1/v1", "http://127.0.0.1/v1#fragment"):
            with self.subTest(base=base), self.assertRaises(ValueError):
                model_transport.endpoint(base)
        self.assertEqual(model_transport.endpoint("http://[::1]:1234/v1/"),
                         "http://[::1]:1234/v1/chat/completions")
        with self.assertRaisesRegex(ValueError, "redirects are disabled"):
            model_transport.NoRedirect().redirect_request(None, None, 302, None, None, "http://example.com")
        with patch.object(model_transport, "build_opener") as opener:
            for model, temp in (("", 0), ("model", True), ("model", 3)):
                with self.assertRaises(ValueError):
                    model_transport.complete_json("message", model, temperature=temp)
            opener.assert_not_called()

    def test_transport_wire_and_response_bounds(self):
        response = MagicMock()
        response.__enter__.return_value = response
        response.read.return_value = json.dumps({"choices": [{"message": {"content": '{"ok":true}'}}]}).encode()
        with patch.object(model_transport, "build_opener") as build:
            build.return_value.open.return_value = response
            result = model_transport.complete_json("test", "model", timeout=17, max_tokens=99, temperature=0.5)
            self.assertEqual(result, {"ok": True})
            request = build.return_value.open.call_args.args[0]
            self.assertEqual(request.full_url, "http://127.0.0.1:1234/v1/chat/completions")
            self.assertEqual(request.method, "POST")
            self.assertEqual(json.loads(request.data), {"model": "model", "messages": [{"role": "user", "content": "test"}], "temperature": 0.5, "max_tokens": 99, "stream": False})
            self.assertEqual(build.return_value.open.call_args.kwargs, {"timeout": 17})
            response.read.assert_called_with(1048577)
            self.assertEqual(build.call_args.args[0].proxies, {})
            self.assertIsInstance(build.call_args.args[1], model_transport.NoRedirect)
            response.read.return_value = b"x" * 1048577
            with self.assertRaisesRegex(ValueError, "response too large"):
                model_transport.complete_json("test", "model")
            response.read.return_value = b'{"choices":[{"message":{"content":"{\\"x\\":1,\\"x\\":2}"}}]}'
            with self.assertRaisesRegex(ValueError, "ambiguous duplicate JSON key"):
                model_transport.complete_json("test", "model")

    def test_shared_import_isolation(self):
        subprocess.run([sys.executable, "-c", "import sys; "
                        "from age_runtime.core import campaign_catalog, scenario_profile; "
                        "from age_runtime.interfaces import model_transport, crucible_local; "
                        "from age_runtime.mythos import game; "
                        "assert not any(m in sys.modules for m in ("
                        "'age_runtime.core.runner', 'age_runtime.core.campaign', "
                        "'age_runtime.core.private_play', 'age_runtime.core.player_requests', "
                        "'age_runtime.interfaces.local_model', 'age_runtime.core.great_war'))"],
                       check=True, cwd=Path(__file__).resolve().parents[1])

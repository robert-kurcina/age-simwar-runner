"""Shared loopback-only JSON model transport; no session or adjudication imports."""
import json
from urllib.parse import urlsplit
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler
from age_runtime.core.source_inputs import parse_json


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("local model redirects are disabled")


def endpoint(base):
    url = urlsplit(base)
    if (url.scheme != "http" or url.hostname not in {"127.0.0.1", "::1"}
            or url.username is not None or url.password is not None
            or url.query or url.fragment or url.path.rstrip("/") != "/v1"):
        raise ValueError("use a loopback HTTP /v1 endpoint")
    return base.rstrip("/") + "/chat/completions"


def complete_json(message, model, base="http://127.0.0.1:1234/v1", timeout=60, max_tokens=256, *, temperature=0):
    if not isinstance(model, str) or not model.strip():
        raise ValueError("explicit model ID required")
    if type(temperature) not in (int, float) or not 0 <= temperature <= 2:
        raise ValueError("invalid model temperature")
    body = {"model": model, "messages": [{"role": "user", "content": message}],
            "temperature": temperature, "max_tokens": max_tokens, "stream": False}
    req = Request(endpoint(base), data=json.dumps(body).encode(), method="POST",
                  headers={"Content-Type": "application/json"})
    opener = build_opener(ProxyHandler({}), NoRedirect())
    with opener.open(req, timeout=timeout) as reply:
        raw = reply.read(1048577)
    if len(raw) > 1048576:
        raise ValueError("model response too large")
    result = parse_json(raw)
    return parse_json(result["choices"][0]["message"]["content"])

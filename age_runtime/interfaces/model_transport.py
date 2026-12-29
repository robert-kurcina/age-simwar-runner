"""Shared loopback-only JSON model transport; no session or adjudication imports."""
import json
import hashlib
from urllib.parse import urlsplit
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler
from age_runtime.core.source_inputs import parse_json


class InvalidModelContent(ValueError):
    """A received final message failed strict JSON parsing, not a network timeout.

    Keep only safe forensic metadata, never the malformed text or reasoning
    fields. An invalid HTTP/API envelope is not a confirmed model reply.
    """
    def __init__(self, content, error, finish_reason=None):
        self.diagnostic = {"kind": "invalid_final_json", "characters": len(content),
                           "sha256": hashlib.sha256(content.encode("utf-8", errors="surrogatepass")).hexdigest(),
                           "finish_reason": finish_reason if finish_reason in ("stop", "length", "content_filter", "tool_calls") else None}
        if isinstance(error, json.JSONDecodeError):
            self.diagnostic.update(line=error.lineno, column=error.colno, position=error.pos)
        super().__init__("received model final content was not valid unambiguous JSON")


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


def reported_usage(result):
    """Return only available nonnegative integer provider usage counters.

    Missing values stay missing; do not derive totals or expose reasoning text.
    """
    usage = result.get("usage")
    if not isinstance(usage, dict):
        return {}
    keys = ("prompt_tokens", "completion_tokens", "total_tokens", "input_tokens", "output_tokens")
    counters = {k: usage[k] for k in keys
                if type(usage.get(k)) is int and usage[k] >= 0}
    for key, field in (("prompt_tokens_details", "cached_tokens"),
                       ("completion_tokens_details", "reasoning_tokens"),
                       ("input_tokens_details", "cached_tokens"),
                       ("output_tokens_details", "reasoning_tokens")):
        detail = usage.get(key)
        if isinstance(detail, dict) and type(detail.get(field)) is int and detail[field] >= 0:
            counters[key] = {field: detail[field]}
    return counters


def complete_json(message, model, base="http://127.0.0.1:1234/v1", timeout=60, max_tokens=256, *, temperature=0,
                  response_format=None, classify_content=False, usage_callback=None):
    if not isinstance(model, str) or not model.strip():
        raise ValueError("explicit model ID required")
    if type(temperature) not in (int, float) or not 0 <= temperature <= 2:
        raise ValueError("invalid model temperature")
    body = {"model": model, "messages": [{"role": "user", "content": message}],
            "temperature": temperature, "max_tokens": max_tokens, "stream": False}
    if response_format is not None:
        # Explicit opt-in only; no automatic provider/settings fallback.
        body["response_format"] = response_format
    req = Request(endpoint(base), data=json.dumps(body).encode(), method="POST",
                  headers={"Content-Type": "application/json"})
    opener = build_opener(ProxyHandler({}), NoRedirect())
    with opener.open(req, timeout=timeout) as reply:
        raw = reply.read(1048577)
    if len(raw) > 1048576:
        raise ValueError("model response too large")
    result = parse_json(raw)
    if usage_callback is not None:
        usage_callback(reported_usage(result))
    choice = result["choices"][0]
    content = choice["message"]["content"]
    if not classify_content:
        return parse_json(content)
    if not isinstance(content, str):
        raise ValueError("API envelope missing final text content")
    try:
        return parse_json(content)
    except ValueError as exc:
        raise InvalidModelContent(content, exc, choice.get("finish_reason")) from None

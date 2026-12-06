"""Authored source-bound Semantic Prime library for the Second Whistle pilot.

Literal expressions only; stable group/ordinal IDs and source metadata.
Owner associations are creative possibilities, not statements of fact,
required PC behavior, or permission to disclose private assignments.
"""
import json
from pathlib import Path

from age_runtime.mythos import prime_decks, prime_library

SOURCE = Path(__file__).with_name("prime_semantic_second_whistle.json")


def records():
    source = json.loads(SOURCE.read_text(encoding="utf-8"))
    if source["version"] != 1:
        raise ValueError("unsupported Semantic Prime authoring revision")
    result, ids, texts = [], set(), set()
    for group in source["groups"]:
        if (not prime_library.nonblank(group["key"]) or group["role"] not in ("owner", "observer", "circumstance")
                or set(group["selector"]) != {"family", "value"}):
            raise ValueError("invalid authored semantic group")
        for i, text in enumerate(group["expressions"], 1):
            identity = f"semantic:sw:{group['key']}:{i:02d}"
            norm = prime_decks._normalized(text)
            if not prime_library.nonblank(text) or not norm or identity in ids or norm in texts:
                raise ValueError("duplicate or invalid authored Semantic Prime")
            ids.add(identity)
            texts.add(norm)
            result.append({"id": identity, "kind": "semantic", "text": text,
                           "metadata": {"sources": [group["selector"]], "role": group["role"],
                                        "provenance": source["provenance"]}})
    return result

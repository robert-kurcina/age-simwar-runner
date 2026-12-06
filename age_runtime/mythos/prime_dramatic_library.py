"""Authored Fear! compatible Dramatic Prime pilot; host only.

Explicit per-card tags and hard predicates. Admission never establishes a
causal mechanism or a new power of an existing creature; GM must realize
the selected observable circumstance consistently with actual setting canon.
"""
import json
from pathlib import Path

from age_runtime.mythos import prime_affordances, prime_decks, prime_library, prime_pilot, terse_primes

SOURCE = Path(__file__).with_name("prime_dramatic_second_whistle.json")


def records():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    if data["version"] != 1:
        raise ValueError("unsupported Dramatic Prime revision")
    old = {identity: text for identity, _, _, text in terse_primes.rows()}
    audit = {r["id"]: r for r in data["legacy_audit"]}
    if len(audit) != len(data["legacy_audit"]) or set(audit) != set(old):
        raise ValueError("incomplete legacy Dramatic Prime review")
    result, ids, texts, reused = [], set(), set(), set()
    for card in data["cards"]:
        identity, text = card["id"], card["text"]
        norm = prime_decks._normalized(text)
        if not prime_library.nonblank(text) or not norm or identity in ids or norm in texts:
            raise ValueError("duplicate or invalid Dramatic Prime")
        if not prime_affordances.eligible(prime_pilot.SCENARIO, {k: card[k] for k in ("id","text","tags","requires")}):
            raise ValueError("incompatible reviewed pilot Dramatic Prime")
        origin = card["origin"]
        if origin != "new":
            if (origin in reused or old.get(origin) != text or audit[origin]["status"] != "admitted"
                    or audit[origin]["card"] != identity):
                raise ValueError("legacy Dramatic Prime review mismatch")
            reused.add(origin)
        ids.add(identity)
        texts.add(norm)
        result.append({"id":identity,"kind":"dramatic","text":text,
                       "metadata":{"tags":card["tags"],"requires":card["requires"],
                                   "origin":origin,"provenance":data["provenance"]}})
    for identity, row in audit.items():
        if row["text"] != old[identity] or (identity in reused and row["status"] != "admitted") or (
                identity not in reused and (row["status"] != "held" or not prime_library.nonblank(row["reason"]))):
            raise ValueError("invalid legacy Dramatic Prime disposition")
    return result

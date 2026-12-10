"""Opt-in, host-bound GM interaction prime request; not a DXD reward authority."""
import copy
import hashlib
import json
import random
from pathlib import Path

from age_runtime.mythos import (character_primes, contextual_primes, dramatic_control,
                                establishment, expressive_primes, mythos)

VERSION = "interaction-primes-v1"
DIRECTION = ("Use these private character associations to drive extraordinary Adventure predicaments. They are not required "
             "dialogue, new knowledge, compulsory actions or automatic modifiers. Preserve actor "
             "knowledge and player choice.")


def _rng(seed, exchange, actor, purpose):
    address = json.dumps([VERSION, seed, exchange, actor, purpose], ensure_ascii=False,
                         separators=(",", ":"))
    return random.Random(int.from_bytes(hashlib.sha256(address.encode()).digest(), "big"))


def _pool(state, rules, actor, participants, reviewed):
    """One entry per established source, not per expression. Trusted host only."""
    pool = {}

    def add(key, text, *, expressions=None, target=None):
        if key in pool:
            raise ValueError("duplicate character association source")
        # Unmapped values are themselves creative associations, not inferred dialogue.
        if isinstance(text, str) and text.strip():
            pool[key] = {"expressions": tuple(expressions or (text.strip(),)), "target": target}

    profile = state.get("character_profiles", {}).get(actor, {})
    background = profile.get("background", {})
    for field in ("personality", "heritage", "beliefs", "tragedy_seed"):
        add("background:" + field, background.get(field))
    intrinsic = profile.get("intrinsics", {})
    add("occupation", intrinsic.get("profession") or intrinsic.get("trade"))
    if actor == "pc":
        traits = state.get("dxd", {}).get("traits", {})
        for key, cfg in sorted(rules.get("character_hooks", {}).items()):
            if all(f in state["flags"] for f in cfg.get("requires_flags", [])):
                add("hook:" + key, cfg["fact"],
                    expressions=character_primes.DECK["hook"].get(key))
    else:
        npc = state["npcs"][actor]
        traits = npc.get("dxd_traits", {})
        add("motivation", npc.get("motivation"))
        if "pc" in participants and rules.get("demeanor") and actor in state["relationships"]:
            selected = character_primes.select(state, rules, seed=0, axis="demeanor", actor=actor,
                                                target="pc", ordinal=0)
            add("demeanor:pc", selected["text"],
                expressions=character_primes.DECK["demeanor"][selected["value"]], target="pc")
    for name, value in sorted(traits.items()):
        level = value.get("level") if isinstance(value, dict) else value
        if type(level) is int and level > 0:
            add("trait:" + name, name)
    for record in reviewed:
        if record["actor"] != actor:
            continue
        selected = character_primes.select(state, rules, seed=0, ordinal=0, **{
            k: record[k] for k in ("axis", "actor", "value", "source_ref")})
        add("reviewed:" + record["source_ref"], selected["text"],
            expressions=character_primes.DECK[record["axis"]][record["value"]])
    return pool


def _draw(pool, seed, exchange, actor):
    if not pool:
        return None
    # Draw from the Hooks first, then expressions. A longer expression cluster
    # never increases the probability of its underlying Hook being selected.
    key = _rng(seed, exchange, actor, "hook").choice(sorted(pool))
    entry = pool[key]
    text = _rng(seed, exchange, actor, "expression:" + key).choice(entry["expressions"])
    return {"actor": actor, "source": key, "target": entry["target"], "text": text}


class InteractionPrimes:
    """Prepare once per host-owned interaction; expose only request() to the GM.

    The host retains receipt privately and persists the exact address/snapshot
    before accepting a response. Repeated calls are not new draws.
    """
    def __init__(self, checkpoint, *, seed, exchange, participants, reviewed=(), mode="legacy"):
        if (type(seed) is not int or not isinstance(exchange, str) or not exchange.strip()
                or not isinstance(participants, (list, tuple))
                or any(not isinstance(a, str) or not a for a in participants)
                or len(set(participants)) != len(participants)
                or not isinstance(reviewed, (list, tuple))
                or mode not in expressive_primes.MODES + contextual_primes.MODES):
            raise ValueError("invalid host interaction prime address")
        self._path = Path(checkpoint)
        state, rules, self._revision = dramatic_control._snapshot(self._path)
        if state["ending"] or (state.get("pending_morale") or state.get("pending_inspiration")):
            raise ValueError("interaction unavailable")
        if any(a != "pc" and not establishment.present_npc(state, rules, a, mythos.npc_available)
               for a in participants):
            raise ValueError("interaction requires present available actors")
        if "pc" not in participants and participants:
            # This pilot mediates Pivoton-facing interactions, not offscreen NPC scenes.
            raise ValueError("interaction must include the Pivoton")
        for record in reviewed:
            if (not isinstance(record, dict)
                    or set(record) != {"actor", "axis", "value", "source_ref"}
                    or record["actor"] not in participants
                    or record["axis"] not in ("desire", "secret_lure")):
                raise ValueError("invalid host-reviewed optional character record")
        draws = []
        counts = {}
        for actor in sorted(participants):
            pool = _pool(state, rules, actor, participants, reviewed)
            counts[actor] = len(pool)
            selection = _draw(pool, seed, exchange, actor)
            if selection is not None:
                if mode != "legacy":
                    selection["expressions"] = expressive_primes.expand(selection, pool[selection["source"]])
                if mode in contextual_primes.MODES:
                    rows = contextual_primes.expand(
                        selection, state.get("character_profiles", {}).get(actor, {}))
                    if rows:
                        selection["expressions"] = [text for role, text in rows]
                        selection["expression_roles"] = [role for role, text in rows]
                draws.append(selection)
        self._receipt = {"version": VERSION, "seed": seed, "exchange": exchange,
                         "revision": self._revision, "candidate_counts": counts, "selections": draws}
        if mode != "legacy":
            version = contextual_primes.VERSION if mode in contextual_primes.MODES else expressive_primes.VERSION
            self._receipt.update(version=version, mode=mode)
        if mode in ("combined", "contextual-combined") and participants:
            self._receipt["situational"] = expressive_primes.situational(
                _rng(seed, exchange, "", "situational-v2"))

    def request(self):
        """GM-facing, zero-argument tool. Never expose the private receipt."""
        if mythos.digest(mythos.read(self._path)) != self._revision:
            raise ValueError("interaction changed; facilitator must bind current exchange")
        result = {"direction": DIRECTION,
                  "associations": [{"actor": d["actor"], "text": d["text"],
                                    **({"toward": d["target"]} if d["target"] else {}),
                                    **({"expressions": list(d["expressions"])} if "expressions" in d else {}),
                                    **({"expression_roles": list(d["expression_roles"])}
                                       if "expression_roles" in d else {})}
                                   for d in self._receipt["selections"]]}
        if self._receipt["version"] == contextual_primes.VERSION:
            result["direction"] += " " + contextual_primes.DIRECTION
        if "situational" in self._receipt:
            result["situational"] = self._receipt["situational"]["text"]
        return result

    def receipt(self):
        """Host only: retain separately from the model's response and prompt."""
        return copy.deepcopy(self._receipt)

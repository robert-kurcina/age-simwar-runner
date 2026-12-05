"""Reviewed first impressions and earned rapport using the existing Demeanor index."""
from random import Random
from age_runtime.core import dxd
from age_runtime.mythos import gm_facts

GUIDANCE = (
    "For a genuinely new unestablished Neutral relationship, before the first interaction, establish "
    "demeanor_review with kind=first_impression, npc, fact (current mutual local contact), basis. "
    "Roll native 4D Fate once, signed net effect plus Pivoton PRE DM; preserve established starting relations. "
    "For completed beneficial conduct known and attributed to the Pivoton by the NPC, establish demeanor_review "
    "with kind=benefit, npc, fact, increase=0..3, basis. Review actual deeds, honored obligations and meaningful "
    "assistance; credit distinct contributions, not mere offers or the same incident as an Interaction Test "
    "or authored relationship effect. Existing ordinary limits apply. Demeanor changes disposition, not consent. "
    "NPCs can refuse, negotiate, or help according to their own interests; render the changed relationship."
)


def enabled(rules):
    return bool(rules.get("demeanor") and rules.get("narrative_establishment"))


def record(state, rules, request, npc_available, change_demeanor):
    if not enabled(rules) or not isinstance(request, dict):
        raise ValueError("reviewed Demeanor unavailable")
    kind = request.get("kind")
    fields = {"kind", "npc", "fact", "basis"}
    if kind == "benefit":
        fields.add("increase")
    if kind not in ("first_impression", "benefit") or set(request) != fields:
        raise ValueError("invalid Demeanor review fields")
    npc, fid = request["npc"], request["fact"]
    if (not isinstance(npc, str) or npc not in state["npcs"] or not isinstance(fid, str)
            or state["dxd"].get("activity", {}).get("status") != "awake"
            or state["npcs"][npc]["location"] != state["location"]
            or not npc_available(state, rules, {"npc": npc, "location": state["location"]})):
        raise ValueError("Demeanor review requires available local participant")
    basis = gm_facts._text(request["basis"], 600)
    facts = {e["id"]: e for e in state.get("gm_facts", [])}
    fact = facts.get(fid)
    if not fact or not {"pc", npc} <= set(fact["known_by"]):
        raise ValueError("Demeanor review requires established mutually known conduct or contact")
    old = state["relationships"][npc]
    history = state["relationship_changes"]
    if kind == "first_impression":
        if (fact["location"] != state["location"] or fact["turn"] != state["turn"]
                or rules["relationships"][npc] != 0 or old != 0
                or state["npcs"][npc]["encounters"]
                or npc in state.get("first_impressions", {})
                or any(e["npc"] == npc for e in history)
                or any({e["speaker"], e["listener"]} == {"pc", npc} for e in state.get("dialogue", []))):
            raise ValueError("first impression requires new unestablished contact")
        rng = Random(f"{state['seed']}:first-impression:{npc}")
        dice = [rng.randint(1, 6) for _ in range(4)]
        effect = dice.count(6) - dice.count(1)
        pre = dxd.attribute_dm(state["dxd"]["attributes"]["PRE"])
        new = max(-6, min(6, effect + pre))
        state["relationships"][npc] = new
        state.setdefault("first_impressions", {})[npc] = {"fact": fid, "basis": basis,
            "at": state["time"], "dice": dice, "effect": effect, "pre_dm": pre, "index": new}
        return
    increase = request["increase"]
    if type(increase) is not int or not 0 <= increase <= 3:
        raise ValueError("ordinary beneficial conduct increase must be 0..3")
    # Current direct evidence, or an older fact reliably disclosed to this NPC now.
    disclosed = any(npc in e["known_by"] and e["turn"] == state["turn"]
                    and e["location"] == state["location"] for e in fact.get("disclosures", []))
    if not ((fact["location"] == state["location"] and fact["turn"] == state["turn"]) or disclosed):
        raise ValueError("benefit requires current local conduct or earned disclosure")
    def root(ident):
        while facts[ident].get("supersedes") is not None:
            ident = facts[ident]["supersedes"]
        return ident
    if (any(e["npc"] == npc and (e.get("fact") in facts and root(e["fact"]) == root(fid)
                                or e["at"] in (fact["at"], state["time"])) for e in history)
            or (state.get("first_impressions", {}).get(npc, {}).get("fact") in facts
                and root(state["first_impressions"][npc]["fact"]) == root(fid))):
        raise ValueError("reviewed conduct already credited or requires a separate incident")
    count = len(history)
    change_demeanor(state, npc, increase)
    provenance = {"source": "earned_conduct", "fact": fid, "basis": basis,
                  "turn": state["turn"], "requested_delta": increase}
    if len(history) == count:
        history.append({"npc": npc, "at": state["time"], "delta": 0, **provenance})
    else:
        history[-1].update(provenance)

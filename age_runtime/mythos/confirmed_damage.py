"""Prospective confirmed incoming Hit, ordinary whole-body physical Damage.

One authored diagnostic source, not a new attack or weapon API. The GM
establishes a real Hit separately; no inferred Hit from failed narrative
defense. Existing clock owns elapsed time; Damage and secondary Fear occur
at the committed exchange boundary, not a second Combat Turn.
"""
from age_runtime.core import dxd, dxd_damage, dxd_hitpoints, dxd_injury, dxd_conditions, dxd_morale
from age_runtime.mythos import gm_facts, dice_allocation, epistemic_shock

POLICY = "ordinary_incoming_damage_v1"
SOURCE = "reviewed_impact"
RATING = {"rating_dice": 1, "rating_dm": 2, "impact": 1,
          "armor_rating": 0, "flex": False, "energy": False,
          "muscle_powered": False, "str_dm": 0}


def enabled(rules):
    return rules.get("confirmed_damage_policy") == POLICY


def validate_policy(rules):
    if (not enabled(rules) or rules.get("setting") != "Fear!"
            or rules.get("injury_accounting") != "cumulative_v1"
            or not all(rules.get(k) for k in ("native_hitpoints", "native_injury_lifecycle",
                       "narrative_establishment", "player_dice_allocation", "pending_morale_choice",
                       "drama_dice", "compulsory_fear"))):
        raise ValueError("invalid reviewed confirmed Damage policy")


def validate(state, rules, request):
    if (not enabled(rules) or not isinstance(request, dict)
            or set(request) != {"kind", "fact", "source", "confirmation"}
            or request["source"] != SOURCE
            or request["confirmation"] != "confirmed hit; ordinary unarmored impact"
            or not isinstance(request["fact"], str)):
        raise ValueError("invalid reviewed confirmed Damage request")
    pc = state["dxd"]
    if (state["ending"] or state.get("pending_morale")
            or dxd_hitpoints.incapacitated(pc)
            or pc["activity"]["status"] != "awake"
            or pc["hitpoints"].get("stun_pending")
            or epistemic_shock.status(state)
            or pc["injury"].get("accounting") != "cumulative_v1"):
        raise ValueError("ordinary conscious undistracted Damage path unavailable")
    # Starting inventory is unarmored in this reviewed profile. Reject
    # changed inventory that names armor; semantic review still required
    # for improvised protection, traits, temporary effects, and hit location.
    if any(any(w in item.casefold() for w in ("armor", "armour", "shield"))
           for item in state["inventory"]):
        raise ValueError("ordinary unarmored profile no longer applicable")
    fact = next((f for f in gm_facts.projection(state) if f["id"] == request["fact"]), None)
    if (fact is None or "pc" not in fact["known_by"]
            or fact["location"] != state["location"]
            or fact["turn"] != state["turn"] or fact["at"] != state["time"]
            or "superseded_by" in fact):
        raise ValueError("Damage requires current local PC-known confirmed-Hit fact")
    if any(h.get("narrative", {}).get("fact") == request["fact"]
           for h in state["history"] if isinstance(h, dict)):
        raise ValueError("Hit fact already resolved")
    if any(e["turn"] == state["turn"] for e in pc.get("confirmed_damage", [])):
        raise ValueError("one reviewed incoming exchange per committed turn")


def execute(state, rules, request, resolve, ending_projection):
    validate(state, rules, request)
    pc = state["dxd"]
    hp = pc["hitpoints"]
    before = hp["current"]
    event = "damage:" + request["fact"]
    roll = dxd_damage.unopposed(f"{state['seed']}:{state['turn']}:{event}", **RATING)
    allocation = dxd_damage.ordinary_allocation(
        damage=roll["damage"], carry_over_injury=roll["carry_over_injury"],
        remaining_hp=before, for_dm=dxd.attribute_dm(pc["attributes"]["FOR"]))
    if allocation["hitpoint_loss"]:
        dxd_hitpoints.lose(hp, allocation["hitpoint_loss"])
    injury = allocation["bodypoint_loss"]
    if injury:
        dxd_injury.apply(pc["injury"], injury)
        # Book VII Injuring Body Parts: any actual Injury adds one Weariness.
        dxd_conditions.add(pc["concerns"], weariness=1)
    receipt = {"fact": request["fact"], "source": SOURCE, "turn": state["turn"],
               "at": state["time"], "roll": roll, "allocation": allocation}
    pc.setdefault("confirmed_damage", []).append(receipt)
    state["last_result"] = {"action": event, "success": roll["result"]["passed"],
                            "confirmed_damage": receipt}
    if dxd_injury.projection(pc["injury"])["status"] == "dead":
        state["ending"] = ending_projection(state, rules, "character_death", event)
        receipt["morale"] = "incapacitated"
        return
    if dxd_hitpoints.incapacitated(pc):
        receipt["morale"] = "incapacitated"
        return
    # One Fear Test for the exchange. Injury takes priority over Mortified;
    # never double-charge the same Fear category in a committed turn.
    mortified = (roll["damage"] > 0 and
                 (2 * (hp["capacity"] - hp["current"]) > hp["capacity"]
                  or hp["current"] < roll["damage"]))
    trigger = "injury" if injury else "mortified" if mortified else None
    if trigger is None:
        receipt["morale"] = "not_triggered"
    elif any(e["kind"] == "fear" and e["turn"] == state["turn"]
             for e in pc["morale"]["events"]):
        receipt["morale"] = "fear_already_resolved_this_turn"
    else:
        hazard = {"kind": "fear", "trigger": trigger}
        # Reuse pending_morale gating and projection, without pretending an
        # authored action or Inspiration Flashback occurred.
        state["pending_morale"] = {"action": event, "compiled": {"morale_success": hazard},
                                  "confirmed_damage": True}
        receipt["morale"] = "pending"
        state["last_result"]["pending_morale"] = True
    dxd_conditions.refresh_sleep_limit(pc["concerns"], pc["activity"], pc["attributes"])


def resolve_pending(state, rules, request, resolve):
    pending = state["pending_morale"]
    hazard = pending["compiled"]["morale_success"]
    spec = dxd_morale.specification(hazard["kind"], hazard["trigger"])
    event = pending["action"] + ":morale"
    spec["morale_event"] = event
    _, choice = dice_allocation.split({"action": pending["action"], "dice": request["dice"]}, rules)
    dice_allocation.validate(state, rules, spec, choice)
    resolve(state, rules, {"id": event, "test": spec, "dice_choice": choice})
    pc = state["dxd"]
    result = pc["tests"][-1]["result"]
    reaction = dxd_morale.apply(pc["morale"], pc["concerns"], **hazard,
        result=result, event=event, turn=state["turn"], grit=pc["skills"].get("Grit", 0))
    pc["confirmed_damage"][-1]["morale"] = reaction
    state["last_result"]["confirmed_damage"] = pc["confirmed_damage"][-1]
    state["last_result"].pop("pending_morale", None)
    del state["pending_morale"]
    dxd_conditions.refresh_sleep_limit(pc["concerns"], pc["activity"], pc["attributes"])

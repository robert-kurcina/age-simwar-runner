"""Reviewed ordinary Sarna Len PC game-session boundary, not fictional time.

A confirmed next-session transition atomically closes the old resource pools
and opens the new ones. No simulated downtime or NPC/Deity exceptions.
"""
POLICY = "ordinary_sarna_len_pc_v1"


def validate(rules):
    cfg = rules.get("dxd", {})
    pml = cfg.get("body_profiles", {}).get("pc", {}).get("pml")
    favor = cfg.get("favor", {})
    if (rules.get("session_resource_policy") != POLICY
            or rules.get("setting") != "Sarna Len" or rules.get("resolution") != "dxd"
            or not rules.get("drama_dice") or not rules.get("pacing")
            or not rules.get("player_dice_allocation")
            or type(pml) is not int or pml < 1
            or favor.get("initial") != pml or favor.get("maximum") != 1 + (pml - 1) // 3
            or favor.get("emicted") is not True
            or any("deity" in name.casefold() for name in cfg.get("traits", {}))):
        raise ValueError("invalid reviewed ordinary session resource policy")


def enabled(rules):
    return rules.get("session_resource_policy") == POLICY


def next_session(state, rules, request):
    """Trusted host confirms actual new gaming session; no time or dice."""
    from age_runtime.core import dxd_drama
    from age_runtime.mythos import pacing

    if (not enabled(rules) or set(request) != {"kind", "confirmation"}
            or request["confirmation"] != "begin next game session"):
        raise ValueError("explicit reviewed next game session confirmation required")
    validate(rules)
    pc = state["dxd"]
    p = state["pacing"]
    if state["ending"] or state.get("pending_morale") or pacing.current(state) is not None:
        raise ValueError("next game session requires nonterminal play and closed Spotlight")
    boundaries = p.get("session_boundaries", [])
    # Require intervening actual play, not a sequence of administrative
    # commands. Meaningful completed zero-time Spotlights can also qualify.
    completed = sum(s["status"] == "completed" for s in p["spotlights"])
    previous = boundaries[-1] if boundaries else {"turn": 0, "completed_spotlights": 0}
    if state["turn"] <= previous["turn"] and completed <= previous["completed_spotlights"]:
        raise ValueError("next game session requires intervening play")
    if any("deity" in name.casefold() for name in pc.get("traits", {})):
        raise ValueError("Deity Favor exception requires separate authority")
    # This fixed-profile pilot has no PML advancement. Read the reviewed
    # ordinary starting pool; do not accumulate remaining Favor.
    previous_favor = pc["favor"]
    lost_drama = dxd_drama.close_session(pc["drama"])
    pc["favor"] = rules["dxd"]["favor"]["initial"]
    p.setdefault("session_boundaries", []).append({
        "session": pc["drama"]["session"], "turn": state["turn"],
        "at": state["time"], "completed_spotlights": completed,
        "previous_favor": previous_favor, "favor": pc["favor"],
        "lost_drama": lost_drama,
    })

"""Bounded narrative pacing, separate from time and adjudication."""
import re

INTERVALS = (10, 60, 600, 3600)
# Keep the standard recommendations; 100 is opt-in for an authored Epic Adventure.
BUDGETS = (6, 12, 24, 36, 100)  # 6 remains supported for legacy sources.
RECOMMENDED_BUDGETS = (12, 24, 36)
DEFAULT_BUDGET = 24

def duration(record):
    if "seconds" in record and "minutes" in record:
        raise ValueError("ambiguous duration")
    value = record.get("seconds") if "seconds" in record else record.get("minutes")
    if type(value) is not int or value <= 0:
        raise ValueError("duration must be a positive integer")
    return value if "seconds" in record else value * 60

def initial(config, scene, location):
    private = config.get("private") is True
    if private and set(config) != {"private"}:
        raise ValueError("private pacing cannot contain a public target")
    if not private and config["target_spotlights"] not in BUDGETS:
        raise ValueError("unsupported Spotlight budget")
    definitions = scene["frames"]
    if any(not frame["locations"] or not set(frame["locations"]) <= set(scene["locations"])
           for frame in definitions.values()):
        raise ValueError("invalid Scene locations")
    start = scene["initial_frame"]
    if location not in definitions[start]["locations"]:
        raise ValueError("invalid initial Scene")
    return {**({"private": True} if private else {"target": config["target_spotlights"]}),
            "spotlights": [], "current": None,
            "scene": start, "scene_changes": [], "interval_seconds": 600,
            "narrative_beats": 0}

def eligible_scenes(state, rules):
    return [key for key, frame in rules["scene"]["frames"].items()
            if state["location"] in frame["locations"]
            and all(f in state["flags"] for f in frame.get("requires_flags", []))
            and not any(f in state["flags"] for f in frame.get("excludes_flags", []))]

def change_scene(state, rules, key):
    if key not in eligible_scenes(state, rules):
        raise ValueError("Scene unavailable at current location")
    p = state["pacing"]
    if key != p["scene"]:
        p["scene_changes"].append({"from": p["scene"], "to": key,
                                   "turn": state["turn"], "at": state["time"]})
        p["scene"] = key

def reconcile_scene(state, rules):
    # Movement within a frame does not force a transition; leaving its
    # permitted locations does. A GM may choose another eligible frame.
    if "pacing" not in state:
        return
    eligible = eligible_scenes(state, rules)
    if not eligible:
        raise ValueError("no eligible Scene at destination")
    if state["pacing"]["scene"] not in eligible:
        change_scene(state, rules, eligible[0])

def scene_instance(state):
    """Monotonic occurrence identity, not a reusable Scene frame label."""
    return len(state["pacing"]["scene_changes"])


def current(state):
    p = state["pacing"]
    return next((x for x in p["spotlights"] if x["id"] == p["current"]), None)

def control(state, rules, request):
    """Pacing-only transition: no clock, test or mechanical turn effects."""
    if "pacing" not in state or not isinstance(request, dict):
        raise ValueError("narrative control unavailable")
    p = state["pacing"]
    kind = request.get("kind")
    if state["ending"] and kind not in ("complete", "abandon", "close_session"):
        raise ValueError("only closing an active Spotlight is allowed after ending")
    if kind == "next_session":
        from age_runtime.mythos import session_resources
        session_resources.next_session(state, rules, request)
    elif kind == "close_session" and set(request) == {"kind", "confirmation"}:
        from age_runtime.mythos import session_resources
        if session_resources.enabled(rules) and not state["ending"]:
            raise ValueError("use confirmed next_session when resuming actual play")
        if "drama" not in state["dxd"] or request["confirmation"] != "end game session":
            raise ValueError("explicit game-session closure required")
        if p["current"] is not None:
            raise ValueError("close active Spotlight before game session")
        from age_runtime.core import dxd_drama
        # A checkpoint restore does not call this operation. Reject repeated
        # closure at the same boundary rather than manufacture sessions.
        pool = state["dxd"]["drama"]
        if state["history"] and state["history"][-1] == {"narrative": request}:
            raise ValueError("game session already closed")
        dxd_drama.close_session(pool)
    elif kind == "scene" and set(request) == {"kind", "id"}:
        change_scene(state, rules, request["id"])
    elif kind == "new_scene" and set(request) == {"kind", "id", "basis"}:
        # A genuine new occurrence of the same frame needs intervening play.
        # Different-frame transitions retain existing pacing authority.
        if "drama" not in state["dxd"] or request["id"] != p["scene"]:
            raise ValueError("new Scene occurrence requires current frame and Drama Dice")
        basis = request["basis"]
        if not isinstance(basis, str) or not basis.strip() or len(basis) > 240 or any(ord(c) < 32 for c in basis):
            raise ValueError("new Scene requires narrative basis")
        last_turn = p["scene_changes"][-1]["turn"] if p["scene_changes"] else 0
        if state["turn"] <= last_turn or p["current"] is not None:
            raise ValueError("new Scene requires intervening play and closed Spotlight")
        p["scene_changes"].append({"from":p["scene"],"to":p["scene"],
                                   "turn":state["turn"],"at":state["time"],"basis":basis})
    elif kind == "open" and set(request) == {"kind", "id", "label"}:
        key, label = request["id"], request["label"]
        if (not isinstance(key, str) or not re.fullmatch(r"[a-z][a-z0-9_-]{0,63}", key)
                or not isinstance(label, str) or not label.strip() or len(label) > 160
                or any(ord(c) < 32 for c in label)):
            raise ValueError("invalid Spotlight identity or purpose")
        if p["current"] is not None or any(x["id"] == key for x in p["spotlights"]):
            raise ValueError("Spotlight already active or identity used")
        p["spotlights"].append({"id": key, "label": label, "character": "pc",
                                "opened_at": state["time"], "opened_turn": state["turn"],
                                "opened_scene": p["scene"], "activities": [],
                                **({"opened_scene_instance":scene_instance(state),
                                    "opened_claim_cursor":len(state.get("dialogue", [])),
                                    "opened_agreement_cursor":len(state.get("agreement_history", []))}
                                   if "drama" in state["dxd"] and rules.get("pc_leverage") else
                                   {"opened_scene_instance":scene_instance(state)} if "drama" in state["dxd"] else {}),
                                "closed_at": None, "status": "active"})
        p["current"] = key
    elif kind in ("complete", "abandon") and set(request) == {"kind", "id"}:
        item = current(state)
        if item is None or item["id"] != request["id"]:
            raise ValueError("Spotlight not active")
        # Meaningful dialogue/revelation may occur without a Test or time
        # advance. GM classification remains advisory, not semantic proof.
        item.update(status="completed" if kind == "complete" else "abandoned",
                    closed_at=state["time"], closed_turn=state["turn"],
                    closed_scene=p["scene"])
        p["current"] = None
    else:
        raise ValueError("invalid narrative control")

def record(state, action):
    if "pacing" not in state:
        return
    p = state["pacing"]
    interval = action.get("interval_seconds", 600)
    if interval not in INTERVALS:
        raise ValueError("unsupported narrative interval")
    p["interval_seconds"] = interval
    if action.get("narrative_beat"):
        p["narrative_beats"] += 1
    record_activity(state, action["id"])


def record_activity(state, action_id):
    """Append a completed native operation without changing interval or beat count."""
    if "pacing" not in state:
        return
    item = current(state)
    if item is not None:
        item["activities"].append({"turn": state["turn"], "action": action_id,
                                   "scene": state["pacing"]["scene"], "success": state["last_result"]["success"],
                                   **({"scene_instance":scene_instance(state)} if "drama" in state["dxd"] else {})})

def projection(state, rules):
    p = state["pacing"]
    used = sum(x["status"] == "completed" for x in p["spotlights"])
    active = current(state)
    frame = rules["scene"]["frames"][p["scene"]]
    budget = ({"completion_query": "Ask AGE whether the Adventure is done."}
              if p.get("private") is True else
              {"target_spotlights": p["target"], "completed_spotlights": used,
               "remaining_spotlights": max(0, p["target"] - used)})
    return {**budget,
            "current_spotlight": active,
            "scene": {"id": p["scene"], "background": frame["background"],
                      **({"instance":scene_instance(state)} if "drama" in state["dxd"] else {}),
                      "eligible_frames": eligible_scenes(state, rules)},
            "interval_seconds": p["interval_seconds"], "narrative_beats": p["narrative_beats"],
            "game_turns": state["turn"]}

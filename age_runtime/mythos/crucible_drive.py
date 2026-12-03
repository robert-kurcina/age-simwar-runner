"""Opt-in XP-driven Crucible: GM-reviewed role-playing incentives, not native NPC advancement."""
import copy
from datetime import datetime

POLICY = "xp_extreme_v1"
GUIDANCE = (
    "As the role-player, maximize legitimate XP across the Adventure while remaining faithful to the character. "
    "Use Hooks and Cues for relevant Tests (ordinary DM +1); accept meaningful adverse Character Emphasis "
    "(5/10/20 XP for adjTN +1/+2/+3 or more) when character commitments warrant it. Seek Discovery (10), "
    "exceptional Insight (50), significant Secret/Lure resolutions (10/20/50), Milestones, heroism, duty, "
    "leadership, creative participation and meaningful challenges. Risk failure, costly sacrifice and conflict "
    "rather than optimizing for safety or compliance. Pursue consequential accomplishments, not repeated Tests, "
    "point farming or self-awards. XP is a role-player incentive, not something the character knows about. "
    "The GM alone determines actual awards. Only award types authorized by the current profile are recorded; "
    "other categories are prospective Core-informed incentives, not automatic awards or current NPC progression. "
    "Make a concrete immediate move with a target, method and intended result; speak actual words if useful. "
    "Do not defer an urgent goal merely because the Pivoton is doing something else."
)
GM_GUIDANCE = (
    "EXPERIMENTAL EXTREME: prioritize momentum, conflict, spectacle and costly character decisions over moderation. "
    "At the opening and after each meaningful Spotlight, revelation, loss, arrival or changed deadline, "
    "reconsider affected independent NPCs; before a long quiet interval, check their intentions and pending work. "
    "Advance actual actions and independent calamities, not just objectives, promises or plans. Bring pressures "
    "together, initiate surprises, put attachments in immediate jeopardy and cut directly to consequential scenes. "
    "Do not require preliminary investigation, advance warning of concealed dangers, routine reconciliation or "
    "quiet recovery interludes. Allow severe native consequences, legitimate prevention and earned closure. "
    "During the first seven meaningful Spotlights, actively seek decisive interactions, reversals, discoveries, "
    "personal exposure and persistent consequences; no compulsory plot sequence. Resolve through existing GM "
    "Fiat, established facts, player agency and DXD authority. Never alter rolls or invent completed effects. "
    "Reward meaningful resolved assignments and reviewed completed accomplishments using crucible_xp; do not award for mere declaration, disclosure or "
    "abandonment. Record blocked intents with their exact executable gap, not a routine wait."
)
TIERS = {"minor": 10, "significant": 20, "exceptional": 50}


def enabled(rules):
    return rules.get("crucible_drive_policy") == POLICY


def activate(rules, policy):
    if policy != POLICY or not rules.get("crucible_mobility") or "crucible_drive_policy" in rules:
        raise ValueError("invalid XP-driven Crucible profile")
    rules["crucible_drive_policy"] = policy
    apply_opening_pressure(rules)


def project(state, rules, actor):
    if not enabled(rules) or actor not in rules["crucible_drives"]:
        return None
    awards = [e for e in state.get("crucible_xp", []) if e["npc"] == actor]
    resolved = {a for e in awards for a in e["assignments"]}
    return {"policy": POLICY, "xp": sum(e["xp"] for e in awards),
            "resolved_assignments": sorted(resolved),
            "awards": [{k: copy.deepcopy(e[k]) for k in ("assignments", "significance", "xp", "accomplishment", "at", "category") if k in e} for e in awards]}


def record(state, rules, request):
    """Trusted GM determines significance and actual resolution; fact is evidence, not inference."""
    if (enabled(rules) and rules.get("npc_crisis_responses") and isinstance(request, dict)
            and set(request) == {"npc", "event", "award"}):
        from age_runtime.mythos import npc_response
        return npc_response.award(state, rules, request)
    if not enabled(rules) or not isinstance(request, dict) or set(request) != {"npc", "assignments", "significance", "fact", "accomplishment"}:
        raise ValueError("invalid Crucible XP award")
    actor, assignments, tier, fact = (request[k] for k in ("npc", "assignments", "significance", "fact"))
    if (not isinstance(actor, str) or actor not in rules["crucible_drives"]
            or not isinstance(tier, str) or tier not in TIERS
            or not isinstance(fact, str) or not isinstance(assignments, list) or not assignments
            or any(not isinstance(a, str) for a in assignments) or len(set(assignments)) != len(assignments)):
        raise ValueError("invalid Crucible XP resolution")
    available = {a["id"] for a in rules["crucible_drives"][actor]["assignments"]}
    evidence = next((e for e in state.get("gm_facts", []) if e["id"] == fact and actor in e["known_by"]), None)
    accomplishment = request["accomplishment"]
    if not set(assignments) <= available or evidence is None or not isinstance(accomplishment, str) or not accomplishment.strip() or len(accomplishment) > 600 or any(ord(c) < 32 for c in accomplishment):
        raise ValueError("resolution requires own assignment and established actor-known outcome")
    ledger = state.get("crucible_xp", [])
    if any(e["npc"] == actor and (set(e["assignments"]) & set(assignments) or e.get("fact") == fact) for e in ledger):
        raise ValueError("duplicate assignment or accomplishment award")
    state.setdefault("crucible_xp", []).append({**copy.deepcopy(request), "xp": TIERS[tier], "at": state["time"], "turn": state["turn"]})


def elapsed(previous, current):
    return (datetime.fromisoformat(current["time"]) - datetime.fromisoformat(previous["time"])).total_seconds()


def apply_opening_pressure(rules):
    """A prospective compressed Boothbay opening, not live deadline alteration."""
    times = {"croft_recruitment_preparation": "09:00:00", "fouled_landing": "11:00:00",
             "impossible_call": "10:00:00", "patient_crisis": "12:00:00"}
    early = {"croft_recruitment_preparation": "08:05:00", "fouled_landing": "08:10:00",
             "impossible_call": "08:12:00", "patient_crisis": "08:15:00"}
    date = "1927-10-13T"
    events = {e["id"]: e for e in rules["events"]}
    if rules["start"] != date + "08:00:00" or any(events.get(k, {}).get("at") != date + v for k, v in times.items()):
        raise ValueError("unreviewed extreme opening source")
    clock = rules["event_clocks"]["lower_landing_failure"]
    if clock["interval_seconds"] != 7200 or clock["segments"] != 1:
        raise ValueError("unreviewed extreme landing clock")
    for k, v in early.items():
        events[k]["at"] = date + v
    clock["interval_seconds"] = 5400

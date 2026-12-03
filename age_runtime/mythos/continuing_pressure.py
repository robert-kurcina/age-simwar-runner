"""GM-reviewed continuing PC exposure; ordinary DXD Stress, not a horror meter."""
import copy
from age_runtime.core import dxd_conditions
from age_runtime.mythos import gm_facts

GUIDANCE = (
    "Develop established predicaments across Scenes. Let their physical, psychological and interpersonal "
    "consequences change the next situation. Review actual continuing distress, distinct Morale triggers, "
    "relationships and voluntary Emotional Commitment for both the Pivoton and Major NPCs. "
    "For continuing awake PC exposure establish continuing_pressure with kind=set, fact, scope=local/personal, "
    "interval_seconds=60/600/3600 and basis. Choose the interval from actual intensity. Use local for an "
    "environment, personal for a continuing predicament that travels with the character. This credits native "
    "Stress per completed interval across Actions, interruptions and Spotlights. Transfer to a newly established "
    "source or intensity with another set; use kind=end and basis when the exposure ends. The prior Stress "
    "remains. Local pressure ends on departure; sleep or incapacity breaks awake exposure continuity. "
    "Review pressure at changed circumstances and before extended elapsed time, including actual relief and new dangers. Use one dominant "
    "environmental rate, not stacked rates; use distinct native Morale and relationship effects where applicable. "
    "An active rate replaces action-local timed Stress; do not charge that exposure twice. "
    "Show the actual consequences and invite player portrayal of Stress Degrees."
)


def enabled(rules):
    return bool(rules.get("narrative_establishment") and rules.get("injury_accounting") == "cumulative_v1")


def record(state, rules, request):
    if not enabled(rules) or not isinstance(request, dict):
        raise ValueError("continuing pressure unavailable")
    basis = gm_facts._text(request.get("basis"), 600)
    old = state.get("continuing_pressure")
    if request.get("kind") == "end" and set(request) == {"kind", "basis"}:
        if not old:
            raise ValueError("no continuing pressure to end")
        state.pop("continuing_pressure")
        return
    if (set(request) != {"kind", "fact", "scope", "interval_seconds", "basis"}
            or request["kind"] != "set" or request["scope"] not in ("local", "personal")
            or type(request["interval_seconds"]) is not int or request["interval_seconds"] not in (60, 600, 3600)
            or not isinstance(request["fact"], str)):
        raise ValueError("invalid continuing pressure specification")
    facts = gm_facts.projection(state, actor="pc")
    fact = next((f for f in facts if f["id"] == request["fact"] and "superseded_by" not in f), None)
    if (fact is None or fact["location"] not in (None, state["location"])
            or (request["scope"] == "local" and fact["location"] != state["location"])
            or state["dxd"]["activity"]["status"] != "awake"):
        raise ValueError("pressure requires current PC-known local or personal fact")
    rate = request["interval_seconds"]
    # A reviewed change of source at the same rate is continuous; changing rate
    # starts a new complete interval. Never reset accumulated native Stress.
    remainder = old["remainder"] if old and old["interval_seconds"] == rate else 0
    state["continuing_pressure"] = {"fact": fact["id"], "scope": request["scope"],
        "location": fact["location"] if request["scope"] == "local" else None,
        "interval_seconds": rate, "basis": basis, "at": state["time"],
        "remainder": remainder, "elapsed_seconds": 0, "awarded": 0}


def active(state, mode):
    entry = state.get("continuing_pressure")
    if not entry or mode in ("sleep", "incapacitated"):
        return False
    if entry["scope"] == "local" and (mode == "travel" or state["location"] != entry["location"]):
        return False
    return any(f["id"] == entry["fact"] and "superseded_by" not in f
               for f in gm_facts.projection(state, actor="pc"))


def boundary(state, mode):
    if active(state, mode):
        entry = state["continuing_pressure"]
        return entry["interval_seconds"] - entry["remainder"]
    return None


def advance(state, seconds, mode):
    entry = state.get("continuing_pressure")
    if not entry or not seconds:
        return
    if not active(state, mode):
        if entry["scope"] == "local" and (mode == "travel" or state["location"] != entry["location"]):
            state.pop("continuing_pressure")
        else:
            entry["remainder"] = 0
        return
    count, entry["remainder"] = divmod(entry["remainder"] + seconds, entry["interval_seconds"])
    entry["elapsed_seconds"] += seconds
    entry["awarded"] += count
    pc = state["dxd"]
    dxd_conditions.add(pc["concerns"], stress=count)
    dxd_conditions.refresh_sleep_limit(pc["concerns"], pc["activity"], pc["attributes"])


def projection(state):
    return copy.deepcopy(state.get("continuing_pressure"))

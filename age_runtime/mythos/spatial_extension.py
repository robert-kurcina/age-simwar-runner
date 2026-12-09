"""AS.2: one prospective leaf of the reviewed Seal node-map, not a generator."""
import copy
import re
from datetime import datetime, timedelta

from age_runtime.mythos import gm_facts, spatial, pacing, establishment
from age_runtime.core import dxd_hitpoints

PROFILE = "seal-beneath-city-dxd-economic-qualification"


def record(state, rules, request):
    # Narrow profile gate: no general NPC mobility or incidental-person admission.
    if (state["scenario"] != PROFILE or not rules.get("narrative_establishment")
            or rules.get("npc_travel") or rules.get("incidental_people")
            or "spatial_extension" in state or state["ending"]
            or state.get("pending_morale") or gm_facts.pc_unaware(state)
            or dxd_hitpoints.incapacitated(state["dxd"])
            or state["pacing"]["current"] is not None):
        raise ValueError("spatial extension unavailable")
    from age_runtime.mythos import epistemic_shock
    if epistemic_shock.status(state).get("delay"):
        raise ValueError("spatial extension requires attentive discovery")
    fields = {"destination", "description", "route_fact", "seconds", "terrain", "return_route"}
    if not isinstance(request, dict) or set(request) != fields:
        raise ValueError("invalid spatial extension fields")
    name = request["destination"]
    if (not isinstance(name, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9 -]{0,63}", name)
            or name != name.strip() or any(establishment.normalize(name) == establishment.normalize(n)
                                            for n in rules["locations"])):
        raise ValueError("invalid or duplicate spatial destination")
    seconds = request["seconds"]
    terrain = request["terrain"]
    if (type(seconds) is not int or not 1 <= seconds <= 3600
            or not isinstance(terrain, str) or terrain not in spatial.TERRAIN_MULTIPLIER
            or type(request["return_route"]) is not bool):
        raise ValueError("invalid ordinary route cost or terrain")
    origin = state["location"]
    fid = request["route_fact"]
    fact = next((f for f in gm_facts.projection(state) if f["id"] == fid), None)
    if (not isinstance(fid, str) or fact is None or "superseded_by" in fact
            or fact["location"] != origin or "pc" not in fact["known_by"]):
        raise ValueError("spatial extension requires current local PC-known access fact")
    # GM warrants physical access and cost in the cited fact; no prose parsing.
    frame = state["pacing"]["scene"]
    if frame not in pacing.eligible_scenes(state, rules):
        raise ValueError("spatial extension requires eligible current Scene")
    if datetime.fromisoformat(state["time"]) + timedelta(seconds=seconds * spatial.TERRAIN_MULTIPLIER[terrain]) > datetime.fromisoformat(rules["end"]):
        raise ValueError("route exceeds remaining horizon")
    state["spatial_extension"] = {**copy.deepcopy(request),
        "description": establishment.text(request["description"], 600),
        "origin": origin, "frame": frame}


def effective(state, story, rules):
    """Materialize only the committed leaf at this state, never rewrite base."""
    ext = state.get("spatial_extension")
    if ext is None:
        return story, rules
    story, rules = copy.deepcopy(story), copy.deepcopy(rules)
    origin, name = ext["origin"], ext["destination"]
    config = rules["spatial"]
    rules["locations"].append(name)
    config["nodes"][name] = {"zone": config["nodes"][origin]["zone"]}
    edge = {"from": origin, "to": name, "seconds": ext["seconds"], "terrain": ext["terrain"]}
    config["edges"].append(edge)
    if ext["return_route"]:
        config["edges"].append(dict(edge, **{"from": name, "to": origin}))
    rules["scene"]["locations"][name] = ext["description"]
    rules["scene"]["frames"][ext["frame"]]["locations"].append(name)
    story["locations"].append({"name": name, "features": ext["description"], "dangers": []})
    spatial.validate(config, rules["locations"])
    return story, rules

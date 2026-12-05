"""Bounded NPC travel using authored point-map routes and the shared clock."""
from datetime import datetime, timedelta
import copy
from age_runtime.mythos import spatial, npc_time, continuity, gm_facts
from age_runtime.core import dxd_injury

def pending(state, nid):
    return next((e for e in state.get("npc_travel", []) if e["npc"] == nid and e["status"] == "traveling"), None)

def record(state, rules, request, npc_available, text):
    required = {"npc", "destination", "basis"}
    if (not rules.get("npc_travel") or not isinstance(request, dict)
            or not required <= set(request) or set(request) - required - {"objective", "route_fact", "route_nodes"}
            or ("route_fact" in request) != ("route_nodes" in request)):
        raise ValueError("invalid NPC travel")
    nid, destination = request["npc"], request["destination"]
    if not isinstance(nid, str) or nid not in state["npcs"] or not isinstance(destination, str):
        raise ValueError("invalid traveler or destination")
    npc, cfg = state["npcs"][nid], rules["npcs"][nid]
    origin = npc["location"]
    if origin is None or not npc_available(state, rules, {"npc": nid, "location": origin}):
        raise ValueError("travel requires available anchored NPC")
    if destination == origin or destination not in cfg.get("eligible_locations", [origin]):
        raise ValueError("destination outside reviewed NPC locations")
    if npc.get("activity_plan") or any(e["npc"] == nid and e["status"] == "scheduled" for e in state.get("timed_detail_events", [])):
        raise ValueError("NPC has conflicting pending event")
    # Legacy travel remains ungated. Explicitly reviewed actor-known access
    # authorizes only the selected path, not every PC-discovered route.
    reviewed = {}
    if "route_fact" in request:
        nodes, fid = request["route_nodes"], request["route_fact"]
        evidence = next((f for f in gm_facts.projection(state, actor=nid)
                         if f["id"] == fid and "superseded_by" not in f), None)
        current = next((f for f in gm_facts.projection(state)
                        if f["id"] == fid and "superseded_by" not in f), None)
        if (not rules.get("narrative_establishment") or not isinstance(fid, str)
                or evidence is None or current is None or evidence["location"] != origin
                or not isinstance(nodes, list) or len(nodes) < 2
                or any(not isinstance(n, str) for n in nodes) or len(set(nodes)) != len(nodes)
                or nodes[0] != origin or nodes[-1] != destination):
            raise ValueError("reviewed route requires current actor-known origin evidence and exact path")
        pairs = set(zip(nodes, nodes[1:]))
        config = dict(rules["spatial"], edges=[e for e in rules["spatial"]["edges"]
                      if (e["from"], e["to"]) in pairs])
        route = spatial.route(config, origin, destination, state["time"], state["flags"])
        if not route or route["nodes"] != nodes:
            raise ValueError("reviewed route not physically available")
        reviewed = {"route_fact": fid}
    else:
        config = dict(rules["spatial"], edges=[e for e in rules["spatial"]["edges"]
                      if not e.get("requires_flags") and not e.get("excludes_flags") and not e.get("opens") and not e.get("closes")])
        route = spatial.route(config, origin, destination, state["time"], [])
    if not route or not route["seconds"]:
        raise ValueError("no reviewed NPC route")
    due = datetime.fromisoformat(state["time"]) + timedelta(seconds=route["seconds"])
    if due > datetime.fromisoformat(rules["end"]) or len(state["npc_travel"]) >= 128:
        raise ValueError("NPC travel horizon or record limit")
    from age_runtime.mythos import npc_agency
    objective = npc_agency.objective_link(state, nid, request)
    basis = text(request["basis"], 240)
    npc_time.interrupt(state, nid)
    state["npc_travel"].append({"npc": nid, "origin": origin, "destination": destination,
        "route": route, "at": state["time"], "due": due.isoformat(), "status": "traveling", "basis": basis, **objective, **reviewed})

def next_boundary(state, cursor, finish):
    return min([finish] + [datetime.fromisoformat(e["due"]) for e in state.get("npc_travel", [])
                if e["status"] == "traveling" and cursor < datetime.fromisoformat(e["due"]) <= finish])

def resolve(state, rules, cursor):
    for e in state.get("npc_travel", []):
        if e["status"] != "traveling":
            continue
        if "route_fact" in e:
            # Conservative anchored travel: any actual route closure interrupts
            # this journey at the last committed anchor. No partial position.
            departure = datetime.fromisoformat(e["at"])
            for edge in spatial.trip_edges(rules["spatial"], e["route"]):
                if not spatial.edge_available(edge, departure, state["flags"]):
                    e.update(status="interrupted", resolved_at=cursor.isoformat())
                    break
                departure += timedelta(seconds=spatial.edge_seconds(edge))
            if e["status"] == "interrupted":
                continue
        if datetime.fromisoformat(e["due"]) > cursor:
            continue
        npc, cfg = state["npcs"][e["npc"]], rules["npcs"][e["npc"]]
        if (dxd_injury.incapacitated(npc.get("injury")) or npc["location"] != e["origin"] or npc["activity"]["status"] != "awake"
                or continuity.blocked(state, cfg) or not all(f in state["flags"] for f in cfg.get("requires_flags", []))):
            e["status"] = "interrupted"
        else:
            npc["location"] = e["destination"]
            e["status"] = "completed"
        e["resolved_at"] = cursor.isoformat()

def projection(state):
    return copy.deepcopy(state.get("npc_travel", [])[-12:])

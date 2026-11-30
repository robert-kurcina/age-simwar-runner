"""Small, deterministic point-map resolver; no model or external dependencies."""
from datetime import datetime, timedelta
from heapq import heappop, heappush
from age_runtime.mythos.pacing import duration

# Difficult uses the conservative half-speed end of the DXD range.
TERRAIN_MULTIPLIER = {"Clear": 1, "Rough": 2, "Difficult": 2}

def validate(config, locations):
    nodes, zones = config["nodes"], config["zones"]
    if set(nodes) != set(locations):
        raise ValueError("point map must cover scenario locations")
    for name, zone in zones.items():
        seen = {name}
        parent = zone.get("parent")
        while parent is not None:
            if parent in seen or parent not in zones:
                raise ValueError("invalid zone ancestry")
            seen.add(parent)
            parent = zones[parent].get("parent")
    if any(n["zone"] not in zones for n in nodes.values()):
        raise ValueError("unknown node zone")
    seen = set()
    for edge in config["edges"]:
        pair = (edge["from"], edge["to"])
        if pair[0] not in nodes or pair[1] not in nodes or pair[0] == pair[1] or pair in seen:
            raise ValueError("invalid or duplicate route edge")
        seen.add(pair)
        from age_runtime.mythos.events import validate_scope
        validate_scope(edge, set(locations))
        duration(edge)
        if edge["terrain"] not in (*TERRAIN_MULTIPLIER, "Impassable"):
            raise ValueError("unknown terrain grade")
        if edge.get("opens") and edge.get("closes") and edge["opens"] >= edge["closes"]:
            raise ValueError("invalid route time window")

def route(config, origin, destination, at, flags):
    """Earliest feasible route without implicit waiting; stable tie-breaking.

    Only known/unlocked edges are traversed. A time window must remain open
    for the entire crossing. The small graph uses simple paths, not a
    time-dependent shortest-path assumption that would discard later arrivals.
    """
    if origin not in config["nodes"] or destination not in config["nodes"]:
        return None
    start = datetime.fromisoformat(at)
    queue = [(0, (origin,), ())]
    while queue:
        seconds, path, grades = heappop(queue)
        if path[-1] == destination:
            return {"nodes": list(path), "seconds": seconds, "minutes": seconds / 60, "terrain": list(grades)}
        for edge in config["edges"]:
            if edge["from"] != path[-1] or edge["to"] in path:
                continue
            if (edge["terrain"] == "Impassable"
                    or not all(f in flags for f in edge.get("requires_flags", []))
                    or any(f in flags for f in edge.get("excludes_flags", []))):
                continue
            cost = duration(edge) * TERRAIN_MULTIPLIER[edge["terrain"]]
            departure = start + timedelta(seconds=seconds)
            arrival = departure + timedelta(seconds=cost)
            if edge.get("opens") and departure < datetime.fromisoformat(edge["opens"]):
                continue
            if edge.get("closes") and arrival > datetime.fromisoformat(edge["closes"]):
                continue
            heappush(queue, (seconds + cost, path + (edge["to"],), grades + (edge["terrain"],)))
    return None

def exclusion_flags(config, trip):
    """Flags that can invalidate the actual chosen path, not alternatives."""
    pairs = set(zip(trip["nodes"], trip["nodes"][1:]))
    return frozenset(flag for edge in config["edges"]
                     if (edge["from"], edge["to"]) in pairs
                     for flag in edge.get("excludes_flags", []))


def reachable(config, state):
    result = []
    for destination in sorted(config["nodes"]):
        if destination == state["location"]:
            continue
        trip = route(config, state["location"], destination, state["time"], state["flags"])
        if trip is not None:
            result.append({"destination": destination, **trip})
    return result

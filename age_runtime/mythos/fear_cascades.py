"""Fear! causal graph: reviewed metadata over existing Event Clocks.

No separate truth store, scheduler, dice, inferred knowledge or automatic
institutional decisions. Clock flags remain the executable consequences.
"""
from copy import deepcopy

DOMAINS = {"ecology", "cooptation", "institution", "disclosure"}


def validate(rules):
    graph = rules.get("fear_cascades")
    if graph is None:
        return
    if not isinstance(graph, dict) or set(graph) != {"version", "nodes"} or graph["version"] != 1:
        raise ValueError("invalid Fear cascade contract")
    nodes = graph["nodes"]
    clocks = rules.get("event_clocks", {})
    if not isinstance(nodes, dict) or not nodes:
        raise ValueError("missing Fear cascade nodes")
    if not set(nodes) <= set(clocks):
        raise ValueError("cascade node must reference existing clock")
    for key, node in nodes.items():
        if (not isinstance(node, dict)
                or set(node) != {"domain", "actor", "basis", "gm_review"}
                or node["domain"] not in DOMAINS
                or any(not isinstance(node[k], str) or not node[k].strip()
                       for k in ("actor", "basis", "gm_review"))):
            raise ValueError("invalid Fear cascade node")
        clock = clocks[key]
        if clock.get("locations"):
            raise ValueError("independent cascade cannot depend on PC location")
        if not clock.get("interval_seconds"):
            raise ValueError("cascade requires a delayed clock")
        if not clock.get("requires_flags"):
            raise ValueError("cascade requires established causal prerequisites")
        if set(clock["grant"]) & set(clock["requires_flags"]):
            raise ValueError("self-dependent cascade clock")
    # Direct causal links are derived rather than separately authored.
    edges = dependencies(rules)
    pending = set(nodes)
    while pending:
        ready = {key for key in pending if not (set(edges[key]) & pending)}
        if not ready:
            raise ValueError("cyclic Fear cascade")
        pending -= ready


def dependencies(rules):
    nodes = rules["fear_cascades"]["nodes"]
    clocks = rules["event_clocks"]
    return {key: sorted(other for other in nodes if other != key
                        and set(clocks[other]["grant"]) & set(clocks[key]["requires_flags"]))
            for key in nodes}


def projection(state, rules):
    """Private full/compact context derived from actual clock ledger and flags."""
    if "fear_cascades" not in rules or state.get("ending"):
        return None
    from age_runtime.mythos.events import seconds_to_mark
    nodes = rules["fear_cascades"]["nodes"]
    clocks = rules["event_clocks"]
    live = state["narrative_events"]["clocks"]
    flags = set(state["flags"])
    links = dependencies(rules)
    result = []
    for key, node in nodes.items():
        cfg, current = clocks[key], live[key]
        missing = sorted(set(cfg.get("requires_flags", [])) - flags)
        blockers = sorted(set(cfg.get("excludes_flags", [])) & flags)
        status = ("resolved" if current["resolved"] else "blocked" if blockers
                  else "awaiting_basis" if missing else "active")
        result.append({"clock": key, **deepcopy(node), "status": status,
                       "depends_on": links[key], "missing": missing, "blockers": blockers,
                       "marks": current["marks"], "segments": cfg["segments"],
                       "next_mark_seconds": seconds_to_mark(current, cfg) if status == "active" else None,
                       "effects": list(cfg["grant"]) if current["resolved"] else [],
                       "last_mark": next((e["at"] for e in reversed(state["narrative_events"]["ledger"])
                                          if e.get("clock") == key), None)})
    return {"nodes": result,
            "authority": "GM only. A flag is an established consequence, not proof of what any actor knows. Review actual disclosure, evidence, jurisdiction, means, competing objectives and access before establishing further action. Pending nodes are not events. Do not narrate hidden developments as observed."}

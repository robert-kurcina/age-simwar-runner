"""Read-only mystery continuity over earned propositions and causal clocks.

A thread is a reviewed question, not an answer or a second truth store.
The GM determines significance, resolution, and player belief.
"""
from age_runtime.mythos import epistemic

DEPTHS = {"personal", "conspiratorial", "ecological", "technological", "cosmological"}


def validate(rules):
    cfg = rules.get("mystery_graph")
    if cfg is None:
        return
    if not isinstance(cfg, dict) or set(cfg) != {"version", "threads"} or cfg["version"] != 1:
        raise ValueError("invalid mystery graph")
    threads = cfg["threads"]
    if not isinstance(threads, dict) or not threads:
        raise ValueError("missing mystery threads")
    propositions = rules.get("propositions", {})
    clocks = rules.get("event_clocks", {})
    for key, thread in threads.items():
        if (not isinstance(key, str) or not key.strip()
                or not isinstance(thread, dict)
                or set(thread) != {"question", "depth", "evidence", "related", "clocks", "review"}
                or thread["depth"] not in DEPTHS
                or any(not isinstance(thread[k], str) or not thread[k].strip()
                       for k in ("question", "review"))):
            raise ValueError("invalid mystery thread")
        for field, allowed in (("evidence", propositions), ("related", threads), ("clocks", clocks)):
            values = thread[field]
            if (not isinstance(values, list) or any(not isinstance(x, str) for x in values)
                    or len(values) != len(set(values)) or not set(values) <= set(allowed)):
                raise ValueError("invalid mystery reference")
        if not thread["evidence"] or key in thread["related"]:
            raise ValueError("mystery requires evidence and distinct related threads")


def projection(state, rules):
    """Private candidate reminders; no semantic inference or invented facts."""
    if "mystery_graph" not in rules or state.get("ending"):
        return None
    threads = rules["mystery_graph"]["threads"]
    evidence = {pid: epistemic.sources(state, rules, "pc", pid)
                for pid in rules.get("propositions", {})}
    live = state.get("narrative_events", {}).get("clocks", {})
    result = []
    for key, thread in threads.items():
        known = [{"id": pid, "kind": rules["propositions"][pid]["kind"],
                  "access": evidence[pid]} for pid in thread["evidence"] if evidence[pid]]
        related = [other for other in thread["related"]
                   if any(evidence[pid] for pid in threads[other]["evidence"])]
        result.append({"id": key, "question": thread["question"], "depth": thread["depth"],
                       "status": "encountered" if known else "latent",
                       "evidence": known, "related_with_evidence": related,
                       "clock_refs": [{"id": cid, "resolved": live[cid]["resolved"]}
                                      for cid in thread["clocks"] if cid in live],
                       "review": thread["review"]})
    return {"threads": result,
            "authority": "Private reminders only. Access is not belief or proof. Related threads are callback candidates, not established connections. GM reviews actual contradictions, resolution, relevance and player intent. Do not reveal latent questions or invent twists."}

"""Source-bound closure; no new events, knowledge, or emotional mechanics."""
from age_runtime.core import dxd_conditions, dxd_injury


def evidence_sources(rules):
    """Only authored player-facing success and observation text."""
    sources = {}
    for a in rules["actions"]:
        if a.get("discovery"):
            sources["action:" + a["id"]] = a["discovery"]
    for key, clock in rules.get("event_clocks", {}).items():
        if clock.get("observation"):
            sources["clock:" + key] = clock["observation"]
    for key, beat in rules.get("danger_beats", {}).items():
        for method, spec in beat["approaches"].items():
            text = spec.get("success_observation", beat.get("success_observation"))
            if text:
                sources["success:" + key + ":" + method] = text
    return sources


def validate(rules):
    cfg = rules.get("consequential_closure")
    if cfg is None:
        return
    if (not isinstance(cfg, dict) or set(cfg) != {"version", "threads"}
            or type(cfg["version"]) is not int or cfg["version"] != 1
            or not isinstance(cfg["threads"], list) or len(cfg["threads"]) > 12):
        raise ValueError("invalid consequential closure")
    sources = evidence_sources(rules)
    ids = set()
    for thread in cfg["threads"]:
        if (not isinstance(thread, dict) or set(thread) != {"id", "cases"}
                or not isinstance(thread["id"], str) or not thread["id"]
                or thread["id"] in ids or not isinstance(thread["cases"], list)
                or not 1 <= len(thread["cases"]) <= 12):
            raise ValueError("invalid closure thread")
        ids.add(thread["id"])
        for case in thread["cases"]:
            if (not isinstance(case, dict) or set(case) != {"evidence", "summary"}
                    or not isinstance(case["evidence"], list)
                    or not 1 <= len(case["evidence"]) <= 8
                    or any(not isinstance(ref, str) or ref not in sources
                           for ref in case["evidence"])
                    or not isinstance(case["summary"], str)
                    or not case["summary"].strip() or len(case["summary"]) > 500
                    or any(ord(c) < 32 for c in case["summary"])):
                raise ValueError("invalid closure evidence case")


def projection(state, rules):
    """First matching reviewed case per thread; evidence, not hidden flags.

    Summaries describe witnessed or learned outcomes, not necessarily the
    latest world state. Absence of further evidence cannot prove failure,
    death, recovery or an ongoing danger.
    """
    cfg = rules.get("consequential_closure")
    if cfg is None:
        return None
    sources = evidence_sources(rules)
    known = set(state["discoveries"]) | set(state["observations"])
    facts = []
    for thread in cfg["threads"]:
        for case in thread["cases"]:
            matched = [ref for ref in case["evidence"] if sources[ref] in known]
            if matched:
                facts.append({"thread": thread["id"], "summary": case["summary"],
                              "evidence": [sources[ref] for ref in matched]})
                break
    pc = state["dxd"]
    result = {"known_consequences": facts,
              "remaining_concerns": dxd_conditions.degrees(pc["concerns"])}
    if pc.get("injury"):
        result["physical_injury"] = dxd_injury.projection(pc["injury"])
    return result


def preservation_score(score, pc):
    """Provisional trial score only, not a DXD rule or reward."""
    injury = pc.get("injury")
    if not injury:
        return score
    condition = dxd_injury.projection(injury)
    if condition["status"] == "dead":
        return 0
    # Remaining whole-body capacity caps the existing concern score.
    # Even a small Injury must reduce a perfect score.
    cap = max(0, min(100, 100 * condition["bodypoints"] // condition["capacity"]))
    return min(score, cap)

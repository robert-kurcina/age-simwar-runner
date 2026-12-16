"""Private, scripted matrix qualification. No external inference or source upload.

The policy is deliberately simple: prefer feasible actions that improve the
specified actor-visible goals, or use an explicit ordered action preference.
Reports are referee-only and are not evidence of independent LLM competence.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
from time import perf_counter

from strategic.runtime import private_play as play
from strategic.runtime.draft_rehearsal import start_rehearsal
from strategic.runtime.inference_context import project
from strategic.runtime.runner import digest, save


def size(value):
    return len(json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))


def choose(choices, preference=None, goals=None):
    """One feasible order, or explicit scripted restraint; no invented effects."""
    feasible = [row for row in choices["alternatives"]
                if row["opening_feasibility"] == "within_opening_limits"]
    if preference is not None:
        by_id = {row["id"]: row for row in feasible}
        return next((action for action in preference if action in by_id), None)
    priorities = goals or []
    def distance(value, goal):
        threshold = goal["threshold"]
        comparison = goal["comparison"]
        if comparison == "at_least":
            return max(0, threshold - value)
        if comparison == "at_most":
            return max(0, value - threshold)
        return abs(value - threshold)

    def score(row):
        changes = {g["goal"]: g for g in row["goal_tradeoffs"]}
        total = 0
        for i, goal in enumerate(priorities):
            change = changes.get(goal["id"])
            if change is not None:
                improvement = (distance(change["before"], goal) -
                               distance(change["isolated_if_fulfilled"], goal))
                total += (len(priorities) - i) * improvement
        return total
    candidates = sorted(feasible, key=lambda row: (-score(row),
                        (row["cost"] or {}).get("amount", 0), row["id"]))
    return candidates[0]["id"] if candidates and score(candidates[0]) > 0 else None


def goal_specs(observation):
    return observation.get("faction_strategy", {}).get("goals", [])


def measure(session, checkpoint):
    """Measure actual local replay wall time and UTF-8 JSON size, not tokens."""
    start = perf_counter()
    verified = play.verify(play.read(checkpoint))
    elapsed = perf_counter() - start
    if digest(verified) != digest(session):
        raise ValueError("checkpoint mismatch after reload")
    brief = play.briefing(verified)
    return {"turn": brief["turn"], "checkpoint_digest": digest(verified),
            "checkpoint_bytes": checkpoint.stat().st_size,
            "reload_verify_ms": round(elapsed * 1000, 3),
            "full_brief_bytes": size(brief),
            "projected_brief_bytes": size(project(brief))}


def run_case(inventory, scenario, actor, preference, output):
    """Execute one fresh run and preserve every resolved checkpoint boundary."""
    session = start_rehearsal(inventory, scenario, actor)
    spec = session["header"]["compiled"]["scenario"]
    if not spec.get("matrix_effects") or spec.get("dynamic_negotiation"):
        raise ValueError("qualification requires a non-negotiating matrix scenario")
    if preference is not None:
        owned = {key for key, action in spec["action_catalog"].items()
                 if actor in action["actors"]}
        if (not isinstance(preference, list) or any(not isinstance(a, str) or a not in owned
                for a in preference) or len(set(preference)) != len(preference)):
            raise ValueError("preference must contain distinct owned action IDs")
    output.mkdir(mode=0o700, parents=False, exist_ok=False)
    opening = output / "turn-000.json"
    save(opening, session)
    measurements = [measure(session, opening)]
    # Separate the opening state from actor routing so perspectives can be compared.
    base = digest({k: v for k, v in spec.items() if k not in ("id", "model_factions")})
    matrix = spec["matrix_properties"]
    turns = []
    first_bound = {}
    fulfillment = Counter()
    isolated_no_change = Counter()
    while not play.briefing(session)["complete"]:
        brief = play.briefing(session)
        before = session["state"]
        turn = brief["turn"]
        player = choose(brief["consequential_choices"], preference, goal_specs(brief))
        if player is not None:
            session = play.update(session, request=player)
        else:
            session = play.record_decision(session, digest(session), "qualification-wait-" + str(turn),
                                           "Scripted deliberate restraint")
        responses, packet_sizes = {}, {}
        for other in play.pending_factions(session):
            packet = play.model_inference(session, other)
            legacy = play.model_decision_brief(session, other)
            packet_sizes[other] = {"compact_bytes": size(packet), "legacy_bytes": size(legacy)}
            action = choose(packet["consequential_choices"],
                            goals=goal_specs(packet["observation"]))
            responses[other] = {"packet_id": packet["packet_id"], "action": action}
        session = play.resolve_turn(session, digest(session), responses)
        state = session["state"]
        records = [r for r in state["requests"] if r["turn"] == turn]
        for record in records:
            fulfillment[record.get("fulfillment", record["status"])] += 1
            effects = record.get("matrix_contribution", {})
            if effects and all(max(matrix[k]["minimum"], min(matrix[k]["maximum"],
                    before["values"][k] + delta)) == before["values"][k]
                    for k, delta in effects.items()):
                isolated_no_change[record["actor"]] += 1
        for key, bounds in matrix.items():
            value = state["values"][key]
            if value in (bounds["minimum"], bounds["maximum"]):
                first_bound.setdefault(key, {"turn": state["turn"], "value": value})
        # Private referee evidence: actual contributions and net changes are
        # separate. Net changes are not attributed to individual orders.
        turns.append({"turn": turn, "player_action": player,
                      "faction_actions": {a: r["action"] for a, r in responses.items()},
                      "packet_sizes": packet_sizes,
                      "requests": records,
                      "matrix_changes": {key: {"before": before["values"][key],
                                         "after": state["values"][key]}
                                         for key in matrix if before["values"][key] != state["values"][key]}})
        checkpoint = output / ("turn-%03d.json" % state["turn"])
        save(checkpoint, session)
        measurements.append(measure(session, checkpoint))
    final = play.briefing(session)
    report = {"qualification": "scripted-mechanical-only", "actor": actor,
              "scenario": scenario, "opening_basis_digest": base,
              "strategy": {"preference": preference, "opposition": "actor-local weighted goal-distance heuristic v2"},
              "turns": turns, "measurements": measurements,
              "first_boundary_hit": first_bound, "fulfillment": dict(fulfillment),
              "isolated_no_change": dict(isolated_no_change),
              "final_objective_outcomes": final["objective_outcomes"],
              "final_values": session["state"]["values"],
              "replay_verified": True,
              "limitations": "No LLM inference, historical approval, causal attribution or experiential qualification."}
    save(output / "report.json", report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("cases", type=Path, help="JSON array of scenario, actor, preference (null=goal heuristic, []=restraint)")
    parser.add_argument("output", type=Path, help="New private output directory outside the repository")
    args = parser.parse_args(argv)
    cases = json.loads(args.cases.read_text(encoding="utf-8"))
    if not isinstance(cases, list) or not cases or len(cases) > 16:
        parser.error("provide 1–16 explicit cases")
    for case in cases:
        if (not isinstance(case, dict) or set(case) != {"scenario", "actor", "preference"}
                or any(not isinstance(case[k], str) or not case[k] for k in ("scenario", "actor"))):
            parser.error("invalid case fields")
    args.output.mkdir(mode=0o700, parents=False, exist_ok=False)
    summaries = []
    for i, case in enumerate(cases, 1):
        report = run_case(args.inventory, case["scenario"], case["actor"],
                          case["preference"], args.output / ("case-%02d" % i))
        summaries.append({k: report[k] for k in ("actor", "scenario", "opening_basis_digest",
                          "strategy", "final_objective_outcomes", "final_values", "first_boundary_hit",
                          "fulfillment", "isolated_no_change", "replay_verified")})
    save(args.output / "comparison.json", {"qualification": "scripted-mechanical-only", "cases": summaries})
    print("Completed %d scripted cases; private evidence saved to %s" % (len(summaries), args.output))


if __name__ == "__main__":
    main()

"""Exhaustive bounded analysis for small deterministic fixtures."""
from collections import deque, defaultdict
from .engine import require, integer


def analyze(model, max_states=100000, clean=None):
    """Count distinct modeled states, not histories or probabilities.

    'clean' is an optional validated predicate selecting preferred goal states.
    Track edge participation, even when several actions lead to the same state.
    No complete metrics are asserted if the state budget is exhausted.
    """
    require(integer(max_states) and max_states > 0, "invalid search budget")
    if clean is not None:
        model.check_pred(clean)
    seen = {model.initial}
    queue = deque([model.initial])
    reverse = defaultdict(list)
    goals = set()
    failures = 0
    dead_ends = 0
    while queue:
        s = queue.popleft()
        status = model.status(s)
        if status == "goal":
            goals.add(s)
            continue
        if status == "failure":
            failures += 1
            continue
        actions = model.available(s)
        if not actions:
            dead_ends += 1
        for aid in actions:
            dst, _ = model.step(s, aid)
            if dst not in seen:
                if len(seen) >= max_states:
                    return {"status": "unknown", "discovered": len(seen)}
                seen.add(dst)
                queue.append(dst)
            reverse[dst].append((s, aid))

    def methods(targets):
        reachable = set(targets)
        pending = deque(targets)
        used = set()
        while pending:
            for src, aid in reverse[pending.popleft()]:
                used.add(aid)
                if src not in reachable:
                    reachable.add(src)
                    pending.append(src)
        return sorted(used)

    preferred = {g for g in goals if clean is None or model.pred(clean, model.view(g))}
    return {"status": "complete", "reachable_states": len(seen),
            "goal_states": len(goals), "preferred_goal_states": len(preferred),
            "failure_states": failures, "dead_end_states": dead_ends,
            "earliest_goal_time": min((g.time for g in goals), default=None),
            "actions_on_goal_routes": methods(goals),
            "actions_on_preferred_routes": methods(preferred)}

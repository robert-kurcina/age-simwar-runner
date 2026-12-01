"""Non-destructive inference projections of already authorized strategic views.

This is a presentation boundary, not an observation, validation or storage
boundary. Retain current conditions and obligations; trim only known history
collections. Full inspection and institutional recall remain unchanged.
"""
from copy import deepcopy


def _recent(rows, turn, count=5, *, keep=lambda row: False):
    """Keep recent rows plus all material live records; preserve source order."""
    tail = max(0, len(rows) - count)
    return [row for i, row in enumerate(rows)
            if i >= tail or (type(row.get("turn")) is int and row["turn"] >= turn - 1)
            or keep(row)]


def _order_history(rows, turn):
    retained = _recent(rows, turn, keep=lambda r: r.get("status") == "validated_request")
    # Preserve complete multi-order judgments, not orphaned component rows.
    group_keys = ("ruling_id", "compound_id")
    for key in group_keys:
        ids = {r[key] for r in retained if key in r}
        retained = [r for r in rows if r in retained or r.get(key) in ids]
    # Model packages have no global ID; each is one decision per actor/turn.
    turns = {r["turn"] for r in retained if "package_index" in r}
    return [r for r in rows if r in retained or
            ("package_index" in r and r["turn"] in turns)]


def project(view):
    """Compact routine inference context; never mutate the source view."""
    result = deepcopy(view)
    turn = result["turn"]
    omitted = {}

    def trim(obj, key, path, select):
        if key not in obj:
            return
        before = obj[key]
        after = select(before)
        obj[key] = after
        if len(before) != len(after):
            omitted[path] = len(before) - len(after)

    trim(result, "own_requests", "own_requests", lambda rows: _order_history(rows, turn))
    # Delayed reports may be old at dispatch but newly received. Keep newly
    # received records using their observable delivery time if present.
    # For now communications are retained in full: receipt timing and linked
    # evidence need a separate qualification pass before trimming them.
    for key in ("project_results", "developments"):
        trim(result, key, key, lambda rows: _recent(rows, turn))
    # Historical matrix events are available through full scoped recall.
    trim(result.get("matrix", {}), "development_history", "matrix.development_history",
         lambda rows: rows[-5:])
    # Keep all current claims and evidence sources; only superseded assessments
    # are reduced. Preserve the latest assessment including its provenance.
    for pid, prop in result.get("propositions", {}).items():
        trim(prop, "assessments", "propositions." + pid + ".assessments",
             lambda rows: _recent(rows, turn))
    for eid, entity in result.get("established_context", {}).items():
        trim(entity, "history", "established_context." + eid + ".history",
             lambda rows: _recent(rows, turn))
    for other, rel in result.get("diplomatic_history", {}).items():
        for category in ("private_intentions", "relationship_assessments"):
            for topic, entry in rel.get(category, {}).items():
                trim(entry, "history", "diplomatic_history." + other + "." + category + "." + topic,
                     lambda rows: _recent(rows, turn))
    # Do not prune negotiation proposals: old active permissions, obligations
    # and counteroffer ancestry can be mechanically decisive.
    result["history_scope"] = {
        "policy": "Recent completed history plus all current/pending orders. "
                  "Other current facts and commitments retained. Omitted history is retrievable.",
        "omitted_counts": omitted,
        "recall": "Request exact actor-visible order turns or consult scoped institutional recall "
                  "before judging an older consequential matter. Absence is not evidence of nonexistence."
    }
    return result


def developments_at_minute(view, minute):
    """Exact read-only recall from the caller's full authorized view."""
    current = view.get("minute", view.get("elapsed_minutes"))
    if type(minute) is not int or not 0 <= minute <= current:
        raise ValueError("invalid historical minute")
    return deepcopy([r for r in view.get("matrix", {}).get("development_history", [])
                     if r["minute"] == minute])


def orders_at_turn(view, turn):
    """Exact read-only recall, scoped by the caller's authorized observation."""
    if type(turn) is not int or not 0 <= turn <= view["turn"]:
        raise ValueError("invalid historical turn")
    return deepcopy([r for r in view.get("own_requests", []) if r["turn"] == turn])

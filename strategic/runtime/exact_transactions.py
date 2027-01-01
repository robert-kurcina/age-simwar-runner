"""TP.1e.2: batch mutually authorized pinned contracts at one decision boundary.

Only separately selected, packet-bound exact orders qualify. One order per
actor ensures admitted groups have disjoint parties; all other actions remain
on the existing GM/consent path. No generic planner or new state writer.
"""
from strategic.runtime import runner, faction_deliberation as fd, strategic_interaction as gm
from strategic.runtime import strategic_settlement as ss, ferry_undertakings as u

POLICY = "TP.1e.2-exact-transactions-v1"


def prepare(scenario, state, window, choices, exchange, proposal):
    """Return a native candidate, or None; never execute or manufacture consent."""
    reviewed = gm.review(scenario, state, window, choices, exchange, proposal)
    groups = {}
    for actor in choices:
        order = fd.selected_exact_order(window, choices, actor)
        if order:
            key = runner.digest(order["undertaking"])
            groups.setdefault(key, {"contract": order["undertaking"], "actors": set()})["actors"].add(actor)
    releases = []
    closed = set()
    for _, group in sorted(groups.items()):
        contract = group["contract"]
        exact = u.contract_terms(contract)
        parties = set(exact["parties"])
        # No inference from intent, absence or hypothetical affordability.
        if group["actors"] != parties or contract not in u.options(scenario, state):
            continue
        if any(reviewed["actors"][actor]["disposition"] != "proposed"
               or reviewed["actors"][actor]["proposed_terms"] != exact["terms"]
               for actor in parties):
            continue
        offer = {"initiator": exact["payer"], "parties": exact["parties"], "undertaking": contract}
        release = ss.prepare(scenario, state, window, choices, exchange, proposal, offer)
        authorizations = ss.choice_authorizations(window, choices, proposal, release["offer"])
        if set(authorizations) != parties:
            continue
        # One exact choice per party; pinned action resources are owned by
        # consenting payers, and dependencies may not be fulfilled by this batch.
        if closed & parties:
            raise ValueError("overlapping exact batch parties")
        closed.update(parties)
        releases.append(release)
    if not releases:
        return None
    pending = sorted(a for a, assessment in reviewed["actors"].items()
                     if a not in closed and assessment["disposition"] in ("proposed", "needs_clarification"))
    body = {"revision": runner.digest(state), "review_id": reviewed["review_id"],
            "releases": releases, "pending": pending, "scope": "private exact batch; not execution"}
    return {**body, "release_id": runner.digest(body)}


def review(scenario, state, window, choices, exchange, proposal, release, approve, responses):
    expected = prepare(scenario, state, window, choices, exchange, proposal)
    if expected is None or release != expected or approve != release["release_id"] or responses != {}:
        raise ValueError("stale, altered or unapproved exact batch")
    args = (scenario, state, window, choices, exchange, proposal)
    transactions = [ss.review_consent(*args, item, item["release_id"], {}) for item in release["releases"]]
    if any(row["status"] != "ready_for_referee_confirmation" for row in transactions):
        raise ValueError("exact batch requires every actual party authorization")
    body = {"revision": release["revision"], "release_id": release["release_id"], "responses": {},
            "transactions": transactions, "pending": release["pending"],
            "status": "ready_for_referee_confirmation"}
    return {**body, "confirmation_id": runner.digest(body)}


def confirm(scenario, state, window, choices, exchange, proposal, release, approve, responses, confirmation_id):
    receipt = review(scenario, state, window, choices, exchange, proposal, release, approve, responses)
    if confirmation_id != receipt["confirmation_id"]:
        raise ValueError("exact batch not explicitly confirmed")
    # Stage submitted speech once. Every contract is checked against the common
    # opening revision and rechecked at admission against cumulative reservations.
    # Any unexpected conflict aborts the entire detached batch (no state write).
    candidate = ss.stage_speech(scenario, state, window, choices)
    for item, transaction in zip(release["releases"], receipt["transactions"]):
        candidate = ss._admit_consented(scenario, candidate, item, transaction)["checkpoint"]
    runner.verify_checkpoint(scenario, candidate)
    return {"checkpoint": candidate, "receipt": receipt}

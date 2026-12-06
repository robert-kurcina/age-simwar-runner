"""Opt-in native checkpoint bridge for private dramatic hooks.

Only gm_offer is a GM tool. All other functions require a trusted facilitator.
The caller serializes checkpoint and sidecar operations, just like native
checkpoint writes. No new authority over world state or native mechanics.
"""
from pathlib import Path

from age_runtime.core import dxd_injury
from age_runtime.mythos import admission, dramatic_hooks as hooks, dramatic_pools, mythos, terse_primes

ROOT = Path(__file__).resolve().parents[2]
TABLE = ROOT / "docs/narrative-v15-fear-contextual-events.md"
TRUST_BOOTHBAY_TABLE = ROOT / "docs/narrative-v15-fear-trust-boothbay-events.md"
POOLS = {
    "the-unflooded-dxd-trial": "U",
    "the-unflooded-dxd-selective": "U",
    "second-whistle-dxd-trial": "W",
    "second-whistle-dxd-epistemic": "W",
    "the-unflooded-dxd-private-pacing": "U",
    "second-whistle-dxd-private-pacing": "W",
    "those-we-trust-dxd-trial": "T",
    "boothbay-integrated-s36-dxd-pivoton-unrestrained": "B",
}


def table_for(scenario):
    """Resolve the explicit scenario pool and its canonical source, host only."""
    pool = POOLS.get(scenario)
    if pool is None:
        raise ValueError("unsupported dramatic hook scenario")
    return (TRUST_BOOTHBAY_TABLE if pool in ("T", "B") else TABLE), pool


def _snapshot(checkpoint):
    state = mythos.read(Path(checkpoint))
    with admission.bind(state["scenario"]):
        mythos.verify(state)
        _, rules = mythos.load(state["scenario"])
    if "pacing" not in state:
        raise ValueError("native narrative pacing required")
    return state, rules, mythos.digest(state)


def _identity(checkpoint, state):
    return mythos.digest([str(Path(checkpoint).resolve()), state["scenario"],
                         state["source"], state["seed"], state.get("settings_digest")])


def _edits(state):
    return state["dxd"]["memory_edits"]


def _prefix(state):
    return (len(state["history"]), mythos.digest(state["history"]),
            len(_edits(state)), mythos.digest(_edits(state)))


def _facts(state):
    return state.get("gm_facts", [])


def _active_actors(state, rules, inactive, *, reviewed_major=()):
    # A temporarily sleeping, absent or injured actor may still have a hook.
    # Death is native; departure/retirement needs explicit facilitator review.
    major = (set(rules.get("crucible_drives", {})) |
             dramatic_pools.major_ids(state["scenario"]) | set(reviewed_major)) & set(state["npcs"])
    alive = {actor for actor in major if not (
        state["npcs"][actor].get("injury") and
        dxd_injury.projection(state["npcs"][actor]["injury"])["status"] == "dead")}
    if not isinstance(inactive, dict) or set(inactive) - alive:
        raise ValueError("invalid inactive Major NPC review")
    for reason in inactive.values():
        hooks._string(reason, "inactive reason")
    active = (alive - set(inactive)) | {"pc"}
    if state["ending"]:
        active = set()
    return active


def _actor_snapshot(state, rules, reviewed, inactive):
    active = _active_actors(state, rules, inactive)
    if not isinstance(reviewed, dict) or set(reviewed) != active:
        raise ValueError("eligibility review must cover every active actor")
    return {actor: {"role": "pivoton" if actor == "pc" else "major",
                    "eligible": ids} for actor, ids in reviewed.items()}


def _is_terse(db):
    return db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='terse_treatment'").fetchone() is not None


def model_event(sidecar, event):
    """Selected-only projection. The trusted host retains the original receipt."""
    if event is None:
        return None
    with hooks._transaction(sidecar) as db:
        if _is_terse(db):
            return {"event": event["event"]}
    return {k: event[k] for k in ("actor", "event", "scope")}


def _sync(db, sidecar, session, state, rules, revision, reviewed, inactive):
    binding = db.execute("SELECT * FROM native_binding").fetchone()
    if binding is None:
        raise ValueError("native binding missing")
    h, hd, e, ed = _prefix(state)
    if (h < binding["history_length"] or e < binding["edit_length"] or
            mythos.digest(state["history"][:binding["history_length"]]) != binding["history_digest"] or
            mythos.digest(_edits(state)[:binding["edit_length"]]) != binding["edit_digest"]):
        raise ValueError("checkpoint diverged; restore its matching sidecar")
    if _is_terse(db):
        if reviewed is not None:
            raise ValueError("terse treatment uses automatic broad eligibility")
        # No GM scene-salience veto. Reserve ownership is internal bookkeeping,
        # not a prescribed victim or participant in the realized event.
        ids = [row[0] for row in db.execute("SELECT id FROM seeds ORDER BY id")]
        reviewed = {actor: ids for actor in _active_actors(state, rules, inactive)}
    actors = _actor_snapshot(state, rules, reviewed, inactive)
    completed = sum(s["status"] == "completed" for s in state["pacing"]["spotlights"])
    deficits = hooks.sync(sidecar, session, revision, completed, actors,
                          ended=bool(state["ending"]), _db=db)
    db.execute("UPDATE native_binding SET history_length=?,history_digest=?,edit_length=?,edit_digest=?",
               (h, hd, e, ed))
    return deficits


def provision(checkpoint, sidecar, reviewed=None, *, inactive=None, treatment="detailed"):
    """Host only: pin reviewed scenario seed table and bind a verified session."""
    state, rules, revision = _snapshot(checkpoint)
    session = _identity(checkpoint, state)
    if Path(sidecar).resolve() == Path(checkpoint).resolve():
        raise ValueError("checkpoint cannot be the private sidecar")
    if treatment not in ("detailed", "terse"):
        raise ValueError("unknown dramatic treatment")
    if treatment == "terse":
        if state["scenario"] not in terse_primes.PROFILES or reviewed is not None:
            raise ValueError("terse treatment requires approved profile and automatic eligibility")
        rows = terse_primes.rows()
        hooks._initialize_rows(sidecar, session, state["seed"], rows,
                               hooks._digest(terse_primes.VERSION, rows))
    elif state["scenario"] in dramatic_pools.PROFILES:
        hooks.initialize_mixed(sidecar, session, state["seed"],
                               dramatic_pools.load_sources(ROOT / "docs"),
                               dramatic_pools.manifest_for(state["scenario"]))
    else:
        table, pool = table_for(state["scenario"])
        hooks.initialize(sidecar, session, state["seed"], table.read_text(encoding="utf-8"), pool)
    try:
        with hooks._transaction(sidecar) as db:
            if treatment == "terse":
                db.execute("CREATE TABLE terse_treatment (version TEXT NOT NULL)")
                db.execute("INSERT INTO terse_treatment VALUES (?)", (terse_primes.VERSION,))
            db.execute("""CREATE TABLE native_binding (history_length INTEGER NOT NULL,
                history_digest TEXT NOT NULL, edit_length INTEGER NOT NULL, edit_digest TEXT NOT NULL)""")
            db.execute("""CREATE TABLE native_offers (id TEXT PRIMARY KEY REFERENCES offers(id),
                fact_cursor INTEGER NOT NULL, realized_cursor INTEGER, realized_fact TEXT UNIQUE)""")
            db.execute("INSERT INTO native_binding VALUES (?,?,?,?)", _prefix(state))
            return _sync(db, sidecar, session, state, rules, revision, reviewed,
                         {} if inactive is None else inactive)
    except BaseException:
        Path(sidecar).unlink(missing_ok=True)
        raise


def synchronize(checkpoint, sidecar, reviewed=None, *, inactive=None):
    """Host only: update after verified native progress; no silent branch switch."""
    state, rules, revision = _snapshot(checkpoint)
    session = _identity(checkpoint, state)
    with hooks._transaction(sidecar) as db:
        hooks._meta(db, session)
        return _sync(db, sidecar, session, state, rules, revision, reviewed,
                     {} if inactive is None else inactive)


def _current(db, checkpoint, state, revision):
    session = _identity(checkpoint, state)
    hooks._meta(db, session, revision)
    binding = db.execute("SELECT * FROM native_binding").fetchone()
    if binding is None or tuple(binding) != _prefix(state):
        raise ValueError("native binding mismatch")
    return session


def gm_offer(checkpoint, sidecar, trigger="periodic", *, actor=None):
    """GM adapter: one eligible stimulus/receipt or None; no control-plane data.

    Host must expose only this operation, not its file arguments or raw errors.
    A focus actor is not an authorization token. This API is for the GM,
    never a player or an independent actor's packet.
    """
    state, _, revision = _snapshot(checkpoint)
    event = _offer_verified(checkpoint, sidecar, state, revision, trigger, actor=actor)
    # Preserve historical detailed API. Terse receipts belong to the host;
    # use creative_exchange.prepare/dispatch for settlement.
    if event is not None:
        with hooks._transaction(sidecar) as db:
            if _is_terse(db):
                return {"event": event["event"]}
    return event


def _offer_verified(checkpoint, sidecar, state, revision, trigger, *, actor=None):
    """Trusted caller already verified this snapshot; serial host only."""
    with hooks._transaction(sidecar) as db:
        session = _current(db, checkpoint, state, revision)
        if state["ending"]:
            return None
        if trigger not in hooks.TRIGGERS:
            raise ValueError("invalid dramatic trigger")
        if _is_terse(db) and actor is not None:
            raise ValueError("terse treatment has no actor focus")
        if actor is not None:
            hooks._string(actor, "actor")
        # A delivered pending offer is recoverable after native advancement;
        # never draw a replacement merely because another boundary arrived.
        pending = db.execute("""SELECT o.id AS offer_id,h.actor,s.text AS event,s.scope
            FROM offers o JOIN hooks h ON h.id=o.hook JOIN seeds s ON s.id=h.seed
            JOIN eligible e ON e.actor=h.actor AND e.seed=h.seed
            WHERE o.outcome IS NULL AND h.status='offered'
            AND (? IS NULL OR h.actor=?)""", (actor, actor)).fetchone()
        result = dict(pending) if pending else hooks.offer(
            sidecar, session, revision, trigger, actor=actor, _db=db)
        if result:
            db.execute("INSERT OR IGNORE INTO native_offers(id,fact_cursor) VALUES (?,?)",
                       (result["offer_id"], len(_facts(state))))
        return result


def _new_fact(state, identity, cursor):
    hooks._string(identity, "committed fact identity")
    if not any(f["id"] == identity for f in _facts(state)[cursor:]):
        raise ValueError("evidence must be a newly committed GM Fact")


def acknowledge(checkpoint, sidecar, offer_id, outcome, basis):
    """Host only. Realization must refer to a new, unique committed GM Fact.

    Non-realization outcomes carry a reviewed reason. The host must judge
    semantic relevance; fact identity/chronology is not proof of meaning.
    """
    state, _, revision = _snapshot(checkpoint)
    with hooks._transaction(sidecar) as db:
        session = _current(db, checkpoint, state, revision)
        receipt = db.execute("SELECT * FROM native_offers WHERE id=?", (offer_id,)).fetchone()
        if receipt is None:
            raise ValueError("unknown native offer")
        if outcome == "realized":
            _new_fact(state, basis, receipt["fact_cursor"])
            if receipt["realized_fact"] not in (None, basis):
                raise ValueError("conflicting realization evidence")
            if db.execute("SELECT 1 FROM native_offers WHERE realized_fact=? AND id<>?",
                          (basis, offer_id)).fetchone():
                raise ValueError("fact already used for another realization")
            if receipt["realized_fact"] is None:
                db.execute("UPDATE native_offers SET realized_cursor=?,realized_fact=? WHERE id=?",
                           (len(_facts(state)), basis, offer_id))
        return hooks.settle(sidecar, session, revision, offer_id, outcome, basis, _db=db)


def close_hook(checkpoint, sidecar, offer_id, evidence):
    """Host only: close a realized thread against new committed resolution evidence."""
    state, _, revision = _snapshot(checkpoint)
    with hooks._transaction(sidecar) as db:
        session = _current(db, checkpoint, state, revision)
        receipt = db.execute("SELECT * FROM native_offers WHERE id=?", (offer_id,)).fetchone()
        if receipt is None or receipt["realized_cursor"] is None:
            raise ValueError("hook has no committed realization")
        _new_fact(state, evidence, receipt["realized_cursor"])
        return hooks.resolve(sidecar, session, revision, offer_id, evidence, _db=db)

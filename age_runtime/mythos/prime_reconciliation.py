"""Reviewed source changes and realization evidence for native-bound Prime sessions.

No automatic inference of fulfilled motives, no new character assignments.
Only actual native sources are admitted. Host may explicitly retire an
opening Secret/Lure, with reason, without modifying native mechanics.
"""
import json

from age_runtime.mythos import (dramatic_control as native, prime_composition as comp,
    prime_decks as decks, prime_host as host, prime_library as lib)


def initialize(db, state, rules, revision, *, basis="Verified opening"):
    db.execute("""CREATE TABLE prime_source_reviews (
        seq INTEGER PRIMARY KEY, revision TEXT NOT NULL, raw_pin TEXT NOT NULL,
        retired TEXT NOT NULL, basis TEXT NOT NULL)""")
    db.execute("INSERT INTO prime_source_reviews VALUES (0,?,?,?,?)",
               (revision,host._source_pin(state,rules),"{}",basis))
    db.execute("""CREATE TABLE prime_outcomes (
        exchange TEXT REFERENCES prime_exchanges(exchange), owner TEXT,
        seq INTEGER, revision TEXT NOT NULL, outcome TEXT NOT NULL,
        basis TEXT NOT NULL, fact TEXT UNIQUE, PRIMARY KEY(exchange,owner,seq))""")


def review(checkpoint, sidecar):
    """Private actual source snapshot and digest, for facilitator review only."""
    state,rules,revision,session,_,_=host._verified(checkpoint,sidecar,exact=False)
    with decks._tx(sidecar) as db:
        decks._meta(db,session)
        previous=db.execute("SELECT * FROM prime_source_reviews ORDER BY seq DESC LIMIT 1").fetchone()
        return {"revision":revision,"raw_pin":host._source_pin(state,rules),
                "instances":host._sources(state,rules),"retired":json.loads(previous["retired"])}


def reconcile(checkpoint, sidecar, library_path, *, revision, raw_pin, basis, retire=None):
    """Atomically reconcile changed sources without discarding valid cards.

    Retire is an optional mapping actor -> {opening assignment instance ID:
    reviewed reason}. Retirement is monotonic for the reviewed profile. No free-form
    source addition or scenario capability expansion. All owners pass
    coverage/minimum gates before the native binding advances.
    """
    if not lib.nonblank(basis) or len(basis)>600 or (retire is not None and not isinstance(retire,dict)):
        raise ValueError("reviewed reconciliation basis required")
    state,rules,actual,session,binding,pin=host._verified(checkpoint,sidecar,exact=False)
    sources=host._sources(state,rules)
    if revision!=actual or raw_pin!=lib.digest(sources):
        raise ValueError("reviewed source snapshot changed")
    records=lib.read(library_path,pin)
    with decks._tx(sidecar) as db:
        decks._meta(db,session)
        if host._binding(db)["revision"]!=binding["revision"] or host._pending(db):
            raise ValueError("pending delivery or concurrent binding change")
        previous=db.execute("SELECT * FROM prime_source_reviews ORDER BY seq DESC LIMIT 1").fetchone()
        retired=json.loads(previous["retired"])
        for actor, items in (retire or {}).items():
            if actor not in sources or not isinstance(items,dict):
                raise ValueError("invalid reviewed assignment retirement")
            allowed={row["id"] for row in sources[actor] if row["family"] in ("secret","lure","story_secret")}
            dest=retired.setdefault(actor,{})
            for key,reason in items.items():
                if key not in allowed or not lib.nonblank(reason) or len(reason)>600:
                    raise ValueError("invalid opening assignment retirement")
                if key in dest and dest[key]!=reason:
                    raise ValueError("retirement reason already recorded")
                dest[key]=reason
        if raw_pin==previous["raw_pin"] and retired==json.loads(previous["retired"]):
            raise ValueError("no reviewed source change")
        counts={}
        for actor, rows in sources.items():
            current=[{"id":c["id"],"prime":c["prime"],"bindings":json.loads(c["bindings"])}
                     for c in db.execute("SELECT * FROM cards WHERE owner=? AND active=1 ORDER BY ordinal,id",(actor,))]
            eligible=[row for row in rows if row["id"] not in retired.get(actor,{})]
            cards=comp.semantic(list(records.values()),eligible,seed=state["seed"],owner=actor,retain=current)
            if {c["id"] for c in cards}!={c["id"] for c in current}:
                decks.reconcile(sidecar,session,actor,cards,library_path,
                                revision=lib.digest([revision,raw_pin,retired]),_db=db)
            counts[actor]=len(cards)
        db.execute("INSERT INTO prime_source_reviews VALUES (?,?,?,?,?)",
                   (previous["seq"]+1,revision,raw_pin,lib.canonical(retired),basis))
        db.execute("""UPDATE native_prime_binding SET revision=?,source_pin=?,history_length=?,
                       history_digest=?,edit_length=?,edit_digest=?""",
                   (revision,raw_pin,*native._prefix(state)))
    return counts


def record(checkpoint, sidecar, exchange, owner, outcome, basis, *, fact=None):
    """Private host assessment; realization needs a fresh committed GM Fact.

    A deferred stimulus stays consumed; a later disposition updates evidence,
    not deck membership. Semantic use is a facilitator assessment, not proof
    of a mechanical Hook or a new character action.
    """
    if not lib.nonblank(basis) or len(basis)>600:
        raise ValueError("reviewed outcome basis required")
    allowed=("realized","unused","deferred") if owner==host.SCENARIO else ("used","unused","deferred")
    if outcome not in allowed or (outcome=="realized")!=(fact is not None):
        raise ValueError("invalid Prime outcome evidence")
    state,_,revision,session,_,_=host._verified(checkpoint,sidecar,exact=False)
    with decks._tx(sidecar) as db:
        decks._meta(db,session)
        receipt=db.execute("SELECT * FROM prime_exchanges WHERE exchange=?",(exchange,)).fetchone()
        if (receipt is None or receipt["status"]!="delivered"
                or owner not in json.loads(receipt["owners"])):
            raise ValueError("delivered selected Prime required")
        previous=db.execute("SELECT * FROM prime_outcomes WHERE exchange=? AND owner=? ORDER BY seq DESC LIMIT 1",
                            (exchange,owner)).fetchone()
        if previous:
            if (previous["outcome"],previous["basis"],previous["fact"])==(outcome,basis,fact):
                return dict(previous)
            if previous["outcome"]!="deferred" or outcome=="deferred":
                raise ValueError("Prime outcome already recorded")
        if fact is not None:
            native._new_fact(state,fact,receipt["fact_cursor"])
            if db.execute("SELECT 1 FROM prime_outcomes WHERE fact=?",(fact,)).fetchone():
                raise ValueError("fact already used for another realization")
        seq=0 if previous is None else previous["seq"]+1
        db.execute("INSERT INTO prime_outcomes VALUES (?,?,?,?,?,?,?)",
                   (exchange,owner,seq,revision,outcome,basis,fact))
        return dict(db.execute("SELECT * FROM prime_outcomes WHERE exchange=? AND owner=? AND seq=?",
                               (exchange,owner,seq)).fetchone())

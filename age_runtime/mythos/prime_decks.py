"""Host-private Open/Closed foundation. Composition and native binding are separate.

The shared library is read-only. Session cards pin their exact rendered text
and source references for retry/replay; no external DB foreign keys assumed.
Small decks are allowed for lifecycle tests, not full gameplay admission.
"""
import json
import sqlite3
import unicodedata
from contextlib import contextmanager, nullcontext
from pathlib import Path

from age_runtime.mythos import prime_library as library

VERSION = "prime-deck-v2"


@contextmanager
def _tx(path):
    db = sqlite3.connect(Path(path).resolve().as_uri() + "?mode=rw", uri=True)
    db.row_factory = sqlite3.Row
    try:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("BEGIN IMMEDIATE")
        yield db
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()


def create(path, session, seed, library_path, pin):
    if not library.nonblank(session) or type(seed) is not int:
        raise ValueError("invalid private session")
    library.read(library_path, pin)
    path = Path(path)
    path.touch(mode=0o600, exist_ok=False)
    try:
        with _tx(path) as db:
            db.execute("CREATE TABLE meta (version TEXT, session TEXT, seed TEXT, pin TEXT)")
            db.execute("INSERT INTO meta VALUES (?,?,?,?)", (VERSION, session, str(seed), pin))
            db.execute("CREATE TABLE decks (owner TEXT PRIMARY KEY, kind TEXT NOT NULL, cycle INTEGER NOT NULL DEFAULT 0)")
            db.execute("""CREATE TABLE cards (
                owner TEXT REFERENCES decks(owner), id TEXT, prime TEXT NOT NULL, text TEXT NOT NULL,
                bindings TEXT NOT NULL, ordinal INTEGER NOT NULL, closed INTEGER NOT NULL DEFAULT 0,
                active INTEGER NOT NULL DEFAULT 1, PRIMARY KEY(owner,id))""")
            db.execute("CREATE INDEX open_cards ON cards(owner,active,closed,ordinal)")
            db.execute("""CREATE TABLE receipts (
                owner TEXT REFERENCES decks(owner), request TEXT, revision TEXT NOT NULL,
                card TEXT NOT NULL, cycle INTEGER NOT NULL, text TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('pending','delivered','abandoned')),
                PRIMARY KEY(owner,request), FOREIGN KEY(owner,card) REFERENCES cards(owner,id))""")
            db.execute("CREATE UNIQUE INDEX one_pending ON receipts(owner) WHERE status='pending'")
            db.execute("""CREATE TABLE compositions (
                owner TEXT REFERENCES decks(owner), seq INTEGER, revision TEXT NOT NULL,
                membership TEXT NOT NULL, PRIMARY KEY(owner,seq))""")
            db.execute("""CREATE TABLE shuffles (
                owner TEXT REFERENCES decks(owner), cycle INTEGER, ordering TEXT NOT NULL,
                PRIMARY KEY(owner,cycle))""")
    except BaseException:
        path.unlink(missing_ok=True)
        raise


def _meta(db, session):
    row = db.execute("SELECT * FROM meta").fetchone()
    if row is None or row["version"] != VERSION or row["session"] != session:
        raise ValueError("private deck session mismatch")
    return row


def _order(meta, owner, cycle, ids, previous=None):
    order = sorted(ids, key=lambda i: (library.digest(
        [VERSION, meta["seed"], meta["session"], owner, cycle, i]), i))
    if len(order) > 1 and order[0] == previous:
        order[0], order[1] = order[1], order[0]
    return order


def _shuffle(db, meta, owner, cycle, ids, previous=None):
    order = _order(meta, owner, cycle, ids, previous)
    db.executemany("UPDATE cards SET ordinal=?,closed=0 WHERE owner=? AND id=?",
                   [(i, owner, identity) for i, identity in enumerate(order)])
    db.execute("INSERT INTO shuffles VALUES (?,?,?)", (owner, cycle, library.canonical(order)))
    db.execute("UPDATE decks SET cycle=? WHERE owner=?", (cycle, owner))


def _normalized(text):
    # Reject superficial punctuation/case variants, not distinct semantic content.
    return " ".join("".join(c for c in unicodedata.normalize("NFKC", text).casefold()
                            if not unicodedata.category(c).startswith("P")).split())


def _validate_cards(records, kind, cards):
    if not isinstance(cards, list) or not cards:
        raise ValueError("invalid deck composition")
    ids, texts = set(), set()
    for c in cards:
        if (not isinstance(c, dict) or set(c) != {"id", "prime", "bindings"}
                or not library.nonblank(c["id"]) or not library.nonblank(c["prime"])
                or c["prime"] not in records or records[c["prime"]]["kind"] != kind
                or not isinstance(c["bindings"], list)
                or not all(library.nonblank(b) for b in c["bindings"])
                or len(set(c["bindings"])) != len(c["bindings"])):
            raise ValueError("invalid reviewed deck card")
        norm = _normalized(records[c["prime"]]["text"])
        if c["id"] in ids or not norm or norm in texts:
            raise ValueError("duplicate rendered card")
        ids.add(c["id"])
        texts.add(norm)
    return ids


def _record_composition(db, owner, revision, cards):
    seq = db.execute("SELECT coalesce(max(seq),-1)+1 FROM compositions WHERE owner=?", (owner,)).fetchone()[0]
    db.execute("INSERT INTO compositions VALUES (?,?,?,?)",
               (owner, seq, revision, library.canonical(cards)))


def install(path, session, owner, kind, cards, library_path, *, revision="fixture"):
    """Install reviewed literal cards. No automatic template rendering or ownership grant."""
    if not library.nonblank(owner) or kind not in ("semantic", "dramatic") or not isinstance(cards, list) or not cards:
        raise ValueError("invalid deck composition")
    with _tx(path) as db:
        meta = _meta(db, session)
        records = library.read(library_path, meta["pin"])
        ids = _validate_cards(records, kind, cards)
        db.execute("INSERT INTO decks(owner,kind) VALUES (?,?)", (owner, kind))
        db.executemany("INSERT INTO cards(owner,id,prime,text,bindings,ordinal) VALUES (?,?,?,?,?,0)",
                       [(owner,c["id"],c["prime"],records[c["prime"]]["text"],
                         library.canonical(c["bindings"])) for c in cards])
        _shuffle(db, meta, owner, 0, ids)
        _record_composition(db, owner, revision, cards)


def reconcile(path, session, owner, cards, library_path, *, revision, _db=None):
    """Replace active reviewed membership atomically, retaining receipts and old rows.

    Any pending delivery must be settled first. Existing active cards retain
    relative order and state; new or reactivated cards enter deterministic
    positions in Open unless that expression was consumed in this cycle.
    """
    if not library.nonblank(revision):
        raise ValueError("reviewed composition revision required")
    with (_tx(path) if _db is None else nullcontext(_db)) as db:
        meta = _meta(db, session)
        row = db.execute("SELECT kind,cycle FROM decks WHERE owner=?", (owner,)).fetchone()
        if row is None:
            raise ValueError("unknown deck owner")
        if db.execute("SELECT 1 FROM receipts WHERE owner=? AND status='pending'", (owner,)).fetchone():
            raise ValueError("pending delivery requires disposition")
        records = library.read(library_path, meta["pin"])
        ids = _validate_cards(records, row["kind"], cards)
        latest = db.execute("SELECT revision,membership FROM compositions WHERE owner=? ORDER BY seq DESC LIMIT 1",
                            (owner,)).fetchone()
        if latest and latest["revision"] == revision:
            if latest["membership"] != library.canonical(cards):
                raise ValueError("composition revision collision")
            return
        current = {c["id"]: c for c in db.execute("SELECT * FROM cards WHERE owner=? ORDER BY ordinal,id", (owner,))}
        used = {_normalized(x["text"]) for x in db.execute(
            "SELECT text FROM receipts WHERE owner=? AND cycle=? AND status!='pending'", (owner,row["cycle"]))}
        old_open = [i for i,c in current.items() if i in ids and c["active"] and not c["closed"]]
        old_closed = [i for i,c in current.items() if i in ids and c["active"] and c["closed"]]
        added = []
        for c in cards:
            text = records[c["prime"]]["text"]
            bindings = library.canonical(c["bindings"])
            existing = current.get(c["id"])
            if existing is not None and (existing["prime"],existing["text"],existing["bindings"]) != (c["prime"],text,bindings):
                raise ValueError("immutable card identity collision")
            if existing is None:
                db.execute("INSERT INTO cards(owner,id,prime,text,bindings,ordinal,active) VALUES (?,?,?,?,?,0,0)",
                           (owner,c["id"],c["prime"],text,bindings))
            if existing is None or not existing["active"]:
                if _normalized(text) in used:
                    old_closed.append(c["id"])
                else:
                    added.append(c["id"])
        db.execute("UPDATE cards SET active=0 WHERE owner=?", (owner,))
        for i in sorted(added, key=lambda i: (library.digest([VERSION,meta["seed"],owner,revision,i]),i)):
            position = int(library.digest([VERSION,meta["seed"],owner,revision,i,"insert"]),16) % (len(old_open)+1)
            old_open.insert(position,i)
        for ordinal,i in enumerate(old_closed+old_open):
            db.execute("UPDATE cards SET active=1,closed=?,ordinal=? WHERE owner=? AND id=?",
                       (int(ordinal<len(old_closed)),ordinal,owner,i))
        _record_composition(db, owner, revision, cards)


def reserve(path, session, owner, request, revision, *, _db=None):
    """Reserve one private receipt before transport; same address never rerolls."""
    if not all(library.nonblank(v) for v in (owner, request, revision)):
        raise ValueError("invalid host draw address")
    with (_tx(path) if _db is None else nullcontext(_db)) as db:
        meta = _meta(db, session)
        prior = db.execute("SELECT * FROM receipts WHERE owner=? AND request=?", (owner, request)).fetchone()
        if prior is not None:
            if prior["revision"] != revision:
                raise ValueError("request revision mismatch")
            return dict(prior)
        if db.execute("SELECT 1 FROM receipts WHERE owner=? AND status='pending'", (owner,)).fetchone():
            raise ValueError("pending delivery requires disposition")
        row = db.execute("SELECT cycle FROM decks WHERE owner=?", (owner,)).fetchone()
        if row is None:
            raise ValueError("unknown deck owner")
        cycle = row["cycle"]
        card = db.execute("SELECT id,text FROM cards WHERE owner=? AND active=1 AND closed=0 ORDER BY ordinal LIMIT 1", (owner,)).fetchone()
        if card is None:
            ids = [r["id"] for r in db.execute("SELECT id FROM cards WHERE owner=? AND active=1", (owner,))]
            last = db.execute("SELECT card FROM receipts WHERE owner=? AND cycle=? ORDER BY rowid DESC LIMIT 1", (owner,cycle)).fetchone()
            if not ids:
                raise ValueError("empty deck")
            cycle += 1
            _shuffle(db, meta, owner, cycle, ids, last["card"] if last else None)
            card = db.execute("SELECT id,text FROM cards WHERE owner=? AND active=1 AND ordinal=0", (owner,)).fetchone()
        db.execute("INSERT INTO receipts VALUES (?,?,?,?,?,?,'pending')",
                   (owner,request,revision,card["id"],cycle,card["text"]))
        return dict(db.execute("SELECT * FROM receipts WHERE owner=? AND request=?", (owner,request)).fetchone())


def settle(path, session, owner, request, revision, *, status="delivered", _db=None):
    """Host-only terminal delivery disposition. Abandon consumes, never redraws."""
    if status not in ("delivered", "abandoned"):
        raise ValueError("invalid delivery disposition")
    with (_tx(path) if _db is None else nullcontext(_db)) as db:
        _meta(db, session)
        row = db.execute("SELECT * FROM receipts WHERE owner=? AND request=?", (owner,request)).fetchone()
        if row is None or row["revision"] != revision:
            raise ValueError("unknown or stale draw")
        if row["status"] == status:
            return dict(row)
        if row["status"] != "pending":
            raise ValueError("conflicting delivery disposition")
        db.execute("UPDATE cards SET closed=1 WHERE owner=? AND id=?", (owner,row["card"]))
        db.execute("UPDATE receipts SET status=? WHERE owner=? AND request=?", (status,owner,request))
        return dict(db.execute("SELECT * FROM receipts WHERE owner=? AND request=?", (owner,request)).fetchone())


def project(receipt):
    """Selected sentence only. Host must bind owner/direction separately."""
    if receipt["status"] == "abandoned":
        raise ValueError("abandoned delivery")
    return {"text": receipt["text"]}

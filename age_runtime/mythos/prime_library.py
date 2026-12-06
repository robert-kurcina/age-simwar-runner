"""Host-only immutable, versioned SQLite Prime library."""
import hashlib
import json
import sqlite3
from contextlib import closing
from pathlib import Path


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def nonblank(value):
    return isinstance(value, str) and bool(value.strip()) and value == value.strip()


def build(path, records):
    if not isinstance(records, list) or not records:
        raise ValueError("reviewed library records required")
    for card in records:
        if (not isinstance(card, dict) or set(card) != {"id", "kind", "text", "metadata"}
                or not nonblank(card["id"]) or card["kind"] not in ("semantic", "dramatic")
                or not nonblank(card["text"]) or not isinstance(card["metadata"], dict)):
            raise ValueError("invalid library record")
    if len({c["id"] for c in records}) != len(records):
        raise ValueError("duplicate library identity")
    records = sorted(records, key=lambda c: c["id"])
    pin = digest(records)
    path = Path(path)
    path.touch(mode=0o600, exist_ok=False)
    try:
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("CREATE TABLE library (version INTEGER NOT NULL, pin TEXT NOT NULL)")
            db.execute("CREATE TABLE primes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, text TEXT NOT NULL, metadata TEXT NOT NULL)")
            db.execute("CREATE INDEX primes_kind ON primes(kind)")
            db.execute("INSERT INTO library VALUES (1,?)", (pin,))
            db.executemany("INSERT INTO primes VALUES (?,?,?,?)",
                           [(c["id"], c["kind"], c["text"], canonical(c["metadata"])) for c in records])
        return pin
    except BaseException:
        path.unlink(missing_ok=True)
        raise


def read(path, expected_pin):
    uri = Path(path).resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        if db.execute("SELECT version,pin FROM library").fetchall() != [(1, expected_pin)]:
            raise ValueError("library revision mismatch")
        records = [{"id": i, "kind": k, "text": t, "metadata": json.loads(m)}
                   for i, k, t, m in db.execute("SELECT id,kind,text,metadata FROM primes ORDER BY id")]
    if digest(records) != expected_pin:
        raise ValueError("library content mismatch")
    return {c["id"]: c for c in records}

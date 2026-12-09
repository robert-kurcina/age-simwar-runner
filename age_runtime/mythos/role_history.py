"""Opt-in trusted-host role history for bounded sequential Narrative trials.

Workers receive packets, never this object, the DB, or the checkpoint. The
facilitator serializes all native and SQLite writes and explicitly scopes every
input. This module does not sandbox inference, select Primes, or resolve Tests.
"""
import json
import sqlite3
from contextlib import contextmanager, closing
from pathlib import Path

from age_runtime.mythos import admission, dramatic_control as native, mythos


def _encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _scope(role):
    if role not in ("gm", "player"):
        raise ValueError("unknown role")
    return role


def _binding(checkpoint, state, revision):
    return {"session": native._identity(checkpoint, state), "revision": revision,
            "source": state["source"], "prefix": list(native._prefix(state))}


class RoleHistory:
    """A host-only journal, bound to one native path; only GM and Pivoton."""

    def __init__(self, checkpoint, database):
        self.checkpoint = Path(checkpoint).resolve()
        self.database = Path(database).resolve()
        if self.checkpoint == self.database:
            raise ValueError("distinct native and private paths required")

    @contextmanager
    def _tx(self):
        with closing(sqlite3.connect(self.database.as_uri() + "?mode=rw", uri=True)) as db:
            db.row_factory = sqlite3.Row
            with db:
                db.execute("BEGIN IMMEDIATE")
                yield db

    def create(self):
        state, _, revision = native._snapshot(self.checkpoint)
        self.database.touch(mode=0o600, exist_ok=False)
        try:
            with self._tx() as db:
                db.execute("CREATE TABLE binding (value TEXT NOT NULL, pending TEXT)")
                db.execute("INSERT INTO binding VALUES (?,NULL)",
                           (_encode(_binding(self.checkpoint, state, revision)),))
                db.execute("""CREATE TABLE exchanges (
                    seq INTEGER PRIMARY KEY, role TEXT NOT NULL, exchange TEXT NOT NULL,
                    revision TEXT NOT NULL, visible TEXT NOT NULL, packet TEXT NOT NULL,
                    digest TEXT NOT NULL, response TEXT, UNIQUE(role,exchange))""")
        except BaseException:
            self.database.unlink(missing_ok=True)
            raise

    def _current(self, db, *, exact=True):
        state, _, revision = native._snapshot(self.checkpoint)
        row = db.execute("SELECT * FROM binding").fetchone()
        bound = json.loads(row["value"])
        current = _binding(self.checkpoint, state, revision)
        if (bound["session"] != current["session"] or bound["source"] != current["source"]):
            raise ValueError("role history session/source mismatch")
        if exact and (bound != current or row["pending"] is not None):
            raise ValueError("role history native transition requires reconciliation")
        return state, current, bound, row["pending"]

    def prepare(self, role, exchange, visible):
        """Host supplies only role-authorized material, not raw private inputs."""
        _scope(role)
        if not isinstance(exchange, str) or not exchange.strip():
            raise ValueError("exchange ID required")
        visible = _encode(visible)
        with self._tx() as db:
            state, current, _, _ = self._current(db)
            old = db.execute("SELECT * FROM exchanges WHERE role=? AND exchange=?",
                             (role, exchange)).fetchone()
            if old:
                if (old["revision"] != current["revision"] or old["visible"] != visible or
                        json.loads(old["packet"])["session"] != current["session"]):
                    raise ValueError("stale or changed exchange")
                return json.loads(old["packet"])
            if db.execute("SELECT 1 FROM exchanges WHERE response IS NULL").fetchone():
                raise ValueError("settle pending role exchange first")
            history = [{"exchange": r["exchange"], "revision": r["revision"],
                        "visible": json.loads(r["visible"]), "response": json.loads(r["response"])}
                       for r in db.execute("SELECT * FROM exchanges WHERE role=? ORDER BY seq", (role,))]
            with admission.bind(state["scenario"]):
                projection = (mythos.gm_context(state, compact=True) if role == "gm"
                              else mythos.view(state))
            packet = {"role": role, "actor": "pc" if role == "player" else "referee",
                      "session": current["session"], "revision": current["revision"],
                      "exchange": exchange, "projection": projection,
                      "history": history, "visible": json.loads(visible)}
            digest = mythos.digest(packet)
            db.execute("INSERT INTO exchanges(role,exchange,revision,visible,packet,digest) VALUES (?,?,?,?,?,?)",
                       (role, exchange, current["revision"], visible, _encode(packet), digest))
            return packet

    def accept(self, role, exchange, packet_digest, response):
        """Persist an accepted observable response, not chain-of-thought."""
        _scope(role)
        response = _encode(response)
        with self._tx() as db:
            _, current, _, _ = self._current(db)
            row = db.execute("SELECT * FROM exchanges WHERE role=? AND exchange=?",
                             (role, exchange)).fetchone()
            if (not row or row["digest"] != packet_digest or row["revision"] != current["revision"] or
                    json.loads(row["packet"])["session"] != current["session"]):
                raise ValueError("unknown, stale or mismatched role response")
            if row["response"] is not None and row["response"] != response:
                raise ValueError("accepted response cannot change")
            db.execute("UPDATE exchanges SET response=? WHERE role=? AND exchange=?",
                       (response, role, exchange))

    def receipt(self, role, exchange, packet_digest):
        """Recover the accepted response or pending status without resending."""
        _scope(role)
        with self._tx() as db:
            _, current, _, _ = self._current(db)
            row = db.execute("SELECT * FROM exchanges WHERE role=? AND exchange=?",
                             (role, exchange)).fetchone()
            if (not row or row["digest"] != packet_digest or row["revision"] != current["revision"] or
                    json.loads(row["packet"])["session"] != current["session"]):
                raise ValueError("unknown, stale or mismatched role receipt")
            if row["response"] is None:
                return {"status": "pending"}
            return {"status": "accepted", "response": json.loads(row["response"])}

    def stage_native(self, entry):
        """Record the exact next native history entry before host execution.

        Narrow path: one history append and no memory edits. No native write or
        reroll here; unmatched changes require operator recovery from a pair.
        """
        with self._tx() as db:
            self._current(db)
            if db.execute("SELECT 1 FROM exchanges WHERE response IS NULL").fetchone():
                raise ValueError("settle pending role exchange first")
            db.execute("UPDATE binding SET pending=?", (_encode(entry),))

    def reconcile(self, *, abort=False):
        with self._tx() as db:
            state, current, bound, pending = self._current(db, exact=False)
            if pending is None:
                if current != bound:
                    raise ValueError("unstaged native change")
                return "settled"
            if current == bound:
                if abort:
                    db.execute("UPDATE binding SET pending=NULL")
                    return "aborted"
                return "pending"
            h, hd, e, ed = bound["prefix"]
            if (abort or len(state["history"]) != h + 1 or
                    mythos.digest(state["history"][:h]) != hd or
                    _encode(state["history"][-1]) != pending or current["prefix"][2:] != [e, ed]):
                raise ValueError("unexpected native transition; restore matching pair")
            db.execute("UPDATE binding SET value=?, pending=NULL", (_encode(current),))
            return "committed"

    def backup(self, directory):
        """Private quiescent pair; caller also preserves any existing Prime pair."""
        directory = Path(directory)
        with self._tx() as db:
            _, current, _, _ = self._current(db)
            if db.execute("SELECT 1 FROM exchanges WHERE response IS NULL").fetchone():
                raise ValueError("pending exchange cannot be backed up")
        directory.mkdir(mode=0o700, exist_ok=False)
        try:
            cp, rp = directory / "checkpoint.json", directory / "roles.sqlite"
            cp.write_bytes(self.checkpoint.read_bytes()); cp.chmod(0o600)
            from age_runtime.mythos.prime_host import _copy_db
            _copy_db(self.database, rp)
            if native._snapshot(cp)[2] != current["revision"]:
                raise ValueError("native checkpoint changed during backup")
            with closing(sqlite3.connect(rp)) as copy:
                if json.loads(copy.execute("SELECT value FROM binding").fetchone()[0]) != current:
                    raise ValueError("role database changed during backup")
            manifest = directory / "manifest.json"
            manifest.write_text(_encode(current), encoding="utf-8"); manifest.chmod(0o600)
            return current["revision"]
        except BaseException:
            for file in directory.iterdir():
                file.unlink()
            directory.rmdir()
            raise

    def fork(self, directory, *, existing_checkpoint=False):
        """Restore a trusted pair; optionally attach to an exact Prime-restored checkpoint."""
        directory = Path(directory)
        old = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
        state, _, revision = native._snapshot(directory / "checkpoint.json")
        if revision != old["revision"]:
            raise ValueError("backup revision mismatch")
        checkpoint_bytes = (directory / "checkpoint.json").read_bytes()
        if existing_checkpoint:
            if (self.checkpoint.read_bytes() != checkpoint_bytes or
                    native._snapshot(self.checkpoint)[2] != revision):
                raise ValueError("existing checkpoint differs from role backup")
        else:
            self.checkpoint.touch(mode=0o600, exist_ok=False)
        copied = False
        try:
            if not existing_checkpoint:
                self.checkpoint.write_bytes(checkpoint_bytes)
            from age_runtime.mythos.prime_host import _copy_db
            _copy_db(directory / "roles.sqlite", self.database)
            copied = True
            with self._tx() as db:
                row = db.execute("SELECT * FROM binding").fetchone()
                if (json.loads(row["value"]) != old or row["pending"] is not None or
                        db.execute("SELECT 1 FROM exchanges WHERE response IS NULL").fetchone()):
                    raise ValueError("backup role binding mismatch")
                db.execute("UPDATE binding SET value=?", (_encode(_binding(self.checkpoint, state, revision)),))
        except BaseException:
            if not existing_checkpoint:
                self.checkpoint.unlink(missing_ok=True)
            if copied:
                self.database.unlink(missing_ok=True)
            raise

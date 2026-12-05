"""SQLite-owned advisory duration for opt-in masked Narrative profiles.

The trusted facilitator provisions the metadata and optionally supplies an
open-ended finale cue. The GM-facing tool exposes only completion_status().
Actual Spotlight history, fictional deadlines and terminal outcomes remain
native. No query changes the checkpoint or the private database.
"""
import sqlite3
from contextlib import closing
from pathlib import Path

from age_runtime.mythos import dramatic_control as native, dramatic_hooks as hooks, mythos

NO = "No."
ALMOST = "Almost. Prepare an amazing finale."
YES = "Yes."
CUES = {"no": NO, "almost": ALMOST, "yes": YES}
SCHEMA = """CREATE TABLE pacing (
    session TEXT PRIMARY KEY, target INTEGER CHECK(target IS NULL OR target > 0),
    history_length INTEGER NOT NULL, history_digest TEXT NOT NULL,
    edit_length INTEGER NOT NULL, edit_digest TEXT NOT NULL);
CREATE TABLE finale (
    session TEXT PRIMARY KEY REFERENCES pacing(session),
    cue TEXT NOT NULL CHECK(cue IN ('no','almost','yes')),
    history_length INTEGER NOT NULL, history_digest TEXT NOT NULL,
    edit_length INTEGER NOT NULL, edit_digest TEXT NOT NULL);
"""


def _snapshot(checkpoint):
    state, _, _ = native._snapshot(checkpoint)
    if state["pacing"].get("private") is not True or "target" in state["pacing"]:
        raise ValueError("private pacing profile required")
    return state


def _ancestor(state, row):
    h, e = row["history_length"], row["edit_length"]
    edits = native._edits(state)
    if (h < 0 or e < 0 or len(state["history"]) < h or len(edits) < e
            or mythos.digest(state["history"][:h]) != row["history_digest"]
            or mythos.digest(edits[:e]) != row["edit_digest"]):
        raise ValueError("checkpoint diverged; restore corresponding pacing metadata")


def _binding(db, checkpoint, state):
    row = db.execute("SELECT * FROM pacing").fetchone()
    if row is None or row["session"] != native._identity(checkpoint, state):
        raise ValueError("private pacing/session mismatch")
    _ancestor(state, row)
    return row


def provision(checkpoint, database, *, target=None):
    """Trusted host: finite target, or None for genuinely open-ended play.

    A new private database is created exclusively. Do not overwrite an
    existing database, including a dramatic-hook reserve database.
    """
    if target is not None and (type(target) is not int or not 0 < target <= 2**63 - 1):
        raise ValueError("invalid advisory target")
    state = _snapshot(checkpoint)
    if state["ending"]:
        raise ValueError("cannot provision a terminal session")
    database = Path(database)
    if database.resolve() == Path(checkpoint).resolve():
        raise ValueError("checkpoint cannot be pacing database")
    database.touch(mode=0o600, exist_ok=False)
    try:
        with hooks._transaction(database) as db:
            for statement in SCHEMA.split(";"):
                if statement.strip():
                    db.execute(statement)
            db.execute("INSERT INTO pacing VALUES (?,?,?,?,?,?)",
                       (native._identity(checkpoint, state), target, *native._prefix(state)))
    except BaseException:
        database.unlink(missing_ok=True)
        raise


def set_finale_cue(checkpoint, database, cue):
    """Trusted host: explicit open-ended direction, never a terminal mutation.

    Cue belongs to the current verified branch. A new cue may supersede the
    current one on that branch; rollback requires its matching metadata.
    """
    if cue not in CUES:
        raise ValueError("invalid finale cue")
    state = _snapshot(checkpoint)
    if state["ending"]:
        raise ValueError("session already ended")
    with hooks._transaction(database) as db:
        row = _binding(db, checkpoint, state)
        if row["target"] is not None:
            raise ValueError("finale cue is for open-ended sessions")
        previous = db.execute("SELECT * FROM finale WHERE session=?", (row["session"],)).fetchone()
        if previous is not None:
            _ancestor(state, previous)
        db.execute("""INSERT INTO finale VALUES (?,?,?,?,?,?)
            ON CONFLICT(session) DO UPDATE SET cue=excluded.cue,
                history_length=excluded.history_length,history_digest=excluded.history_digest,
                edit_length=excluded.edit_length,edit_digest=excluded.edit_digest""",
                   (row["session"], cue, *native._prefix(state)))


def completion_status(checkpoint, database):
    """Return only No / Almost / Yes, based on replay-verified native history.

    The finite horizon is advisory. A reached target never ends play.
    The query does not provision, update, or extend private metadata.
    """
    state = _snapshot(checkpoint)
    uri = Path(database).resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        db.row_factory = sqlite3.Row
        # Consistent read snapshot across pacing and finale rows.
        db.execute("BEGIN")
        row = _binding(db, checkpoint, state)
        target = row["target"]
        if state["ending"]:
            return YES
        if target is None:
            cue = db.execute("SELECT * FROM finale WHERE session=?", (row["session"],)).fetchone()
            if cue is None:
                return NO
            _ancestor(state, cue)
            return CUES[cue["cue"]]
        completed = sum(s["status"] == "completed" for s in state["pacing"]["spotlights"])
        if completed >= target:
            return YES
        # Reserve the last ceil(target / 4) completed Spotlights for a finale.
        if completed >= target - (target + 3) // 4:
            return ALMOST
        return NO

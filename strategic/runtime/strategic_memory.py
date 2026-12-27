"""Experimental actor-local SQLite recall over a verified Strategic checkpoint.

Trusted host only. Rebuild from native observation, never from model text.
The database is disposable, contains one actor's knowledge, and grants no
authority or disclosure. The host sends only returned records to inference.
"""
from copy import deepcopy
import json
import sqlite3

from strategic.runtime import runner
from strategic.runtime.institutional_memory import recall
from strategic.runtime.observations import observe

MAX_RESULTS = 32


def _records(observation):
    """Yield record kind, native ID, known chronology, payload, and known links.

    Missing occurrence times remain NULL. A deadline is not an occurrence time,
    and an observed report's as-of time is not a hidden actual-state timestamp.
    """
    actor = observation["actor"]
    memory = recall(observation)
    messages = memory["communications"]
    message_parties = {m["id"]: {m["speaker"], *m["recipients"]} - {actor}
                       for m in messages}
    for message in messages:
        yield ("communication", message["id"], message["minute"], message,
               message_parties[message["id"]])
    for identity, detail in memory.get("established_context", {}).items():
        yield "establishment", identity, detail["updated_minute"], detail, ()
    for identity, proposition in memory["propositions"].items():
        counterparts = set().union(*(message_parties.get(source.get("id"), set())
                                     for source in proposition["sources"]))
        assessments = proposition["assessments"]
        minute = assessments[-1]["minute"] if assessments else None
        yield "proposition", identity, minute, proposition, counterparts
    for proposal in memory["proposals"]:
        yield ("proposal", proposal["id"], proposal.get("proposed_minute"), proposal,
               {proposal["proposer"], proposal["recipient"]} - {actor})
    for identity, agreement in memory["agreements"].items():
        # Scope is not consent; never infer undocumented unsigned participants.
        parties = set(agreement.get("participants", agreement["consenting"])) - {actor}
        yield "agreement", identity, None, agreement, parties
    for entry in memory["decisions"]:
        yield "decision", entry["decision_id"], entry["minute"], entry, ()
    for entry in memory.get("developments", []):
        yield "development", entry["id"], entry["minute"], entry, ()
    for key, report in memory["reports"].items():
        yield "report", key, report.get("as_of_minute"), report, ()
    for counterpart, relation in memory.get("diplomatic_history", {}).items():
        for group, kind in (("private_intentions", "intention"),
                            ("relationship_assessments", "assessment")):
            for topic in relation.get(group, {}).values():
                for entry in topic["history"]:
                    identity = entry.get("record_id", entry.get("claim_id"))
                    yield kind, identity, entry["minute"], entry, (counterpart,)


class MemoryBook:
    """Single-scope read-only projection; replace it after a checkpoint change.

    Revision and actor binding are trusted orchestration inputs, not part of the
    faction packet. No actor can select a different scope within this book.
    """

    def __init__(self, scenario, state, actor):
        # Bind observation and revision to the same detached input. The host
        # must still serialize checkpoint replacement with packet delivery.
        scenario, state = deepcopy(scenario), deepcopy(state)
        runner.verify_checkpoint(scenario, state)
        observation = observe(scenario, state, actor)
        self._binding = (runner.digest(scenario), runner.digest(state), actor)
        self._db = sqlite3.connect(":memory:")
        try:
            self._db.executescript("""
                PRAGMA foreign_keys = ON;
                CREATE TABLE records (
                    kind TEXT NOT NULL, identity TEXT NOT NULL,
                    minute INTEGER, payload TEXT NOT NULL,
                    PRIMARY KEY (kind, identity)
                );
                CREATE TABLE counterparts (
                    kind TEXT NOT NULL, identity TEXT NOT NULL, actor TEXT NOT NULL,
                    PRIMARY KEY (kind, identity, actor),
                    FOREIGN KEY (kind, identity) REFERENCES records(kind, identity)
                );
                CREATE INDEX counterpart_lookup ON counterparts(actor, kind, identity);
                CREATE INDEX chronological_lookup ON records(minute, kind, identity);
            """)
            with self._db:
                for kind, identity, minute, payload, parties in _records(observation):
                    self._db.execute("INSERT INTO records VALUES (?, ?, ?, ?)",
                                     (kind, identity, minute,
                                      json.dumps(payload, ensure_ascii=False, sort_keys=True)))
                    self._db.executemany("INSERT INTO counterparts VALUES (?, ?, ?)",
                                         ((kind, identity, party) for party in sorted(set(parties))))
            self._db.execute("PRAGMA query_only = ON")
        except BaseException:
            self._db.close()
            raise

    def search(self, scenario, state, actor, *, kind=None, identity=None,
               counterpart=None, at_or_after=None, limit=8):
        """Bounded exact search; unmatched IDs return no evidence.

        A missing record means no match in this actor's indexed evidence, not
        that an event never happened. No private revision or other-scope counts
        are returned. The host must check the same binding before delivery.
        """
        if self._binding != (runner.digest(scenario), runner.digest(state), actor):
            raise ValueError("stale or mismatched memory book")
        if (type(limit) is not int or not 1 <= limit <= MAX_RESULTS
                or (at_or_after is not None and
                    (type(at_or_after) is not int or at_or_after < 0))
                or any(v is not None and (not isinstance(v, str) or not v.strip())
                       for v in (kind, identity, counterpart))
                or counterpart == actor):
            raise ValueError("invalid memory search")
        conditions, parameters = [], []
        for field, value in (("kind", kind), ("identity", identity)):
            if value is not None:
                conditions.append("r." + field + " = ?")
                parameters.append(value)
        if at_or_after is not None:
            conditions.append("r.minute >= ?")
            parameters.append(at_or_after)
        if counterpart is not None:
            conditions.append("""EXISTS (SELECT 1 FROM counterparts c
                WHERE c.kind = r.kind AND c.identity = r.identity AND c.actor = ?)""")
            parameters.append(counterpart)
        sql = "SELECT kind, identity, minute, payload FROM records r"
        if conditions:
            sql += " WHERE " + " AND ".join(conditions)
        sql += " ORDER BY minute DESC, kind, identity LIMIT ?"
        rows = self._db.execute(sql, (*parameters, limit))
        return [{"kind": k, "id": i, "minute": m, "record": json.loads(payload)}
                for k, i, m, payload in rows]

    def close(self):
        self._db.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

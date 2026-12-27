"""Experimental, separately scoped SQLite recall over a verified Strategic checkpoint.

Trusted host only. Rebuild from native observation, never from model text.
The database is disposable, contains one actor's knowledge or referee-only evidence, and grants no
authority or disclosure. The host sends only returned records to inference.
"""
from copy import deepcopy
import json
import sqlite3

from strategic.runtime import runner, establishment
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

    # Repeated native project/event IDs are qualified by the reported time.
    for kind, entries in (("project_result", memory["project_results"]),
                          ("matrix_development", memory.get("matrix_development_history", []))):
        for entry in entries:
            yield kind, _history_id(entry), entry["minute"], entry, ()
    for kind, field in (("stock_account", "stock_accounts"),
                        ("reserve_account", "reserve_accounts")):
        for identity, account in observation.get(field, {}).items():
            yield kind, identity, observation["minute"], account, ()
    for entry in observation.get("ferry_service", {}).get("completed_service", []):
        yield "ferry_service", str(entry["minute"]), entry["minute"], entry, ()


def _history_id(entry):
    return json.dumps([entry["id"], entry["minute"]], separators=(",", ":"), ensure_ascii=False)


def _referee_records(scenario, state):
    """Only accepted native evidence, as distinct from actor reports or claims.

    Native requests include admitted intent and pending requests, not necessarily
    fulfilled outcomes. No private future wildcard pool or unaccepted proposals.
    """
    for identity, detail in establishment.entities(state).items():
        yield "establishment", identity, detail["updated_minute"], detail, detail["audience"]
    for entry in state["requests"]:
        parties = {entry["actor"]} if entry["actor"] is not None else set()
        if entry.get("origin") == "communication":
            msg = entry["communication"]
            parties.update(msg["recipients"])
            yield ("communication", msg["id"], entry["minute"],
                   {"speaker": entry["actor"], "minute": entry["minute"],
                    "turn": entry["turn"], **msg}, parties)
        yield "native_request", str(entry["sequence"]), entry["minute"], entry, parties
    for identity, proposal in state.get("negotiations", {}).items():
        yield ("proposal", identity, proposal.get("proposed_minute"), proposal,
               (proposal["proposer"], proposal["recipient"]))
    for identity, agreement in scenario.get("agreements", {}).items():
        result = next((row for row in state.get("agreement_results", [])
                       if row["id"] == identity), None)
        yield ("agreement", identity, result["minute"] if result else None,
               {"terms": agreement, "result": result}, agreement["consent"])
    for identity, event in state.get("generated_events", {}).items():
        yield "native_development", identity, event["scheduled_minute"], event, ()
    for kind, entries in (("project_result", state.get("project_results", [])),
                          ("matrix_development" if "matrix_effects" in scenario else "background_event",
                           state.get("background_events", []))):
        for entry in entries:
            yield kind, _history_id(entry), entry["minute"], entry, (entry["participant"],)
    for key, value in state["values"].items():
        yield "world_value", key, state["minute"], {"value": value}, ()
    for index, entry in enumerate(state["ledger"], 1):
        yield "native_ledger", str(index), entry["minute"], entry, ()
    for entry in state.get("ferry_results", []):
        yield "ferry_result", str(entry["minute"]), entry["minute"], entry, ()
    for identity, account in scenario.get("stock_accounts", {}).items():
        yield ("stock_account", identity, state["minute"],
               {"definition": account, "balance": state["values"][account["key"]]},
               (account["owner"],))
    for identity, account in scenario.get("reserve_accounts", {}).items():
        yield ("reserve_account", identity, state["minute"],
               {"definition": account, "available": state["values"][account["available"]],
                "depleted": state["values"][account["depleted"]],
                "commitments": {cid: state["values"][key] for cid, key in account["commitments"].items()}},
               (account["owner"],))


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
        self._index(scenario, state, actor, _records(observation))

    def _index(self, scenario, state, actor, records):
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
                for kind, identity, minute, payload, parties in records:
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
                or (counterpart is not None and counterpart == actor)):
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


class RefereeMemoryBook(MemoryBook):
    """Distinct trusted referee projection; never redistribute its raw results.

    There is no actor-selector argument. World values and native requests are
    explicitly separated from the actor book's reports and observed decisions.
    """

    def __init__(self, scenario, state):
        scenario, state = deepcopy(scenario), deepcopy(state)
        runner.verify_checkpoint(scenario, state)
        self._index(scenario, state, None, _referee_records(scenario, state))

    def search(self, scenario, state, **filters):
        return super().search(scenario, state, None, **filters)

"""Rebuildable, scoped narrative-memory index; checkpoint remains authoritative.

The database is a trusted GM/engine artifact, never a player download.
Only the query interface is suitable for player-facing presentation.
"""
import json
import sqlite3
from contextlib import closing

from age_runtime.mythos import epistemic, improvisation

SCHEMA = """
CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE memory (
    id TEXT PRIMARY KEY, kind TEXT NOT NULL, turn INTEGER,
    location TEXT, content TEXT NOT NULL, payload TEXT NOT NULL
);
CREATE TABLE audience (
    memory_id TEXT NOT NULL REFERENCES memory(id), scope TEXT NOT NULL,
    PRIMARY KEY(memory_id, scope)
);
CREATE TABLE participant (
    memory_id TEXT NOT NULL REFERENCES memory(id), actor TEXT NOT NULL,
    PRIMARY KEY(memory_id, actor)
);
CREATE TABLE reference (
    memory_id TEXT NOT NULL REFERENCES memory(id), kind TEXT NOT NULL,
    target TEXT NOT NULL, PRIMARY KEY(memory_id, kind, target)
);
CREATE INDEX reference_target ON reference(kind, target);
CREATE INDEX memory_location ON memory(location);
CREATE INDEX memory_kind ON memory(kind);
CREATE INDEX participant_actor ON participant(actor);
CREATE INDEX audience_scope ON audience(scope);
"""


def encode(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def _build(db, state, public, revision, rules=None):
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA)
    db.executemany("INSERT INTO metadata VALUES (?, ?)", [
        ("revision", revision), ("scenario", state["scenario"]), ("schema", "2")])

    def add(identity, kind, payload, content, scopes, actors=(), turn=None, location=None):
        db.execute("INSERT INTO memory VALUES (?, ?, ?, ?, ?, ?)",
                   (identity, kind, turn, location, content, encode(payload)))
        db.executemany("INSERT INTO audience VALUES (?, ?)",
                       [(identity, scope) for scope in sorted(set(scopes))])
        db.executemany("INSERT INTO participant VALUES (?, ?)",
                       [(identity, actor) for actor in sorted(set(actors))])

    # Public content comes only from the existing player projection.
    for kind, field in (("discovery", "discoveries"), ("observation", "observations"),
                        ("detail", "remembered_details"), ("agreement", "narrative_agreements"),
                        ("memory", "memories"), ("objective", "pc_objectives"),
                        ("improvised_discovery", "improvised_discoveries")):
        for i, item in enumerate(public.get(field, [])):
            payload = item if isinstance(item, dict) else {"value": item}
            add(f"public:{kind}:{i}", kind, payload, encode(item), ("player", "gm"),
                turn=payload.get("turn"), location=payload.get("location"))

    # Separate public and private versions: do not share a row containing
    # secret intent, subjective stance or a private proposition identifier.
    for entry in epistemic.public_projection(state):
        add(f"public:dialogue:{entry['id']}", "dialogue", entry, entry["claim"],
            ("player",), (entry["speaker"], entry["listener"]),
            entry["turn"], entry["location"])
    for entry in state.get("dialogue", []):
        add(f"gm:dialogue:{entry['id']}", "private_dialogue", entry, entry["claim"],
            ("gm",), (entry["speaker"], entry["listener"]), entry["turn"], entry["location"])

    for actor, npc in sorted(state["npcs"].items()):
        private = {key: npc[key] for key in ("name", "motivation", "secret", "location")}
        add(f"gm:actor:{actor}", "private_actor", private,
            npc["name"] + "\n" + str(npc["motivation"]) + "\n" + str(npc["secret"]),
            ("gm",), (actor,), location=npc["location"])
        if npc["encounters"]:
            contact = next(c for c in public["contacts"] if c["name"] == npc["name"])
            add(f"public:actor:{actor}", "contact", contact, npc["name"] + "\n" + npc["public_role"],
                ("player", "gm"), (actor,))

    if rules is not None:
        _index_provenance(db, state, rules, add)
    db.commit()


def _index_provenance(db, state, rules, add):
    """Private graph; never upgrade a received allegation into a public fact."""
    def link(identity, kind, target):
        db.execute("INSERT OR IGNORE INTO reference VALUES (?, ?, ?)",
                   (identity, kind, str(target)))

    for proposition in epistemic.proposition_projection(state, rules, state["npcs"]):
        pid = proposition["id"]
        identity = "gm:proposition:" + pid
        add(identity, "proposition", proposition, proposition["text"],
            ("gm",), proposition["actors"])
        link(identity, "proposition", pid)
        for access in proposition["actors"].values():
            for source in access["access"]:
                if source["kind"] == "received_claim":
                    link(identity, "claim", source["id"])
        # Only linked GM records carry the private proposition identity.
        for entry in state.get("dialogue", []):
            if entry.get("proposition") == pid:
                link("gm:dialogue:" + str(entry["id"]), "proposition", pid)
                link("gm:dialogue:" + str(entry["id"]), "claim", entry["id"])

    authored = rules.get("mystery_graph", {}).get("threads", {})
    dynamic, _, links, _, _ = improvisation.fold(state)
    for tid, spec in sorted({**authored, **dynamic}.items()):
        known = sorted(improvisation.thread_evidence(state, rules, tid))
        related = set(spec.get("related", []))
        for edge in links:
            if edge["from"] == tid:
                related.add(edge["to"])
            if edge["to"] == tid:
                related.add(edge["from"])
        payload = {"id": tid, "question": spec["question"],
                   "pc_evidence": known, "related": sorted(related),
                   "lifecycle": improvisation.lifecycle(state, rules, tid)}
        identity = "gm:thread:" + tid
        add(identity, "mystery_thread", payload, spec["question"], ("gm",))
        link(identity, "thread", tid)
        # Index actual associations even if evidence is not yet acquired.
        # The resulting links are exclusively GM-side.
        pids = set(spec.get("evidence", [])) | set(known)
        for entry in improvisation.records(state):
            if entry.get("thread") == tid:
                if entry["operation"] == "evidence":
                    pids.add(entry["proposition"])
                elif entry["operation"] in ("discover", "npc_discover"):
                    pids.add(entry["id"])
        for pid in sorted(pids):
            link(identity, "proposition", pid)
            prop = "gm:proposition:" + pid
            if db.execute("SELECT 1 FROM memory WHERE id=?", (prop,)).fetchone():
                link(prop, "thread", tid)
        for other in sorted(related):
            link(identity, "related_thread", other)


def open_index(state, public, revision, *, rules=None):
    """Caller supplies the verified checkpoint and its full player projection."""
    db = sqlite3.connect(":memory:")
    try:
        _build(db, state, public, revision, rules)
    except BaseException:
        db.close()
        raise
    return db


def retrieve(db, *, scope, actor=None, location=None, kind=None, query=None, proposition=None, thread=None, limit=20):
    """Exact scoped relational lookup; literal substring search, stable order."""
    if scope not in ("player", "gm") or type(limit) is not int or not 1 <= limit <= 100:
        raise ValueError("invalid memory retrieval scope or limit")
    filters = ["a.scope = ?"]
    args = [scope]
    for column, value in (("m.location", location), ("m.kind", kind)):
        if value is not None:
            if not isinstance(value, str):
                raise ValueError("invalid memory filter")
            filters.append(column + " = ?")
            args.append(value)
    if actor is not None:
        if not isinstance(actor, str):
            raise ValueError("invalid memory actor")
        filters.append("EXISTS (SELECT 1 FROM participant p WHERE p.memory_id=m.id AND p.actor=?)")
        args.append(actor)
    for ref_kind, value in (("proposition", proposition), ("thread", thread)):
        if value is not None:
            if scope != "gm" or not isinstance(value, str) or not value:
                raise ValueError("private reference filter requires GM scope")
            filters.append("EXISTS (SELECT 1 FROM reference r WHERE r.memory_id=m.id AND r.kind=? AND r.target=?)")
            args.extend((ref_kind, value))
    if query is not None:
        if not isinstance(query, str) or not query.strip() or len(query) > 400:
            raise ValueError("invalid memory search")
        filters.append("instr(lower(m.content), lower(?)) > 0")
        args.append(query)
    sql = ("SELECT m.id,m.kind,m.turn,m.location,m.payload FROM memory m "
           "JOIN audience a ON a.memory_id=m.id WHERE " + " AND ".join(filters)
           + " ORDER BY m.turn DESC, m.id LIMIT ?")
    return [{"id": ident, "kind": k, "turn": t, "location": loc, "data": json.loads(payload)}
            for ident, k, t, loc, payload in db.execute(sql, [*args, limit])]


def inspect_checkpoint(path, **filters):
    """Read-only trusted runtime API; rebuild from verified JSON on demand."""
    from age_runtime.mythos import mythos
    state = mythos._verified_read(path)
    _, rules = mythos.load(state["scenario"])
    with closing(open_index(state, mythos.view(state, full_history=True),
                            mythos.digest(state), rules=rules)) as db:
        return {"revision": mythos.digest(state), "entries": retrieve(db, **filters)}

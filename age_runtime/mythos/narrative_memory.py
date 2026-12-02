"""Rebuildable, scoped narrative-memory index; checkpoint remains authoritative.

The database is a trusted GM/engine artifact, never a player download.
Only the query interface is suitable for player-facing presentation.
"""
import json
import sqlite3
from contextlib import closing

from age_runtime.mythos import epistemic, improvisation, spatial, events
from datetime import datetime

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
                actors=(payload["npc"],) if kind == "agreement" else (),
                turn=payload.get("turn"), location=payload.get("location"))

    for i, item in enumerate(state.get("punctuated_intervals", [])):
        visible = {k: v for k, v in item.items() if k != "basis"}
        add(f"public:punctuated:{i}", "punctuated_interval", visible, encode(visible),
            ("player",), ("pc",), item["turn"], item["location"])
        add(f"gm:punctuated:{i}", "punctuated_interval", item, encode(item),
            ("gm",), ("pc",), item["turn"], item["location"])

    # GM Fiat facts are authoritative checkpoint records. Index separate
    # actor-known and private payloads; never leak basis or hidden successors.
    from age_runtime.mythos import gm_facts
    for item in gm_facts.projection(state):
        add("gm:fact:" + item["id"], "gm_fact", item, encode(item),
            ("gm",), item["known_by"], item["turn"], item["location"])
    for item in gm_facts.projection(state, actor="pc"):
        add("public:fact:" + item["id"], "gm_fact", item, item["description"],
            ("player",), ("pc",), item["turn"], item["location"])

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
        if rules.get("environmental_context"):
            _index_environment(db, state, rules, add)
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


def validate_environment(rules):
    """Only explicit, scenario-local associations are admissible."""
    cfg = rules["environmental_context"]
    if not isinstance(cfg, dict) or set(cfg) - {"clocks", "events"} or "spatial" not in rules:
        raise ValueError("invalid environmental context")
    for group, known in (("clocks", set(rules.get("event_clocks", {}))),
                         ("events", {e["id"] for e in rules.get("events", [])})):
        entries = cfg.get(group, {})
        if not isinstance(entries, dict) or set(entries) - known:
            raise ValueError("unknown environmental event referent")
        for spec in entries.values():
            if not isinstance(spec, dict) or set(spec) - {"locations", "actors", "circumstance"}:
                raise ValueError("invalid environmental association")
            for field, allowed in (("locations", set(rules["locations"])),
                                   ("actors", set(rules["npcs"]))):
                values = spec.get(field, [])
                if not isinstance(values, list) or any(not isinstance(v, str) or v not in allowed for v in values):
                    raise ValueError("unknown environmental " + field)
            if "circumstance" in spec and (not isinstance(spec["circumstance"], str)
                    or not spec["circumstance"].strip() or len(spec["circumstance"]) > 240):
                raise ValueError("invalid environmental circumstance")


def _index_environment(db, state, rules, add):
    """Derived GM-only associations; no new facts or actor knowledge."""
    config = rules["spatial"]
    now = datetime.fromisoformat(state["time"])
    flags = state["flags"]
    clocks = rules.get("event_clocks", {})
    records = state.get("narrative_events", {})
    associations = rules["environmental_context"]
    validate_environment(rules)
    def link(identity, kind, target):
        db.execute("INSERT OR IGNORE INTO reference VALUES (?, ?, ?)",
                   (identity, kind, target))
    def row(identity, kind, payload, locations, actors=()):
        add(identity, kind, payload, encode(payload), ("gm",), actors,
            turn=state["turn"])
        for loc in sorted(set(locations)):
            link(identity, "location", loc)
    for loc, node in sorted(config["nodes"].items()):
        actors = sorted(n for n, npc in state["npcs"].items()
                        if npc["location"] == loc)
        row("gm:location:" + loc, "environment_location",
            {"location": loc, "zone": node["zone"], "anchored_actors": actors},
            [loc], actors)
    for edge in config["edges"]:
        origin, destination = edge["from"], edge["to"]
        identity = "gm:route:" + encode([origin, destination])
        conditions = set(edge.get("requires_flags", [])) | set(edge.get("excludes_flags", []))
        related = sorted(k for k, spec in clocks.items()
                         if conditions & set(spec.get("grant", [])))
        payload = {"from": origin, "to": destination, "at": state["time"],
                   "terrain": edge["terrain"],
                   "available_for_pc_now": spatial.edge_available(edge, now, flags),
                   "required_flags": edge.get("requires_flags", []),
                   "excluded_flags": edge.get("excludes_flags", []),
                   "opens": edge.get("opens"), "closes": edge.get("closes"),
                   "related_clocks": related}
        if edge["terrain"] != "Impassable":
            payload["seconds"] = spatial.edge_seconds(edge)
        row(identity, "environment_route", payload, [origin, destination])
        for k in related:
            link(identity, "event_clock", k)
    for key, spec in sorted(clocks.items()):
        data = records.get("clocks", {}).get(key)
        if data is None:
            continue
        locations = set(spec.get("locations", []))
        for edge in config["edges"]:
            conditions = set(edge.get("requires_flags", [])) | set(edge.get("excludes_flags", []))
            if conditions & set(spec["grant"]):
                locations.update((edge["from"], edge["to"]))
        association = associations.get("clocks", {}).get(key, {})
        locations.update(association.get("locations", []))
        payload = {"id": key, "name": spec["name"], "source": spec["source"],
                   "marks": data["marks"], "segments": spec["segments"],
                   "resolved": data["resolved"], "eligible_now": not data["resolved"] and events.eligible(state, spec),
                   "elapsed_segment_seconds": data["seconds"],
                   "interval_seconds": spec.get("interval_seconds"),
                   "grants": spec["grant"],
                   "history": [e for e in records.get("ledger", []) if e.get("clock") == key or e.get("adjustment") == key or e.get("timing_lock") == key][-4:],
                   "circumstance": association.get("circumstance")}
        identity = "gm:clock:" + key
        row(identity, "environment_clock", payload, locations, association.get("actors", []))
        link(identity, "event_clock", key)
    for spec in rules.get("events", []):
        key = spec["id"]
        association = associations.get("events", {}).get(key, {})
        locations = set(spec.get("locations", [])) | set(association.get("locations", []))
        row("gm:dated:" + key, "environment_event",
            {"id": key, "scheduled_at": spec["at"], "resolved": key in state["events_seen"],
             "grants": spec.get("grant", []), "circumstance": association.get("circumstance")},
            locations, association.get("actors", []))


def open_index(state, public, revision, *, rules=None):
    """Caller supplies the verified checkpoint and its full player projection."""
    db = sqlite3.connect(":memory:")
    try:
        _build(db, state, public, revision, rules)
    except BaseException:
        db.close()
        raise
    return db


def retrieve(db, *, scope, actor=None, location=None, kind=None, query=None, proposition=None, thread=None, environment_location=None, event_clock=None, limit=20):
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
    for ref_kind, value in (("proposition", proposition), ("thread", thread),
                            ("location", environment_location), ("event_clock", event_clock)):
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


def contextual(db, state, participants, *, limit=12):
    """Rank existing records; no semantic inference or new authority.

    Separate shared recollection from private continuity. Never use a
    private record's content as a player-facing memory. Significance affects
    selection only, not what the character actually knows.
    """
    if type(limit) is not int or not 2 <= limit <= 100:
        raise ValueError("invalid contextual memory limit")
    actors = set(participants) & set(state["npcs"])
    location = state["location"]
    salient = {e["id"] for e in state.get("dialogue", [])
               if e.get("npc_reaction", {}).get("significance") or e.get("proposition")}
    for e in state.get("emotional_episodes", []):
        salient.update(e.get("claim_ids", []))
    public = []
    private = []
    # Rank the whole eligible index before truncation, not a recent tail.
    rows = db.execute("SELECT m.id,m.kind,m.turn,m.location,m.payload,a.scope "
                      "FROM memory m JOIN audience a ON a.memory_id=m.id "
                      "ORDER BY m.id,a.scope").fetchall()
    for ident, kind, turn, loc, raw, scope in rows:
        if scope == "gm" and not ident.startswith("gm:"):
            continue
        data = json.loads(raw)
        linked = {r[0] for r in db.execute(
            "SELECT actor FROM participant WHERE memory_id=?", (ident,))}
        actor_match = bool(actors & linked)
        local = loc is not None and loc == location
        if kind.startswith("environment_"):
            local = bool(db.execute("SELECT 1 FROM reference WHERE memory_id=? AND kind='location' AND target=?", (ident, location)).fetchone())
        # A private off-scene exchange or actor is not context merely because
        # its location matches the protagonist's present location.
        if scope == "gm" and kind in ("private_actor", "private_dialogue", "proposition") and not actor_match:
            continue
        if kind == "mystery_thread":
            # Latent threads never enter automatic retrieval.
            if not data["pc_evidence"]:
                continue
            # Require an actual link to an actor-relevant proposition.
            relevant = any(db.execute(
                "SELECT 1 FROM participant WHERE memory_id=? AND actor=?",
                ("gm:proposition:" + pid, actor)).fetchone()
                for pid in data["pc_evidence"] for actor in actors)
            if not relevant:
                continue
        elif not actor_match and not local:
            continue
        reasons = []
        score = 0
        if actor_match:
            score += 8
            reasons.append("participant")
        if local:
            score += 4
            reasons.append("location")
        if kind in ("dialogue", "private_dialogue") and data["id"] in salient:
            score += 12
            reasons.append("significant_exchange")
        if kind == "agreement" and data.get("status") == "active":
            score += 12
            reasons.append("active_obligation")
        # A concluded commitment can matter when its actual participant
        # returns. Keep active obligations ahead of these callbacks; do not
        # promote expired permissions or unrelated off-scene agreements.
        if (kind == "agreement" and actor_match and data.get("kind") == "commitment"
                and data.get("status") in ("fulfilled", "broken", "released")):
            score += 10
            reasons.append("resolved_commitment")
        if kind == "mystery_thread":
            score += 10
            reasons.append("encountered_thread")
        if kind == "proposition":
            score += 6
            reasons.append("actor_knowledge")
        if kind == "gm_fact":
            score += 10
            reasons.append("established_world_fact")
        if kind == "environment_clock" and data["resolved"]:
            score += 6
            reasons.append("committed_environment_change")
        if kind == "private_actor":
            # Current actor profiles are already in the GM packet.
            continue
        if scope == "gm" and kind == "private_dialogue" and "pc" in linked:
            # Shared dialogue is already eligible for public recollection.
            # Preserve private annotations only when they are meaningful.
            if not (data.get("npc_reaction") or data.get("proposition") or
                    data.get("speaker_intent") in ("deceive", "fabricate")):
                continue
        record = {"id": ident, "kind": kind, "turn": turn, "location": loc,
                  "data": data, "reasons": reasons}
        (public if scope == "player" else private).append(
            (-score, -(turn if turn is not None else -1), ident, record))
    def select(items, cap):
        return [item[3] for item in sorted(items, key=lambda x: x[:3])[:cap]]
    # Reserve room for both scopes, then use spare capacity if one is empty.
    pcap = min(len(public), (limit + 1) // 2)
    gcap = min(len(private), limit - pcap)
    pcap = min(len(public), limit - gcap)
    return {"player_recollections": select(public, pcap),
            "private_continuity": select(private, gcap),
            "authority": ("Candidates only. Relevance is not truth, permission, "
                          "or a mechanical bonus. Narrate only character-known information; "
                          "do not reveal private selection reasons or interpretations.")}


def contextual_projection(state, public, rules, participants, *, limit=12):
    """Disposable projection; the full verified checkpoint remains authoritative."""
    if state.get("ending"):
        return {"player_recollections": [], "private_continuity": [],
                "authority": "Adventure ended; no further gameplay."}
    with closing(open_index(state, public, public["revision"], rules=rules)) as db:
        return contextual(db, state, participants, limit=limit)

"""Opt-in private dramatic seed reserve. Trusted facilitator API, not world authority.

The host supplies verified revision, completed Spotlight count, active actor roles
and eligible seeds. Only offer() is intended for the GM-facing adapter. Never
expose the database, provisioning calls or eligibility lists to that adapter.
"""
import hashlib
import json
import re
import sqlite3
from contextlib import contextmanager
from pathlib import Path

SCHEMA = """
CREATE TABLE meta (session TEXT NOT NULL, seed TEXT NOT NULL, source TEXT NOT NULL,
    revision TEXT, completed INTEGER NOT NULL DEFAULT 0, ended INTEGER NOT NULL DEFAULT 0);
CREATE TABLE revisions (id TEXT PRIMARY KEY);
CREATE TABLE seeds (id TEXT PRIMARY KEY, scope TEXT NOT NULL, emphasis TEXT NOT NULL, text TEXT NOT NULL);
CREATE TABLE actors (id TEXT PRIMARY KEY, role TEXT NOT NULL CHECK(role IN ('pivoton','major')));
CREATE TABLE eligible (actor TEXT REFERENCES actors(id) ON DELETE CASCADE,
    seed TEXT REFERENCES seeds(id), PRIMARY KEY(actor,seed));
CREATE TABLE hooks (id TEXT PRIMARY KEY, actor TEXT NOT NULL, seed TEXT REFERENCES seeds(id),
    status TEXT NOT NULL CHECK(status IN ('reserve','offered','deferred','realized','resolved','retired')),
    evidence TEXT);
CREATE UNIQUE INDEX live_seed ON hooks(seed) WHERE status IN ('reserve','offered','deferred','realized');
CREATE INDEX actor_hooks ON hooks(actor,status);
CREATE TABLE offers (boundary INTEGER PRIMARY KEY, id TEXT UNIQUE NOT NULL, hook TEXT REFERENCES hooks(id), trigger TEXT NOT NULL,
    outcome TEXT, basis TEXT);
"""
TRIGGERS = ('periodic', 'predicament-resolved', 'actor-relevant', 'transition', 'request')
MINIMUM = {'pivoton': 3, 'major': 1}


def _digest(*parts):
    # Length-prefix fields to avoid delimiter collisions.
    return hashlib.sha256(''.join(f'{len(str(p))}:{p}' for p in parts).encode()).hexdigest()


def _string(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'invalid {label}')
    return value


def contextual_seeds(markdown, pool):
    """Import one reviewed scenario pool from the existing Markdown source."""
    if pool not in ('U', 'W', 'T', 'B'):
        raise ValueError('unknown contextual pool')
    rows = []
    for line in markdown.splitlines():
        if not re.match(r'^\| [UWTB]\d{2} \|', line):
            continue
        cells = [part.strip() for part in line.strip('|').split('|')]
        if len(cells) != 5 or not all(cells):
            raise ValueError('invalid contextual seed row')
        identity, _, scope, emphasis, text = cells
        if identity.startswith(pool):
            rows.append((identity, scope, emphasis, text))
    if not rows or len({r[0] for r in rows}) != len(rows):
        raise ValueError('missing or duplicate contextual seed')
    return sorted(rows)


@contextmanager
def _transaction(path, existing=None):
    # The trusted native adapter owns one transaction across binding and reserve updates.
    if existing is not None:
        yield existing
        return
    # A missing sidecar must never silently create an empty session.
    db = sqlite3.connect(Path(path).resolve().as_uri() + '?mode=rw', uri=True)
    db.row_factory = sqlite3.Row
    try:
        db.execute('PRAGMA foreign_keys = ON')
        db.execute('BEGIN IMMEDIATE')
        yield db
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()


def initialize(path, session, seed, markdown, pool):
    """Host only: create a session-private database, never overwrite one."""
    _initialize_rows(path, session, seed, contextual_seeds(markdown, pool), _digest(markdown))


def initialize_mixed(path, session, seed, sources, manifest):
    """Host only: import explicitly approved IDs from reviewed source pools."""
    if set(manifest) != {'version', 'scenario', 'layers'}:
        raise ValueError('invalid shared pool manifest')
    _string(manifest['version'], 'manifest version')
    _string(manifest['scenario'], 'manifest scenario')
    layers = manifest['layers']
    if not isinstance(layers, dict) or not layers or set(layers) - {'universal', 'genre', 'campaign', 'scenario'}:
        raise ValueError('invalid pool layers')
    approved = []
    for ids in layers.values():
        if not isinstance(ids, list) or not all(isinstance(i, str) for i in ids):
            raise ValueError('invalid approved IDs')
        approved.extend(ids)
    if not approved or len(set(approved)) != len(approved):
        raise ValueError('empty or duplicate approved IDs')
    catalog = {}
    source_pins = {}
    for name, markdown in sorted(sources.items()):
        _string(name, 'source name')
        source_pins[name] = hashlib.sha256(markdown.encode('utf-8')).hexdigest()
        prefixes = set(re.findall(r'^\| ([UWTB])\d{2} \|', markdown, re.M))
        if not prefixes:
            raise ValueError('source has no contextual rows')
        for pool in sorted(prefixes):
            for row in contextual_seeds(markdown, pool):
                if row[0] in catalog:
                    raise ValueError('duplicate source seed ID')
                catalog[row[0]] = row
    if set(approved) - catalog.keys():
        raise ValueError('approved ID missing from sources')
    descriptor = json.dumps({'manifest': manifest, 'sources': source_pins}, sort_keys=True,
                            separators=(',', ':'), ensure_ascii=False)
    _initialize_rows(path, session, seed, [catalog[i] for i in sorted(approved)],
                     _digest(descriptor), descriptor=descriptor)


def _initialize_rows(path, session, seed, rows, source, *, descriptor=None):
    _string(session, 'session')
    if type(seed) is not int:
        raise ValueError('seed must be an integer')
    path = Path(path)
    path.touch(mode=0o600, exist_ok=False)
    try:
        with _transaction(path) as db:
            # execute individual DDL statements; executescript commits implicitly.
            for statement in SCHEMA.split(';'):
                if statement.strip():
                    db.execute(statement)
            db.execute('INSERT INTO meta(session,seed,source) VALUES (?,?,?)',
                       (session, str(seed), source))
            db.executemany('INSERT INTO seeds VALUES (?,?,?,?)', rows)
            if descriptor is not None:
                db.execute('CREATE TABLE import_manifest (descriptor TEXT NOT NULL)')
                db.execute('INSERT INTO import_manifest VALUES (?)', (descriptor,))
    except BaseException:
        path.unlink(missing_ok=True)
        raise


def _meta(db, session, revision=None):
    row = db.execute('SELECT * FROM meta').fetchone()
    if row is None or row['session'] != session:
        raise ValueError('sidecar/session mismatch')
    if revision is not None and row['revision'] != revision:
        raise ValueError('stale or unsynchronized revision')
    return row


def _refill(db, meta):
    if meta['ended']:
        return {}
    # Keep delivered hooks fixed. Unoffered reservations can be reassigned to
    # satisfy scarce actor scopes rather than letting early actors hoard seeds.
    actors = db.execute("SELECT * FROM actors ORDER BY (role='pivoton') DESC,id").fetchall()
    eligible = {actor['id']: [] for actor in actors}
    for row in db.execute('SELECT actor,seed FROM eligible ORDER BY actor,seed'):
        eligible[row['actor']].append(row['seed'])
    used = {r[0] for r in db.execute('SELECT h.seed FROM offers o JOIN hooks h ON h.id=o.hook')}
    existing = {(r['actor'], r['seed']): r['id'] for r in db.execute(
        "SELECT * FROM hooks WHERE status='reserve'")}
    slots = []
    for actor in actors:
        identity = actor['id']
        fixed = db.execute("""SELECT count(*) FROM hooks h WHERE h.actor=? AND
            (h.status='realized' OR (h.status IN ('offered','deferred') AND
             EXISTS(SELECT 1 FROM eligible e WHERE e.actor=h.actor AND e.seed=h.seed)))""",
                           (identity,)).fetchone()[0]
        slots.extend((identity, i) for i in range(max(0, MINIMUM[actor['role']] - fixed)))
    candidates = {identity: sorted((sid for sid in ids if sid not in used),
                  key=lambda sid: ((identity, sid) not in existing,
                                   _digest(meta['seed'], meta['revision'], identity, sid), sid))
                  for identity, ids in eligible.items()}
    match = {}

    def assign(slot, seen):
        for sid in candidates[slot[0]]:
            if sid in seen:
                continue
            seen.add(sid)
            if sid not in match or assign(match[sid], seen):
                match[sid] = slot
                return True
        return False

    # Seed the matching with existing eligible reserves, then augment only
    # when necessary. This achieves the maximum feasible number of slots.
    filled = set()
    for slot in slots:
        for sid in candidates[slot[0]]:
            if (slot[0], sid) in existing and sid not in match:
                match[sid] = slot
                filled.add(slot)
                break
    for slot in slots:
        if slot not in filled:
            assign(slot, set())
    wanted = {(slot[0], sid) for sid, slot in match.items()}
    for key, hid in existing.items():
        if key not in wanted:
            db.execute("UPDATE hooks SET status='retired',evidence='unoffered reservation reassigned' WHERE id=?", (hid,))
    for identity, sid in sorted(wanted - existing.keys()):
        hid = _digest(meta['session'], meta['revision'], identity, sid)[:32]
        db.execute("""INSERT INTO hooks VALUES (?,?,?,'reserve',NULL)
            ON CONFLICT(id) DO UPDATE SET status='reserve',evidence=NULL""", (hid, identity, sid))
    deficits = {}
    matched_slots = set(match.values())
    for slot in slots:
        if slot not in matched_slots:
            deficits[slot[0]] = deficits.get(slot[0], 0) + 1
    return deficits


def sync(path, session, revision, completed, actors, *, ended=False, _db=None):
    """Host only: sync a verified checkpoint snapshot; return private deficits.

    actors maps actor ID to {'role': 'pivoton'|'major', 'eligible': [seed IDs]}.
    The scope prose is not executable; the host must supply eligible IDs.
    A new branch or rollback requires its matching saved sidecar, not sync.
    """
    _string(revision, 'revision')
    if type(completed) is not int or completed < 0 or type(ended) is not bool:
        raise ValueError('invalid pacing snapshot')
    if not isinstance(actors, dict):
        raise ValueError('invalid actor snapshot')
    normalized = {}
    for actor, spec in actors.items():
        _string(actor, 'actor')
        if not isinstance(spec, dict) or set(spec) != {'role', 'eligible'} or spec['role'] not in MINIMUM:
            raise ValueError('invalid actor role/scope')
        ids = spec['eligible']
        if not isinstance(ids, list) or any(not isinstance(s, str) for s in ids):
            raise ValueError('invalid eligible seeds')
        normalized[actor] = (spec['role'], sorted(set(ids)))
    with _transaction(path, _db) as db:
        meta = _meta(db, session)
        known = {r[0] for r in db.execute('SELECT id FROM seeds')}
        if any(set(ids) - known for _, ids in normalized.values()):
            raise ValueError('unknown or out-of-pool seed')
        if completed < meta['completed'] or (meta['ended'] and not ended):
            raise ValueError('checkpoint rollback or reopened terminal session')
        if revision == meta['revision']:
            old = {r['id']: (r['role'], [s[0] for s in db.execute(
                'SELECT seed FROM eligible WHERE actor=? ORDER BY seed', (r['id'],))])
                   for r in db.execute('SELECT * FROM actors')}
            if completed != meta['completed'] or ended != bool(meta['ended']) or normalized != old:
                raise ValueError('conflicting snapshot for same revision')
            return _refill(db, meta)
        if db.execute('SELECT 1 FROM revisions WHERE id=?', (revision,)).fetchone():
            raise ValueError('previous revision cannot replace current snapshot')
        db.execute('INSERT INTO revisions VALUES (?)', (revision,))
        db.execute('UPDATE meta SET revision=?,completed=?,ended=?', (revision, completed, int(ended)))
        db.execute('DELETE FROM actors')
        for actor, (role, ids) in sorted(normalized.items()):
            db.execute('INSERT INTO actors VALUES (?,?)', (actor, role))
            db.executemany('INSERT INTO eligible VALUES (?,?)', [(actor, s) for s in ids])
        # Only prospective, uncommitted hooks can be retired by scope changes.
        db.execute("""UPDATE hooks SET status='retired',evidence='scope no longer eligible'
            WHERE status IN ('reserve','deferred') AND NOT EXISTS(
                SELECT 1 FROM eligible e WHERE e.actor=hooks.actor AND e.seed=hooks.seed)""")
        return _refill(db, _meta(db, session, revision))


def offer(path, session, revision, trigger='periodic', *, actor=None, _db=None):
    """Return at most one selected provocation; no reserve counts or future seeds.

    One offer slot per completed-Spotlight boundary, including explicit triggers.
    Host must gate actor access; actor is a focus filter, not authentication.
    Repeated requests return the same still-pending offer, never a reroll.
    """
    _string(revision, 'revision')
    if actor is not None:
        _string(actor, 'actor')
    if trigger not in TRIGGERS:
        raise ValueError('invalid dramatic trigger')
    with _transaction(path, _db) as db:
        meta = _meta(db, session, revision)
        if meta['revision'] is None or meta['ended']:
            return None
        boundary = meta['completed']
        previous = db.execute('SELECT * FROM offers WHERE boundary=?', (boundary,)).fetchone()
        if previous is not None and previous['hook'] is not None:
            hid = previous['hook'] if previous['outcome'] is None else None
            token = previous['id']
        else:
            # A successful offer in the current four-Spotlight interval serves
            # that interval, regardless of trigger. Missed intervals coalesce.
            if trigger == 'periodic':
                last = db.execute('SELECT max(boundary) FROM offers WHERE hook IS NOT NULL').fetchone()[0]
                if boundary // 4 <= (last or 0) // 4:
                    return None
            # A pending earlier offer must be settled/deferred, not silently rerolled.
            if db.execute("SELECT 1 FROM hooks WHERE status='offered'").fetchone():
                return None
            candidates = db.execute("""SELECT h.* FROM hooks h JOIN eligible e
                ON e.actor=h.actor AND e.seed=h.seed WHERE h.status IN ('reserve','deferred')
                AND (? IS NULL OR h.actor=?)""", (actor, actor)).fetchall()
            selected = min(candidates, key=lambda h: (h['status'] != 'deferred',
                _digest(meta['seed'], boundary, h['id']), h['id']), default=None)
            # Empty/focused misses are not deliveries. Repair old null slots
            # in place without changing any non-null receipt or schema.
            if selected is None:
                return None
            hid = selected['id']
            token = _digest(meta['session'], 'offer', boundary)[:32]
            if previous is None:
                db.execute('INSERT INTO offers(boundary,id,hook,trigger) VALUES (?,?,?,?)',
                           (boundary, token, hid, trigger))
            else:
                token = previous['id']
                db.execute('UPDATE offers SET hook=?,trigger=? WHERE boundary=?',
                           (hid, trigger, boundary))
            db.execute("UPDATE hooks SET status='offered' WHERE id=?", (hid,))
        row = db.execute("""SELECT h.id,h.actor,s.text,s.scope FROM hooks h JOIN seeds s ON s.id=h.seed
            JOIN eligible e ON e.actor=h.actor AND e.seed=h.seed WHERE h.id=? AND h.status='offered'
            AND (? IS NULL OR h.actor=?)""", (hid, actor, actor)).fetchone()
        return {'offer_id': token, 'actor': row['actor'], 'event': row['text'], 'scope': row['scope']} if row else None


def settle(path, session, revision, offer_id, outcome, basis, *, _db=None):
    """Host only: acknowledge realization (committed receipt), defer or reject."""
    _string(revision, 'revision')
    if outcome not in ('realized', 'deferred', 'retired'):
        raise ValueError('invalid offer outcome')
    _string(basis, 'evidence or reason')
    with _transaction(path, _db) as db:
        meta = _meta(db, session, revision)
        receipt = db.execute('SELECT * FROM offers WHERE id=?', (offer_id,)).fetchone()
        if receipt is None or receipt['hook'] is None:
            raise ValueError('unknown offer')
        row = db.execute('SELECT * FROM hooks WHERE id=?', (receipt['hook'],)).fetchone()
        if receipt['outcome'] == outcome and receipt['basis'] == basis:
            return _refill(db, meta)
        if row['status'] != 'offered' or receipt['outcome'] is not None:
            raise ValueError('offer already settled or no longer eligible')
        db.execute('UPDATE hooks SET status=?,evidence=? WHERE id=?', (outcome, basis, row['id']))
        db.execute('UPDATE offers SET outcome=?,basis=? WHERE boundary=?', (outcome, basis, receipt['boundary']))
        return _refill(db, meta)


def resolve(path, session, revision, offer_id, evidence, *, _db=None):
    """Host only: retire a realized thread after an actual committed resolution."""
    _string(revision, 'revision')
    _string(evidence, 'resolution evidence')
    with _transaction(path, _db) as db:
        meta = _meta(db, session, revision)
        row = db.execute("""SELECT h.* FROM hooks h JOIN offers o ON o.hook=h.id
            WHERE o.id=? AND o.outcome='realized'""", (offer_id,)).fetchone()
        if row is None or row['status'] not in ('realized', 'resolved'):
            raise ValueError('hook is not realized')
        if row['status'] == 'resolved' and row['evidence'] != evidence:
            raise ValueError('conflicting resolution')
        db.execute("UPDATE hooks SET status='resolved',evidence=? WHERE id=?", (evidence, row['id']))
        return _refill(db, meta)

"""Trusted facilitator boundary for the opt-in Prime Deck pilot.

Caller serializes native checkpoint and private sidecar operations (as with
dramatic_control). No GM-facing registration, automatic draw cadence, or new
mechanical authority. A changed source inventory blocks delivery until a
reviewed reconciliation is available; opening drives are not a live ledger.
"""
import json
import os
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path

from age_runtime.mythos import (dramatic_control as native, prime_bindings,
                                prime_composition as comp, prime_decks as decks,
                                prime_library as lib, prime_pilot as pilot,
                                prime_sarnalen as seal, prime_profiles as generic)

SCENARIO = "scenario"


def _profile(state):
    profiles={pilot.PROFILE:pilot,seal.PROFILE:seal}
    # Preserve historical pilot bindings; other verified scenarios use actual sources.
    return profiles.get(state["scenario"], generic)


def _actors(state):
    profile = _profile(state)
    return generic.actors(state) if profile is generic else profile.ACTORS


def _active_actors(state,rules):
    # Structured nonlegacy rosters and Seal do not depend on the Fear dramatic pool.
    extra=set(_actors(state))-{"pc"} if _profile(state) is not pilot else set()
    return native._active_actors(state,rules,{},reviewed_major=extra)


def _sources(state, rules):
    profile=_profile(state)
    if profile is generic:
        return generic.sources(state,rules)
    if profile is seal:
        return seal.source_instances(state,rules)
    # Preserve existing Second Whistle raw source pins exactly.
    return {actor: prime_bindings.instances(state, rules, actor)
            for actor in pilot.ACTORS}


def _source_pin(state, rules):
    return lib.digest(_sources(state, rules))


def _binding(db):
    row = db.execute("SELECT * FROM native_prime_binding").fetchone()
    if row is None:
        raise ValueError("native Prime binding missing")
    return row


def _verified(checkpoint, sidecar, *, exact=True):
    state, rules, revision = native._snapshot(checkpoint)
    session = native._identity(checkpoint, state)
    with decks._tx(sidecar) as db:
        meta = decks._meta(db, session)
        row = _binding(db)
        if (row["scenario"] != state["scenario"] or
                (exact and row["revision"] != revision)):
            raise ValueError("native Prime checkpoint revision mismatch; synchronize first")
        h, _, e, _ = native._prefix(state)
        if (h < row["history_length"] or e < row["edit_length"]
                or native.mythos.digest(state["history"][:row["history_length"]]) != row["history_digest"]
                or native.mythos.digest(native._edits(state)[:row["edit_length"]]) != row["edit_digest"]):
            raise ValueError("native Prime history diverged; restore matching pair")
        return state, rules, revision, session, dict(row), meta["pin"]


def provision(checkpoint, sidecar, library_path, pin, *, allow_mid_session=False):
    """Compose every reviewed full deck before publishing a session database."""
    state, rules, revision = native._snapshot(checkpoint)
    profile=_profile(state)
    if profile is generic:
        if (state["ending"] or (state.get("pending_morale") or state.get("pending_inspiration"))
                or state["pacing"]["current"] is not None
                or (state["history"] and not allow_mid_session)):
            raise ValueError("quiescent opening or explicit mid-session Prime admission required")
        manifest = generic.manifest(state, rules, revision)
    else:
        manifest = seal.host_opening(checkpoint) if profile is seal else pilot.opening(checkpoint)
    if manifest["revision"] != revision:
        raise ValueError("native checkpoint changed during admission")
    session = native._identity(checkpoint, state)
    records = list(lib.read(library_path, pin).values())
    prepared = {}
    for actor, entry in manifest["actors"].items():
        prepared[actor] = ("semantic", comp.semantic(
            records, entry["instances"], seed=state["seed"], owner=actor))
    prepared[SCENARIO] = ("dramatic", comp.dramatic(
        records, manifest["scenario"], seed=state["seed"], owner=SCENARIO))
    sidecar = Path(sidecar)
    # A staging DB in the same filesystem avoids a partially admitted session.
    with tempfile.TemporaryDirectory(dir=sidecar.parent) as root:
        staged = Path(root)/"session.sqlite"
        decks.create(staged, session, state["seed"], library_path, pin)
        for owner, (kind, cards) in prepared.items():
            decks.install(staged, session, owner, kind, cards, library_path, revision=revision)
        with decks._tx(staged) as db:
            db.execute("""CREATE TABLE native_prime_binding (
                scenario TEXT NOT NULL, revision TEXT NOT NULL, source_pin TEXT NOT NULL,
                history_length INTEGER NOT NULL, history_digest TEXT NOT NULL,
                edit_length INTEGER NOT NULL, edit_digest TEXT NOT NULL)""")
            from age_runtime.mythos import prime_exchange
            prime_exchange.initialize(db)
            from age_runtime.mythos import prime_reconciliation
            prime_reconciliation.initialize(db, state, rules, revision,
                basis="Verified mid-session admission" if state["history"] else "Verified opening")
            db.execute("INSERT INTO native_prime_binding VALUES (?,?,?,?,?,?,?)",
                       (state["scenario"],revision,_source_pin(state,rules),*native._prefix(state)))
        if native.mythos.digest(native.mythos.read(checkpoint)) != revision:
            raise ValueError("native checkpoint changed during admission")
        os.link(staged,sidecar)  # exclusive publish; never overwrite an existing session
    return {"revision":revision,"deck_sizes":{k:len(v[1]) for k,v in prepared.items()}}


def _pending(db):
    return (db.execute("SELECT 1 FROM receipts WHERE status='pending'").fetchone()
            or db.execute("SELECT 1 FROM prime_exchanges WHERE status='pending'").fetchone())


def synchronize(checkpoint, sidecar):
    """Advance the binding along verified native history, without resetting decks."""
    state,rules,revision,session,row,_ = _verified(checkpoint,sidecar,exact=False)
    if _source_pin(state,rules) != row["source_pin"]:
        raise ValueError("actual sources changed; reviewed reconciliation required")
    with decks._tx(sidecar) as db:
        decks._meta(db,session)
        if _binding(db)["revision"] != row["revision"]:
            raise ValueError("concurrent native binding update")
        if _pending(db):
            raise ValueError("settle pending Prime delivery before advancing checkpoint")
        db.execute("""UPDATE native_prime_binding SET revision=?,history_length=?,
                       history_digest=?,edit_length=?,edit_digest=?""",
                   (revision,*native._prefix(state)))
    return revision


def reserve(checkpoint, sidecar, owner, exchange):
    """Host-only. One stable exchange address per owner, native revision bound."""
    state,rules,revision,session,row,_ = _verified(checkpoint,sidecar)
    if state["ending"] or (state.get("pending_morale") or state.get("pending_inspiration")):
        raise ValueError("native narrative unavailable")
    if owner not in (*_actors(state), SCENARIO):
        raise ValueError("unknown pilot owner")
    if owner not in _active_actors(state,rules) and owner != SCENARIO:
        raise ValueError("inactive pilot owner")
    return decks.reserve(sidecar,session,owner,exchange,revision)


def settle(checkpoint,sidecar,receipt,*,status="delivered"):
    _,_,revision,session,_,_ = _verified(checkpoint,sidecar)
    if receipt["revision"] != revision:
        raise ValueError("stale native delivery")
    return decks.settle(sidecar,session,receipt["owner"],receipt["request"],revision,status=status)


def _copy_db(source,destination):
    destination = Path(destination)
    destination.touch(mode=0o600,exist_ok=False)
    try:
        with closing(sqlite3.connect(Path(source).resolve().as_uri()+"?mode=ro",uri=True)) as src:
            with closing(sqlite3.connect(destination)) as dst:
                src.backup(dst)
                if dst.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                    raise ValueError("private Prime backup integrity failure")
    except BaseException:
        destination.unlink(missing_ok=True)
        raise


def backup(checkpoint, sidecar, directory):
    """Create a paired, pinned backup at a quiescent boundary; no pending send."""
    _,_,revision,session,_,pin = _verified(checkpoint,sidecar)
    directory = Path(directory)
    directory.mkdir(mode=0o700,exist_ok=False)
    try:
        with decks._tx(sidecar) as db:
            decks._meta(db,session)
            if _pending(db):
                raise ValueError("pending delivery cannot be branched")
        checkpoint_copy = directory/"checkpoint.json"
        checkpoint_copy.write_bytes(Path(checkpoint).read_bytes())
        checkpoint_copy.chmod(0o600)
        if native.mythos.digest(native.mythos.read(checkpoint_copy)) != revision:
            raise ValueError("checkpoint changed during backup")
        _copy_db(sidecar,directory/"primes.sqlite")
        with decks._tx(directory/"primes.sqlite") as db:
            decks._meta(db,session)
            if _binding(db)["revision"] != revision:
                raise ValueError("sidecar changed during backup")
        manifest = {"session":session,"revision":revision,"library_pin":pin}
        (directory/"manifest.json").write_text(lib.canonical(manifest),encoding="utf-8")
        (directory/"manifest.json").chmod(0o600)
        return manifest
    except BaseException:
        for name in ("checkpoint.json","primes.sqlite","manifest.json"):
            (directory/name).unlink(missing_ok=True)
        directory.rmdir()
        raise


def fork(directory, checkpoint, sidecar, library_path):
    """Restore into fresh paths, preserving history but rebinding future draws.

    Original paths may be reused if absent; another path intentionally forks
    the shuffle domain. Never overwrite existing checkpoints or sidecars.
    """
    directory,checkpoint,sidecar = map(Path,(directory,checkpoint,sidecar))
    manifest = json.loads((directory/"manifest.json").read_text(encoding="utf-8"))
    lib.read(library_path,manifest["library_pin"])
    state,_,revision = native._snapshot(directory/"checkpoint.json")
    if revision != manifest["revision"]:
        raise ValueError("backup checkpoint mismatch")
    if checkpoint.resolve() == sidecar.resolve() or checkpoint.exists() or sidecar.exists():
        raise ValueError("fresh fork paths required")
    checkpoint.touch(mode=0o600,exist_ok=False)
    made_sidecar = False
    try:
        checkpoint.write_bytes((directory/"checkpoint.json").read_bytes())
        _copy_db(directory/"primes.sqlite",sidecar)
        made_sidecar = True
        with decks._tx(sidecar) as db:
            meta = decks._meta(db,manifest["session"])
            row = _binding(db)
            if (meta["pin"] != manifest["library_pin"] or row["revision"] != revision
                    or _pending(db)):
                raise ValueError("backup sidecar mismatch")
            db.execute("UPDATE meta SET session=?",(native._identity(checkpoint,state),))
        _verified(checkpoint,sidecar)
        return revision
    except BaseException:
        checkpoint.unlink(missing_ok=True)
        if made_sidecar:
            sidecar.unlink(missing_ok=True)
        raise

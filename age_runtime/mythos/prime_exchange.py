"""Opt-in composed deck delivery through the existing creative exchange.

Trusted facilitator chooses a meaningful native boundary and present actors.
Four-Spotlight cadence and one dramatic slot per completed boundary mirror
the existing dramatic_hooks policy. No legacy reserve is used concurrently.
No new world facts, source assignments or inference sandbox.
"""
import copy
import json

from age_runtime.mythos import (creative_exchange as creative, dramatic_control as native,
    dramatic_hooks, establishment, mythos, prime_decks as decks, prime_host as host,
    prime_library as lib)

TREATMENTS = ("control", "character", "dramatic", "combined")
DIRECTION = ("Transform these selected character utterances into stimuli for extraordinary Adventure predicaments, not required dialogue, "
             "new knowledge or automatic modifiers. Offer the Pivoton opportunities, never choose for the player. "
             "Preserve actor knowledge and resolve actual consequences under DXD.")


def initialize(db):
    db.execute("""CREATE TABLE prime_exchanges (
        exchange TEXT PRIMARY KEY, revision TEXT NOT NULL UNIQUE,
        address TEXT NOT NULL, prompt_digest TEXT NOT NULL, owners TEXT NOT NULL,
        boundary INTEGER UNIQUE, fact_cursor INTEGER NOT NULL, status TEXT NOT NULL CHECK(status IN ('pending','delivered','abandoned')))""")


def _packet(messages, preface, selections):
    result = copy.deepcopy(messages)
    associations = [p for p in selections if "actor" in p]
    event = next((p["event"] for p in selections if "event" in p), None)
    parts = [preface] if preface else []
    if associations:
        parts.extend([DIRECTION, "Selected character associations (data):\n"+lib.canonical(associations)])
    if event is not None:
        parts.extend([creative.EVENT_DIRECTION, "Selected dramatic opportunity (data):\n"+event])
    if parts:
        index = next((i for i,m in enumerate(result) if m["role"]!="system"),len(result))
        result.insert(index,{"role":"system","content":"\n\n".join(parts)})
    return result


def prepare(checkpoint, sidecar, messages, *, exchange, participants=(), treatment="combined",
            trigger="periodic", policy="ordinary"):
    """Atomic reservation and exact packet digest; returns private host record."""
    if (not lib.nonblank(exchange) or treatment not in TREATMENTS or trigger not in dramatic_hooks.TRIGGERS
            or policy not in creative.POLICIES or not isinstance(participants,(list,tuple))
            or any(not isinstance(a,str) for a in participants)
            or len(set(participants))!=len(participants)
            or (participants and "pc" not in participants)
            or not isinstance(messages,list) or not messages
            or any(not isinstance(m,dict) or not isinstance(m.get("role"),str) for m in messages)):
        raise ValueError("invalid host Prime exchange")
    baseline=copy.deepcopy(messages)
    lib.canonical(baseline)
    state,rules,revision,session,binding,_=host._verified(checkpoint,sidecar)
    if state["ending"] or (state.get("pending_morale") or state.get("pending_inspiration")):
        raise ValueError("native narrative unavailable")
    if any(a not in host._actors(state) for a in participants):
        raise ValueError("unknown reviewed Prime participant")
    active=host._active_actors(state,rules)
    if any(a not in active or (a!="pc" and not establishment.present_npc(state,rules,a,mythos.npc_available))
           for a in participants):
        raise ValueError("interaction requires present available actors")
    base=creative._prepare_verified(checkpoint,state,revision,policy,None,"periodic",None)["preface"]
    address=lib.canonical([treatment,trigger,policy,sorted(participants),lib.digest(baseline)])
    completed=sum(s["status"]=="completed" for s in state["pacing"]["spotlights"])
    with decks._tx(sidecar) as db:
        decks._meta(db,session)
        if host._binding(db)["revision"]!=revision:
            raise ValueError("native revision changed")
        previous=db.execute("SELECT * FROM prime_exchanges WHERE exchange=?",(exchange,)).fetchone()
        if previous:
            if previous["revision"]!=revision or previous["address"]!=address:
                raise ValueError("Prime exchange retry address changed")
            if previous["status"]!="pending":
                raise ValueError("Prime exchange already settled")
            owners=json.loads(previous["owners"])
            boundary=previous["boundary"]
        else:
            if host._pending(db):
                raise ValueError("pending Prime exchange requires disposition")
            if db.execute("SELECT 1 FROM prime_exchanges WHERE revision=?",(revision,)).fetchone():
                raise ValueError("native exchange already used; advance actual play")
            owners=sorted(participants) if treatment in ("character","combined") else []
            boundary=None
            if treatment in ("dramatic","combined"):
                last=db.execute("SELECT max(boundary) FROM prime_exchanges").fetchone()[0]
                if (not db.execute("SELECT 1 FROM prime_exchanges WHERE boundary=?",(completed,)).fetchone()
                        and (trigger!="periodic" or completed//4>(last or 0)//4)):
                    owners.append(host.SCENARIO)
                    boundary=completed
        receipts=[decks.reserve(sidecar,session,owner,exchange,revision,_db=db) for owner in owners]
        projections=[]
        for receipt in receipts:
            owner=receipt["owner"]
            text=decks.project(receipt)["text"]
            if owner==host.SCENARIO:
                projections.append({"event":text})
            else:
                bindings=json.loads(db.execute("SELECT bindings FROM cards WHERE owner=? AND id=?",
                                                (owner,receipt["card"])).fetchone()[0])
                association={"actor":owner,"text":text}
                if "demeanor:pc" in bindings:
                    association["toward"]="pc"
                projections.append(association)
        packet=_packet(baseline,base,projections)
        pin=lib.digest(packet)
        if previous:
            if previous["prompt_digest"]!=pin:
                raise ValueError("Prime exchange packet changed")
        else:
            db.execute("INSERT INTO prime_exchanges VALUES (?,?,?,?,?,?,?,'pending')",
                       (exchange,revision,address,pin,lib.canonical(owners),boundary,len(native._facts(state))))
        return {"exchange":exchange,"revision":revision,"packet":packet,
                "prompt_digest":pin,"receipts":receipts}


def settle(checkpoint,sidecar,exchange,*,status="delivered"):
    if status not in ("delivered","abandoned"):
        raise ValueError("invalid exchange disposition")
    _,_,revision,session,_,_=host._verified(checkpoint,sidecar)
    with decks._tx(sidecar) as db:
        decks._meta(db,session)
        row=db.execute("SELECT * FROM prime_exchanges WHERE exchange=?",(exchange,)).fetchone()
        if row is None or row["revision"]!=revision:
            raise ValueError("unknown or stale Prime exchange")
        if row["status"]==status:
            return
        if row["status"]!="pending":
            raise ValueError("conflicting exchange disposition")
        for owner in json.loads(row["owners"]):
            decks.settle(sidecar,session,owner,exchange,revision,status=status,_db=db)
        db.execute("UPDATE prime_exchanges SET status=? WHERE exchange=?",(status,exchange))


def dispatch(checkpoint,sidecar,messages,send,**kwargs):
    """Transport callback receives only packet. Exceptions retain exact pending draw.

    Caller must persist accepted response before applying native operations.
    This does not guarantee exactly-once external inference.
    """
    if not callable(send):
        raise ValueError("GM transport required")
    receipt=prepare(checkpoint,sidecar,messages,**kwargs)
    response=send(copy.deepcopy(receipt["packet"]))
    settle(checkpoint,sidecar,receipt["exchange"])
    return {"response":response,"prompt_digest":receipt["prompt_digest"],
            "prime_exchange":receipt["exchange"],"prime_receipts":receipt["receipts"]}

"""Discover bundled campaigns; route Mythos trials without changing strategic play.py."""
import argparse
import json
from pathlib import Path
import age_runtime.mythos.mythos as mythos
from age_runtime.mythos import player_recap, narrative_memory
from age_runtime.core.scenario_profile import profile
from age_runtime.core import opportunity_latitude as latitude

ROOT = Path(__file__).resolve().parents[2]

def catalog():
    result = []
    for path in sorted((ROOT / "campaigns").glob("*/campaign.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("framework") == "mythos":
            entries = [entry for entry in data["scenarios"] if not entry.get("retired")]
        else:
            entries = [dict(s, status="existing") for g in data["groups"] for s in g["scenarios"]]
        result.append({"id": data["id"], "title": data["title"],
                       "framework": data.get("framework", "strategic"),
                       "scenarios": [{k: s[k] for k in ("id", "title", "status")} for s in entries]})
    return result

def resource_arguments(parser):
    parser.add_argument("--favor", type=int)
    parser.add_argument("--drama", type=int)
    parser.add_argument("--leverage", help="Explicitly selected earned leverage ID")


def resource_request(args, request=None):
    dice = {k: getattr(args, k) for k in ("favor", "drama") if getattr(args, k) is not None}
    if not dice and args.leverage is None:
        return request
    result = dict(request or {"action": args.action})
    if dice:
        result["dice"] = dice
    if args.leverage is not None:
        result["leverage"] = args.leverage
    return result


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    describe = sub.add_parser("describe")
    describe.add_argument("campaign")
    describe.add_argument("scenario")
    start = sub.add_parser("start")
    start.add_argument("scenario")
    start.add_argument("session", type=Path)
    start.add_argument("--seed", type=int, required=True)
    start.add_argument("--opportunity-latitude", choices=latitude.LEVELS)
    for cmd in ("inspect", "recap", "act"):
        q = sub.add_parser(cmd)
        q.add_argument("session", type=Path)
        if cmd == "act":
            q.add_argument("action")
            q.add_argument("--revision", required=True)
            q.add_argument("--hook", help="Explicitly accepted voluntary Character Emphasis offer ID")
            resource_arguments(q)
    recall = sub.add_parser("recall")
    recall.add_argument("session", type=Path)
    recall.add_argument("query")
    recall.add_argument("--limit", type=int, default=12)
    recall.add_argument("--offset", type=int, default=0)
    for command in ("memory-book", "gm-memory"):
        book = sub.add_parser(command)
        book.add_argument("session", type=Path)
        book.add_argument("--actor")
        book.add_argument("--location")
        book.add_argument("--kind")
        book.add_argument("--query")
        book.add_argument("--limit", type=int, default=20)
        if command == "gm-memory":
            book.add_argument("--proposition")
            book.add_argument("--thread")
    gm = sub.add_parser("gm")
    gm.add_argument("session", type=Path)
    gm.add_argument("--compact", action="store_true")
    dramatic = sub.add_parser("dramatic-hook", help="Opt-in selected private GM provocation")
    dramatic.add_argument("session", type=Path)
    dramatic.add_argument("sidecar", type=Path)
    dramatic.add_argument("--trigger", choices=("periodic", "predicament-resolved",
                          "actor-relevant", "transition", "request"), default="periodic")
    dramatic.add_argument("--actor")
    prime = sub.add_parser("semantic-prime", help="Host: selected-only associations for one bound GM interaction")
    prime.add_argument("session", type=Path)
    prime.add_argument("private_request", type=Path)
    completion = sub.add_parser("pacing-status", help="Ask whether the Adventure is done")
    completion.add_argument("session", type=Path)
    completion.add_argument("database", type=Path)
    creative = sub.add_parser("creative-exchange", help="Facilitator: prepare one private creative contribution")
    creative.add_argument("session", type=Path)
    creative.add_argument("--policy", choices=("ordinary", "audacity", "generate-before-fit", "combined"),
                          default="ordinary")
    creative.add_argument("--hook-sidecar", type=Path)
    creative.add_argument("--trigger", choices=("periodic", "predicament-resolved",
                          "actor-relevant", "transition", "request"), default="periodic")
    creative.add_argument("--actor")
    propose = sub.add_parser("propose")
    propose.add_argument("session", type=Path)
    propose.add_argument("action")
    propose.add_argument("approach")
    propose.add_argument("--intent", required=True)
    propose.add_argument("--revision", required=True)
    propose.add_argument("--nomination", type=Path)
    propose.add_argument("--hook", help="Explicitly accepted voluntary Character Emphasis offer ID")
    resource_arguments(propose)
    commit = sub.add_parser("commit")
    commit.add_argument("session", type=Path)
    commit.add_argument("action")
    commit.add_argument("context")
    commit.add_argument("--vignette", required=True)
    commit.add_argument("--revision", required=True)
    commit.add_argument("--approach")
    commit.add_argument("--intent")
    commit.add_argument("--nomination", type=Path)
    resource_arguments(commit)
    control = sub.add_parser("narrative")
    control.add_argument("session", type=Path)
    control.add_argument("kind", choices=("scene", "open", "complete", "abandon"))
    control.add_argument("id")
    control.add_argument("--label")
    control.add_argument("--revision", required=True)
    native = sub.add_parser("narrative-request", help="Submit a native narrative control JSON request")
    native.add_argument("session", type=Path)
    native.add_argument("request", type=Path)
    native.add_argument("--revision", required=True)
    dialogue = sub.add_parser("dialogue")
    dialogue.add_argument("session", type=Path)
    dialogue.add_argument("request", type=Path)
    dialogue.add_argument("--revision", required=True)
    establish = sub.add_parser("establish")
    establish.add_argument("session", type=Path)
    establish.add_argument("request", type=Path)
    establish.add_argument("--revision", required=True)
    skip = sub.add_parser("time-skip", help="GM: compose bounded existing temporal activities")
    skip.add_argument("session", type=Path)
    skip.add_argument("--mode", choices=("waiting", "sleep", "incapacitated"), required=True)
    skip.add_argument("--minutes", type=int, required=True)
    skip.add_argument("--accepted-wait", action="store_true", help="Player explicitly accepted the waiting interval")
    skip.add_argument("--revision", required=True)
    routine = sub.add_parser("routine-living", help="GM: compress an accepted routine itinerary")
    routine.add_argument("session", type=Path)
    routine.add_argument("request", type=Path)
    routine.add_argument("--revision", required=True)
    memory = sub.add_parser("memory")
    memory.add_argument("session", type=Path)
    memory.add_argument("event")
    memory.add_argument("--text", required=True)
    memory.add_argument("--revision", required=True)
    args = p.parse_args()
    if args.command == "list":
        result = catalog()
    elif args.command == "describe":
        result = profile(args.campaign, args.scenario)
    elif args.command == "start":
        result = mythos.start(args.scenario, args.session, args.seed, args.opportunity_latitude)
    elif args.command == "inspect":
        result = mythos.inspect(args.session)
    elif args.command == "recap":
        result = player_recap.recap(mythos.inspect(args.session))
    elif args.command == "recall":
        result = player_recap.recall(mythos.inspect(args.session, full_history=True), args.query,
                                     limit=args.limit, offset=args.offset)
    elif args.command in ("memory-book", "gm-memory"):
        result = narrative_memory.inspect_checkpoint(
            args.session, scope="player" if args.command == "memory-book" else "gm",
            actor=args.actor, location=args.location, kind=args.kind,
            query=args.query, limit=args.limit,
            proposition=getattr(args, 'proposition', None),
            thread=getattr(args, 'thread', None))
    elif args.command == "gm":
        result = mythos.inspect_gm(args.session, compact=args.compact)
    elif args.command == "creative-exchange":
        from age_runtime.mythos import creative_exchange
        import sqlite3
        try:
            result = creative_exchange.prepare(args.session, policy=args.policy,
                sidecar=args.hook_sidecar, trigger=args.trigger, actor=args.actor)
        except (ValueError, OSError, sqlite3.Error, KeyError, TypeError):
            p.error("creative contribution unavailable; facilitator review required")
    elif args.command == "semantic-prime":
        from age_runtime.mythos import interaction_primes
        try:
            request = json.loads(args.private_request.read_text(encoding="utf-8"))
            required = {"revision", "seed", "exchange", "participants", "reviewed"}
            if not isinstance(request, dict) or not required <= set(request) or set(request) - required - {"mode"}:
                raise ValueError("invalid private interaction request")
            revision = request.pop("revision")
            bound = interaction_primes.InteractionPrimes(args.session, **request)
            if bound.receipt()["revision"] != revision:
                raise ValueError("stale private interaction request")
            result = bound.request()
        except (ValueError, OSError, KeyError, TypeError):
            p.error("semantic prime unavailable; facilitator review required")
    elif args.command == "pacing-status":
        from age_runtime.mythos import private_pacing
        import sqlite3
        try:
            result = private_pacing.completion_status(args.session, args.database)
        except (ValueError, OSError, sqlite3.Error, KeyError, TypeError):
            p.error("completion status unavailable; facilitator review required")
    elif args.command == "dramatic-hook":
        from age_runtime.mythos import dramatic_control
        import sqlite3
        try:
            result = dramatic_control.gm_offer(args.session, args.sidecar, args.trigger, actor=args.actor)
        except (ValueError, OSError, sqlite3.Error, KeyError, TypeError):
            # Do not return private control-plane errors or data in the GM tool.
            p.error("dramatic hook unavailable; facilitator review required")
    elif args.command == "propose":
        request = {"action": args.action, "approach": args.approach, "intent": args.intent}
        if args.nomination is not None:
            request["nomination"] = json.loads(args.nomination.read_text(encoding="utf-8"))
        if args.hook is not None:
            request["hook"] = args.hook
        result = mythos.act(args.session, args.action, args.revision, resource_request(args, request))
    elif args.command == "commit":
        if bool(args.approach) != bool(args.intent):
            p.error("--approach and --intent must be supplied together")
        proposal = {"action": args.action, "approach": args.approach, "intent": args.intent} if args.approach else None
        if args.nomination is not None:
            if proposal is None:
                p.error("--nomination requires an approach and intent")
            proposal["nomination"] = json.loads(args.nomination.read_text(encoding="utf-8"))
        result = mythos.act(args.session, args.action, args.revision, resource_request(args, proposal),
                            {"context": args.context, "level": 1, "vignette": args.vignette})
    elif args.command == "time-skip":
        result = mythos.time_skip(args.session, {"mode": args.mode, "minutes": args.minutes,
                                                "accepted_wait": args.accepted_wait}, args.revision)
    elif args.command == "routine-living":
        result = mythos.routine_living(args.session, json.loads(args.request.read_text(encoding="utf-8")), args.revision)
    elif args.command == "establish":
        result = mythos.establish(args.session, json.loads(args.request.read_text(encoding="utf-8")), args.revision)
    elif args.command == "dialogue":
        result = mythos.dialogue(args.session, json.loads(args.request.read_text(encoding="utf-8")), args.revision)
    elif args.command == "memory":
        result = mythos.enrich_memory(args.session, args.event, args.text, args.revision)
    elif args.command == "narrative-request":
        result = mythos.narrative(args.session, json.loads(args.request.read_text(encoding="utf-8")), args.revision)
    elif args.command == "narrative":
        request = {"kind": args.kind, "id": args.id}
        if args.label is not None:
            request["label"] = args.label
        result = mythos.narrative(args.session, request, args.revision)
    else:
        request = {"action": args.action, "hook": args.hook} if args.hook is not None else None
        result = mythos.act(args.session, args.action, args.revision, resource_request(args, request))
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()

"""Private improvisational commitments, folded from the existing replay history.

A stimulus is not a fact. A commitment is not a mechanical effect or disclosure.
"""
import copy
import hashlib
import json
import re

from age_runtime.mythos import epistemic

TABLES = {
    "event": ("interruption", "unexpected arrival", "catastrophic deprivation", "spectacular accident", "unseasonable recurrence", "delayed consequence"),
    "encounter": ("reluctant witness", "independent competitor", "intermediary", "defector", "mistaken identity", "uninvolved bystander"),
    "discovery": ("impossible historical record", "grotesque living residue", "artifact of extraordinary provenance", "shattering disconfirmation", "astonishing specimen", "reality-defying measurement"),
    "complication": ("devastating contradiction", "catastrophic loss of custody", "perilous passage", "extraordinary convergence", "treacherous divided loyalty", "disastrous mistaken inference"),
    "phenomenon": ("asymmetry", "delayed response", "environmental dependence", "threshold", "recurrence", "absence under otherwise similar conditions"),
    "revelation": ("shared provenance", "distinct causes", "mistaken causation", "unexpected purpose", "shocking underlying cause", "terrifying previously overlooked limitation"),
    "consequence": ("institutional interest", "commercial exploitation", "ecological adaptation", "unintended benefit", "resource exhaustion", "change of allegiance"),
}
DRAMATIC_TABLES = {
    "transformation": ("reversal", "recognition", "vindication", "irony", "convergence", "revelation"),
    "relationship": ("divided loyalty", "sacrifice", "separation", "redemption", "temptation", "reconciliation"),
    "counterpoint": ("exhilarating triumph", "extraordinary alliance", "mind-expanding discovery", "life-changing realization", "legendary accomplishment", "unexpected salvation"),
}
LIMIT = 128


def records(state):
    return [{**copy.deepcopy(e["establish"]["mystery"]), "history_index": i}
            for i, e in enumerate(state["history"]) if isinstance(e, dict)
            and "mystery" in e.get("establish", {})]


def _text(value, maximum=400):
    if not isinstance(value, str) or not value.strip() or len(value) > maximum or any(ord(c) < 32 for c in value):
        raise ValueError("invalid mystery text")
    return value.strip()


def _id(value, prefix):
    if not isinstance(value, str) or not re.fullmatch(prefix + r":[a-z][a-z0-9_]{0,63}", value):
        raise ValueError("invalid mystery identity")


def _refs(values, allowed, maximum=12):
    if (not isinstance(values, list) or len(values) > maximum
            or any(not isinstance(v, str) or v not in allowed for v in values)
            or len(set(values)) != len(values)):
        raise ValueError("invalid mystery references")


def fold(state):
    threads, commitments, links, evidence, draws = {}, {}, [], [], []
    for item in records(state):
        op = item["operation"]
        if op == "create":
            threads[item["id"]] = item
        elif op == "commit":
            commitments[item["id"]] = item
        elif op == "link":
            links.append(item)
        elif op == "evidence":
            evidence.append(item)
        elif op in ("draw", "context_draw"):
            draws.append(item)
    return threads, commitments, links, evidence, draws


def _thread_ids(rules, threads):
    return set(rules.get("mystery_graph", {}).get("threads", {})) | set(threads)


def validate_request(state, rules, request):
    if not rules.get("mystery_improvisation") or state.get("ending"):
        raise ValueError("mystery improvisation unavailable")
    if not isinstance(request, dict) or not isinstance(request.get("operation"), str):
        raise ValueError("invalid mystery operation")
    if len(records(state)) >= LIMIT:
        raise ValueError("mystery continuity record limit")
    threads, commitments, links, evidence, draws = fold(state)
    ids = _thread_ids(rules, threads)
    op = request["operation"]
    fields = {
        "create": {"operation", "id", "question", "basis", "related"},
        "commit": {"operation", "id", "thread", "subject", "property", "conditions", "value", "basis", "prior", "evidence"},
        "link": {"operation", "from", "to", "basis"},
        "evidence": {"operation", "thread", "proposition", "basis"},
        "draw": {"operation", "thread", "category", "turn"},
        "context_draw": {"operation", "thread", "turn", "categories"},
        "review": {"operation", "thread", "status", "basis", "evidence", "commitments"},
        "opportunity": {"operation", "id", "thread", "target", "capability", "label", "basis", "evidence"},
        "discover": {"operation", "id", "thread", "commitment", "source", "target", "text", "basis"},
        "npc_discover": {"operation", "id", "thread", "commitment", "event", "text", "basis"},
    }
    if op not in fields or set(request) != fields[op]:
        raise ValueError("invalid mystery fields")
    if op == "create":
        _id(request["id"], "myst")
        if request["id"] in ids:
            raise ValueError("reuse mystery identity")
        _text(request["question"])
        _text(request["basis"])
        _refs(request["related"], ids)
    elif op == "commit":
        _id(request["id"], "law")
        _id(request["subject"], "phen")
        if request["id"] in commitments or not isinstance(request["thread"], str) or request["thread"] not in ids:
            raise ValueError("invalid commitment identity or thread")
        for key in ("property", "conditions", "value", "basis"):
            _text(request[key])
        _refs(request["prior"], set(commitments), LIMIT)
        _refs(request["evidence"], set(epistemic.registry(state, rules)))
        if any(not epistemic.sources(state, rules, "pc", pid) for pid in request["evidence"]):
            raise ValueError("commitment evidence must be earned; hidden explanations are private GM decisions, not observed facts")
        # Same phenomenon/property is immutable, even across threads.
        # Further detail must use a distinct property and cite prior commitments.
        prop = " ".join(request["property"].casefold().split())
        for old in commitments.values():
            if old["subject"] == request["subject"] and " ".join(old["property"].casefold().split()) == prop:
                raise ValueError("property already committed; retain original and add a distinct compatible refinement")
        prior_for_subject = {k for k, v in commitments.items() if v["subject"] == request["subject"]}
        if prior_for_subject and not prior_for_subject <= set(request["prior"]):
            raise ValueError("refinement must reference all prior subject commitments")
    elif op == "link":
        _refs([request["from"], request["to"]], ids)
        _text(request["basis"])
        pair = {request["from"], request["to"]}
        if any({v["from"], v["to"]} == pair for v in links):
            raise ValueError("mystery link already recorded")
    elif op == "evidence":
        _refs([request["thread"]], ids)
        _refs([request["proposition"]], set(epistemic.registry(state, rules)))
        if not epistemic.sources(state, rules, "pc", request["proposition"]):
            raise ValueError("evidence link requires earned PC access")
        _text(request["basis"])
        if any((e["thread"], e["proposition"]) == (request["thread"], request["proposition"]) for e in evidence):
            raise ValueError("evidence already linked")
    elif op == "opportunity":
        _id(request["id"], "opp")
        _refs([request["thread"]], ids)
        _text(request["label"], 100)
        _text(request["basis"])
        _refs(request["evidence"], thread_evidence(state, rules, request["thread"]))
        if not request["evidence"]:
            raise ValueError("follow-up requires acquired evidence")
        capability = request["capability"]
        if not isinstance(capability, str) or capability not in rules.get("local_proposals", {}):
            raise ValueError("unsupported follow-up capability")
        from age_runtime.mythos import establishment, proposals
        spec = rules["local_proposals"][capability]
        method = spec.get("discovery_method", capability)
        if method not in ("survey", "inspect_object") or not proposals.qualification_met(state, spec):
            raise ValueError("investigative method unavailable or qualification unmet")
        target = request["target"]
        if not isinstance(target, str):
            raise ValueError("invalid follow-up target")
        if method == "survey" and target != state["location"]:
            raise ValueError("survey must concern present location")
        if method == "inspect_object" and not proposals.object_available(establishment.local_entities(state).get(target), spec):
            raise ValueError("object must be locally available for examination")
        earlier = [e for e in records(state) if e["operation"] == "opportunity"]
        if any(e["id"] == request["id"] for e in earlier):
            raise ValueError("reuse opportunity identity")
        prior_evidence = {pid for e in earlier if e["target"] == target and e["capability"] == capability for pid in e["evidence"]}
        if not set(request["evidence"]) - prior_evidence:
            raise ValueError("follow-up requires fresh evidence for this target and method")
    elif op == "review":
        _refs([request["thread"]], ids)
        if request["status"] not in ("open", "dormant", "resolved", "abandoned"):
            raise ValueError("invalid mystery lifecycle status")
        _text(request["basis"])
        _refs(request["evidence"], thread_evidence(state, rules, request["thread"]), LIMIT + len(rules.get("propositions", {})))
        _refs(request["commitments"], {key for key, c in commitments.items() if c["thread"] == request["thread"]})
        current = lifecycle(state, rules, request["thread"])
        if set(request["evidence"]) != thread_evidence(state, rules, request["thread"]):
            raise ValueError("review must acknowledge all currently associated earned evidence")
        if current["status"] == request["status"] and not current["unreviewed_evidence"]:
            raise ValueError("mystery review has no new evidence or status change")
        if request["status"] == "resolved" and not request["evidence"]:
            raise ValueError("resolution requires acquired evidence")
        if current["status"] == "resolved" and request["status"] != "resolved" and (request["status"] != "open" or not set(request["evidence"]) - set(current["reviewed_evidence"])):
            raise ValueError("reopening a resolved mystery requires newly associated evidence")
    elif op == "npc_discover":
        _id(request["id"], "obs")
        registry = epistemic.registry(state, rules)
        if request["id"] in registry:
            raise ValueError("reuse existing proposition identity")
        _refs([request["thread"]], ids)
        _refs([request["commitment"]], set(commitments))
        if commitments[request["commitment"]]["thread"] != request["thread"]:
            raise ValueError("discovery requires commitment in selected thread")
        _text(request["text"])
        _text(request["basis"])
        if any(" ".join(spec["text"].casefold().split()) == " ".join(request["text"].casefold().split()) for spec in registry.values()):
            raise ValueError("reuse existing observation or proposition")
        event = next((e for e in state.get("timed_detail_events", []) if e["id"] == request["event"]), None)
        if not event or event.get("authority") != "npc_native_test" or event["status"] != "completed" or not event.get("objective") or not event.get("test", {}).get("result", {}).get("passed"):
            raise ValueError("NPC discovery requires successful completed objective-linked native Test")
        if any(e["operation"] == "npc_discover" and e["event"] == request["event"] for e in records(state)):
            raise ValueError("NPC investigation already interpreted")
    elif op == "discover":
        _id(request["id"], "obs")
        if request["id"] in epistemic.registry(state, rules):
            raise ValueError("reuse existing proposition identity")
        _refs([request["thread"]], ids)
        _refs([request["commitment"]], set(commitments))
        if commitments[request["commitment"]]["thread"] != request["thread"]:
            raise ValueError("discovery requires commitment in the selected thread")
        _text(request["text"])
        _text(request["basis"])
        if any(" ".join(spec["text"].casefold().split()) == " ".join(request["text"].casefold().split())
               for spec in epistemic.registry(state, rules).values()):
            raise ValueError("reuse existing observation or proposition")
        source = request["source"]
        local = state.get("local_records", [])
        if type(source) is not int or not 0 <= source < len(local):
            raise ValueError("discovery requires completed local investigation")
        record = local[source]
        method = record.get("discovery_method", record["kind"])
        if method == "inspect_object" and request.get("target") != record["target"]:
            raise ValueError("discovery target must match examined object")
        if method == "survey" and request.get("target") != record["target"]:
            raise ValueError("discovery target must match surveyed location")
        if (not record["passed"] or record["turn"] != state["turn"] or method not in ("inspect_object", "survey")
                or record.get("location", record["target"]) != state["location"]):
            raise ValueError("discovery requires successful current local examination or survey")
        if any(e["operation"] == "discover" and (e["id"] == request["id"] or e["source"] == source) for e in records(state)):
            raise ValueError("reuse prior discovery; investigation already interpreted")
    else:
        _refs([request["thread"]], ids)
        if op == "context_draw":
            if request["categories"] != suggested_categories(state, rules, request["thread"]):
                raise ValueError("context draw requires current suggested categories")
        elif not isinstance(request["category"], str) or request["category"] not in (TABLES.keys() | DRAMATIC_TABLES.keys()):
            raise ValueError("unknown stimulus category")
        if type(request["turn"]) is not int or request["turn"] != state["turn"]:
            raise ValueError("stimulus must use current turn")
        if any(d["turn"] == state["turn"] and d["thread"] == request["thread"] for d in draws):
            raise ValueError("one stimulus draw per thread per turn")


def thread_evidence(state, rules, thread):
    """Return earned propositions associated with this question, not its answer."""
    authored = rules.get("mystery_graph", {}).get("threads", {}).get(thread, {})
    registry = epistemic.registry(state, rules)
    ids = set(authored.get("evidence", []))
    for e in records(state):
        if e.get("thread") != thread:
            continue
        if e["operation"] == "evidence":
            ids.add(e["proposition"])
        elif e["operation"] in ("discover", "npc_discover"):
            ids.add(e["id"])
    return {pid for pid in ids if pid in registry and epistemic.sources(state, rules, "pc", pid)}


def lifecycle(state, rules, thread):
    history = [e for e in records(state) if e["operation"] == "review" and e["thread"] == thread]
    last = history[-1] if history else None
    known = thread_evidence(state, rules, thread)
    reviewed = set(last["evidence"]) if last else set()
    return {"status": last["status"] if last else "open",
            "latest_review": last,
            "reviewed_evidence": sorted(reviewed),
            "unreviewed_evidence": sorted(known - reviewed)}


def callback_candidates(state, rules, threads, links):
    """Private reminders, no automatic reopening, convergence or disclosure."""
    ids = _thread_ids(rules, threads)
    known = {tid: thread_evidence(state, rules, tid) for tid in ids}
    authored = rules.get("mystery_graph", {}).get("threads", {})
    pairs = set()
    for tid in ids:
        for other in authored.get(tid, {}).get("related", []) + threads.get(tid, {}).get("related", []):
            pairs.add(tuple(sorted((tid, other))))
    for link in links:
        pairs.add(tuple(sorted((link["from"], link["to"]))))
    result = []
    for tid in sorted(ids):
        row = lifecycle(state, rules, tid)
        if row["status"] not in ("dormant", "resolved", "abandoned"):
            continue
        if row["unreviewed_evidence"]:
            result.append({"thread": tid, "kind": "unreviewed_evidence",
                           "evidence": row["unreviewed_evidence"]})
        for pair in sorted(pairs):
            if tid not in pair:
                continue
            other = pair[1] if pair[0] == tid else pair[0]
            shared = known[tid] & known[other] & set(row["unreviewed_evidence"])
            if shared:
                result.append({"thread": tid, "kind": "shared_evidence", "related": other,
                               "evidence": sorted(shared)})
    return result


def suggested_categories(state, rules, thread):
    """Advisory weights from actual evidence and causal commitments.

    Every category remains possible; never infer a plot stage or a cause.
    """
    threads, commitments, links, evidence, _ = fold(state)
    authored = rules.get("mystery_graph", {}).get("threads", {}).get(thread, {})
    known = thread_evidence(state, rules, thread)
    categories = list(TABLES)
    if not known:
        categories += ["discovery", "encounter"]
    else:
        categories += ["complication", "revelation"]
    if any(c["thread"] == thread for c in commitments.values()):
        categories += ["phenomenon", "consequence"]
    live = state.get("narrative_events", {}).get("clocks", {})
    if any(live.get(cid, {}).get("resolved") for cid in authored.get("clocks", [])):
        categories += ["event", "consequence"]
    if any(thread in (e["from"], e["to"]) for e in links) or threads.get(thread, {}).get("related"):
        categories += ["revelation"]
    return categories


def stimulus(state, item):
    if item["operation"] == "context_draw":
        categories = item["categories"]
        key = json.dumps([state["seed"], state["scenario"], item["turn"], item["thread"], categories], separators=(",", ":"))
        category = categories[int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], "big") % len(categories)]
    else:
        category = item["category"]
    key = json.dumps([state["seed"], state["scenario"], item["turn"], item["thread"], category], separators=(",", ":"))
    table = (TABLES | DRAMATIC_TABLES)[category]
    index = int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], "big") % len(table)
    return {**item, "category": category, "idea": table[index]}


def observation_registry(state, rules):
    """Earned observations share the proposition interface, not a new ledger."""
    if not rules.get("mystery_improvisation"):
        return {}
    result = {}
    events = {e["id"]: e for e in state.get("timed_detail_events", [])}
    for e in records(state):
        if e["operation"] == "discover":
            result[e["id"]] = {"text": e["text"], "kind": "fact", "initial_knowers": [],
                               "observation_source": e["source"]}
        elif e["operation"] == "npc_discover":
            result[e["id"]] = {"text": e["text"], "kind": "fact",
                               "initial_knowers": [events[e["event"]]["npc"]],
                               "npc_observation_source": e["event"]}
    return result


def opportunities(state):
    return [e for e in records(state) if e["operation"] == "opportunity"]


def public_discoveries(state):
    return [{"id": e["id"], "text": e["text"]}
            for e in records(state) if e["operation"] == "discover"]


def projection(state, rules):
    if not rules.get("mystery_improvisation") or state.get("ending"):
        return None
    threads, commitments, links, evidence, draws = fold(state)
    registry = epistemic.registry(state, rules)
    return {
        "threads": list(threads.values()),
        "lifecycle": {tid: lifecycle(state, rules, tid) for tid in sorted(_thread_ids(rules, threads))},
        "callback_candidates": callback_candidates(state, rules, threads, links),
        "opportunities": opportunities(state),
        "commitments": list(commitments.values()),
        "links": links,
        "evidence": [{**e, "kind": registry[e["proposition"]]["kind"],
                      "access": epistemic.sources(state, rules, "pc", e["proposition"])} for e in evidence],
        "discoveries": [e for e in records(state) if e["operation"] in ("discover", "npc_discover")],
        "evidence_candidates": [{"id": pid, "kind": spec["kind"], "text": spec["text"]}
                                for pid, spec in registry.items()
                                if epistemic.sources(state, rules, "pc", pid)],
        "stimuli": [stimulus(state, d) for d in draws[-8:]],
        "stimulus_categories": list(TABLES) + list(DRAMATIC_TABLES),
        "context_draw_categories": {tid: suggested_categories(state, rules, tid)
                                    for tid in sorted(_thread_ids(rules, threads))},
        "remaining_records": LIMIT - len(records(state)),
        "authority": ("Private GM continuity. Commitments are immutable descriptive causal decisions, not proof, player knowledge or mechanical effects. "
                      "Reuse stable phenomenon IDs across threads, review all prior commitments, canon and actual observations. "
                      "A link is an investigative association, not proof of common cause. Stimuli are optional ideas, never events. "
                      "Realize or adapt stimuli as audacious Adventure developments; do not treat them as mere reports or errands. Use native resolution and earned disclosures separately."),
    }

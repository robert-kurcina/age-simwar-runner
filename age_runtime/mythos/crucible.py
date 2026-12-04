"""Trusted, read-only Major NPC deliberation boundary; never an executor."""
import copy
from age_runtime.core import dxd_injury
from age_runtime.mythos import agreements, epistemic, gm_facts, mythos, npc_agency, vocal_delivery, crucible_drives


def _fields(record, names):
    return {k: copy.deepcopy(record[k]) for k in names if k in record}


def _claims(state, actor):
    result = []
    for row in state.get("dialogue", []):
        if actor not in (row["speaker"], row["listener"]):
            continue
        item = _fields(row, ("id", "at", "turn", "location", "speaker", "listener", "claim", "proposition"))
        if row["speaker"] == actor:
            item.update(_fields(row, ("speaker_stance", "speaker_intent", "relay_source")))
        else:
            item.update(_fields(row, ("listener_stance",)))
        result.append(item)
    return result


def _propositions(state, rules, actor):
    result = []
    for pid, spec in epistemic.registry(state, rules).items():
        access = epistemic.sources(state, rules, actor, pid)
        if not access:
            continue
        # A received claim is not access to the canonical statement or truth.
        item = {"id": pid, "access": [_fields(a, ("kind", "id")) for a in access]}
        if actor in spec["initial_knowers"]:
            item["own_statement"] = spec["text"]
        latest = None
        for row in state.get("dialogue", []):
            if row.get("proposition") != pid:
                continue
            stance = (row.get("speaker_stance") if row["speaker"] == actor else
                      row.get("listener_stance") if row["listener"] == actor else None)
            if stance not in (None, "unstated"):
                latest = {"claim_id": row["id"], "stance": stance, "asserts": row["asserts"]}
        revisions = [r for r in state.get("belief_revisions", [])
                     if r["npc"] == actor and r["proposition"] == pid]
        if revisions and (latest is None or revisions[-1]["claim_cursor"] >= latest["claim_id"]):
            latest = _fields(revisions[-1], ("stance", "asserts", "claim_cursor"))
        item["own_stance"] = latest
        result.append(item)
    return result


def _packet(state, rules, actor, revision, *, story=None):
    npc = state["npcs"][actor]
    own = _fields(npc, ("name", "public_role", "location", "motivation", "secret", "attributes",
                        "traits", "dxd_attributes", "skills", "dxd_traits", "favor"))
    own["vocal_delivery"] = vocal_delivery.for_npc(story or {}, npc["name"])
    opening = crucible_drives.for_actor(rules, actor)
    if opening:
        own["opening_drives"] = opening
    # Own speech register only; never export GM-only interpretive tension.
    for entry in (story or {}).get("antagonists", {}).get("key_npcs", []):
        if entry["name"] == npc["name"]:
            speech = entry.get("portrayal", {}).get("speech")
            if isinstance(speech, str) and speech:
                own["speech_register"] = speech
            break
    own["emotional_experiences"] = [_fields(e, ("emotion", "intensity", "expression", "at"))
                                    for e in state.get("emotional_episodes", []) if e["npc"] == actor][-3:]
    # Only explicitly reviewed own condition fields, not referee event ledgers.
    for key, fields in (("body", ("physical", "attributes", "height_inches", "weight_pounds", "walk", "jog", "run", "physicality", "resistance")),
                        ("concerns", ("capacity", "fatigue", "stress", "weariness")),
                        ("morale", ("fear", "psychology")),
                        ("activity", ("status", "activity", "awake_seconds", "limit_seconds", "overdue_seconds", "sleep_seconds", "required_sleep_seconds")),
                        ("activity_plan", ("mode", "at", "until", "location", "objective"))):
        if isinstance(npc.get(key), dict):
            own[key] = _fields(npc[key], fields)
    if "activity_accounted_until" in npc:
        from age_runtime.mythos import npc_time
        own["activity_accounting"] = npc_time.accounting_context(state, actor)
    if isinstance(npc.get("injury"), dict):
        own["injury"] = dxd_injury.projection(npc["injury"])
    goals = [_fields(g, ("id", "goal", "intention", "priority", "status", "at", "turn"))
             for g in npc_agency.project(state).values() if g["npc"] == actor]
    packet = {"actor": actor, "revision": revision, "at": state["time"], "self": own,
              "objectives": goals, "claims": _claims(state, actor),
              "propositions": _propositions(state, rules, actor),
              "facts": gm_facts.projection(state, actor=actor),
              "agreements": [_fields(a, ("id", "kind", "issuer", "terms", "condition", "status", "at", "resolved_at"))
                             for a in agreements.project(state).values() if a["npc"] == actor],
              "relationship": epistemic.relational_projection(state, [actor])[actor],
              "journeys": [_fields(j, ("origin", "destination", "status", "at", "due", "resolved_at", "objective"))
                           for j in state.get("npc_travel", []) if j["npc"] == actor],
              "work": [_fields(e, ("id", "object", "status", "at", "due", "assessment", "objective"))
                       for e in state.get("timed_detail_events", []) if e["npc"] == actor]}
    if rules.get("demeanor"):
        from age_runtime.core import dxd_commitment
        packet["relationship"]["demeanor"] = dxd_commitment.effective_demeanor(state, actor)
        packet["relationship"]["demeanor_label"] = mythos.DEMEANORS[packet["relationship"]["demeanor"] + 6]
    from age_runtime.mythos import crucible_drive
    incentive = crucible_drive.project(state, rules, actor)
    if incentive is not None:
        packet["social_outcomes"] = [_fields(e, ("id", "claim", "npc", "target", "at", "assessment"))
                                     for e in state.get("npc_social_tests", []) if actor in (e["npc"], e["target"])]
        packet["roleplayer_incentive"] = incentive
        if rules.get("npc_crisis_responses"):
            packet["reviewed_response_methods"] = [
                {"id": key, "intent": spec["intent"], "minutes": spec["minutes"], "possible_award": spec["award"]}
                for key, spec in rules["npc_crisis_responses"].items() if spec["npc"] == actor]
        if opening:
            opening["assignments"] = [a for a in opening["assignments"] if a["id"] not in incentive["resolved_assignments"]]
    if rules.get("crucible_mobility"):
        # Candidate contacts are not proof of perception, consent or knowledge.
        loc = npc["location"]
        if loc is not None and mythos.npc_available(state, rules, {"npc": actor, "location": loc}):
            packet["local_contact_candidates"] = [
                _fields(other, ("name", "public_role")) | {"actor": nid}
                for nid, other in sorted(state["npcs"].items())
                if nid != actor and other["location"] == loc
                and mythos.npc_available(state, rules, {"npc": nid, "location": loc})]
        else:
            packet["local_contact_candidates"] = []
        packet["reviewed_destinations"] = list(rules["npcs"][actor].get("eligible_locations", [loc]))
    from age_runtime.mythos import pivoton_experience
    if pivoton_experience.enabled(rules):
        packet["experience_focus"] = rules["pivoton_experience"]
    return {**packet, "packet_id": mythos.digest(packet)}


def packets(state, actors):
    """Operator-selected 1–4 registered NPCs; selection does not confer execution authority."""
    if not isinstance(actors, (list, tuple)) or not 1 <= len(actors) <= 4 or any(
            not isinstance(a, str) or a not in state["npcs"] for a in actors) or len(set(actors)) != len(actors):
        raise ValueError("invalid Crucible actors")
    mythos.verify(state)
    if state["ending"]:
        raise ValueError("session ended")
    story, rules = mythos.load(state["scenario"])
    if mythos.digest([story, rules]) != state["source"]:
        raise ValueError("session source revision mismatch")
    revision = mythos.digest(state)
    return {a: _packet(state, rules, a, revision, story=story) for a in sorted(actors)}


def _text(value, limit):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= limit and not any(ord(c) < 32 for c in value)


def collect(state, actors, responses):
    """Validate exact opening packet set; return detached suggestions, never state."""
    opening = packets(state, actors)
    if not isinstance(responses, dict) or set(responses) != set(opening):
        raise ValueError("exact Crucible response set required")
    result = {}
    for actor, packet in opening.items():
        row = responses[actor]
        if (not isinstance(row, dict) or set(row) not in ({"packet_id", "intent"}, {"packet_id", "intent", "basis"})
                or row["packet_id"] != packet["packet_id"]
                or (row["intent"] is not None and not _text(row["intent"], 1200))
                or ("basis" in row and not _text(row["basis"], 600))):
            raise ValueError("invalid or stale Crucible response")
        result[actor] = {"actor": actor, "revision": packet["revision"], **copy.deepcopy(row)}
    return result


def reassessment(state, previous=None):
    """Private GM routing recommendation; never advances time or executes intentions."""
    from age_runtime.mythos import crucible_drive
    mythos.verify(state)
    story, rules = mythos.load(state["scenario"])
    if not crucible_drive.enabled(rules) or state["ending"]:
        raise ValueError("XP-driven Crucible cycle unavailable")
    if previous is not None:
        mythos.verify(previous)
        if (previous["scenario"] != state["scenario"] or previous["source"] != state["source"]
                or previous["seed"] != state["seed"] or previous.get("opportunity_latitude") != state.get("opportunity_latitude")
                or state["history"][:len(previous["history"])] != previous["history"]
                or state["dxd"]["memory_edits"][:len(previous["dxd"]["memory_edits"])] != previous["dxd"]["memory_edits"]
                or crucible_drive.elapsed(previous, state) < 0):
            raise ValueError("previous checkpoint is not a matching history prefix")
    revision = mythos.digest(state)
    actors = []
    for actor in sorted(rules["crucible_drives"]):
        npc = state["npcs"][actor]
        if npc["location"] is None or not mythos.npc_available(state, rules, {"npc": actor, "location": npc["location"]}):
            continue
        current = _packet(state, rules, actor, revision, story=story)
        prior = _packet(previous, rules, actor, "previous", story=story) if previous is not None else None
        keys = ("self", "objectives", "claims", "propositions", "facts", "agreements", "relationship", "journeys", "work", "local_contact_candidates", "roleplayer_incentive", "social_outcomes")
        changed = [k for k in keys if prior is not None and current.get(k) != prior.get(k)]
        reasons = ["opening"] if prior is None else changed
        if previous is not None and (previous["npcs"][actor]["location"] is None or not mythos.npc_available(previous, rules, {"npc": actor, "location": previous["npcs"][actor]["location"]})):
            reasons = [*reasons, "newly_available"]
        if previous is not None and crucible_drive.elapsed(previous, state) >= 1800:
            reasons = [*reasons, "elapsed_half_hour"]
        if reasons:
            actors.append({"actor": actor, "reasons": reasons})
    from age_runtime.mythos import pivoton_experience
    return {"revision": revision, "actors": actors,
            "guidance": pivoton_experience.direction(rules) if pivoton_experience.enabled(rules) else crucible_drive.GM_GUIDANCE}

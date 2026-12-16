"""Trusted local private campaign discovery and actor-bound session adapter."""
import argparse
import json
from pathlib import Path
from strategic.runtime.source_compiler import parse_json, compile_scenario, checked_date
from strategic.runtime.runner import initialize, verify_checkpoint, submit_request, advance, digest, save, faction_packet, accept_faction_choice, commit_decision, GAME_LENGTHS
from strategic.runtime.observations import observe
from age_runtime.core import opportunity_latitude as latitude


def read(path):
    return parse_json(Path(path).read_bytes())


def inventory(path):
    data = read(path)
    if data.get("version") != 1 or not isinstance(data.get("groups"), list):
        raise ValueError("invalid inventory")
    groups, scenarios = set(), set()
    for group in data["groups"]:
        if group["id"] in groups:
            raise ValueError("duplicate group")
        groups.add(group["id"])
        for entry in group["scenarios"]:
            if entry["id"] in scenarios:
                raise ValueError("duplicate scenario")
            scenarios.add(entry["id"])
    return data


def supported(s):
    # Accounted matrix family: existing validators own all material effects.
    if "matrix_effects" in s or "matrix_properties" in s:
        from strategic.runtime.runner import validate
        validate(s)
        if (not s.get("model_factions") or len(set(s["actors"]) - set(s["model_factions"])) != 1
                or not (s.get("reserve_accounts") or s.get("stock_accounts"))
                or s["events"] or s["constraints"]
                or s["end_minute"] % s["turn_minutes"]):
            raise ValueError("unsupported private matrix scenario")
        return
    # Reuse reviewed civilian mechanics rather than scenario-specific identities.
    if "economy_projects" in s:
        # Reviewed civilian reconstruction projects only. No arbitrary
        # background effects or mixed special fulfillment rules in this slice.
        from strategic.runtime.runner import validate
        from strategic.runtime.actions import agreement_actions
        validate(s)
        if (s["events"] or s["constraints"] or s.get("dependent_events")
                or not s.get("capacity_actions") or not s.get("model_factions")
                or set(s.get("action_catalog", {})) != (set(s["capacity_actions"]) | set(s.get("resource_transfers", {})) | agreement_actions(s))
                or len(set(s["actors"]) - set(s["model_factions"])) != 1
                or s.get("administrative_reviews_per_turn", 0) < len(s["model_factions"]) + 1
                or s["turn_minutes"] < 10080 or s["end_minute"] % s["turn_minutes"]):
            raise ValueError("unsupported private economy scenario")
        return
    if "agreements" in s:
        from strategic.runtime.runner import validate
        validate(s)
        if (not s.get("model_factions") or len(set(s["actors"]) - set(s["model_factions"])) != 1
                or s.get("administrative_reviews_per_turn", 0) < len(s["actors"])
                or s["end_minute"] % s["turn_minutes"]):
            raise ValueError("unsupported private institutional scenario")
        return
    if s["events"] or s["constraints"] or "dependent_events" in s or "model_factions" in s:
        raise ValueError("unsupported private scenario mechanics")
    keys = set(s["initial"])
    requests = set(s.get("action_catalog", {}))
    assistance = (s.get("community_assistance") is True
                  and bool(s.get("assistance_capacity"))
                  and not s.get("service_restoration")
                  and keys == {"households_assisted", "aid_packages"}
                  and requests == {"deliver_aid"})
    restoration = (s.get("service_restoration") is True
                   and not s.get("community_assistance")
                   and "assistance_capacity" not in s
                   and keys == {"open_service_centers", "restoration_credits"}
                   and requests == {"restore_service_center"})
    agreement = (s.get("civic_agreement") is True
                 and not s.get("community_assistance") and not s.get("service_restoration")
                 and "assistance_capacity" not in s
                 and keys == {"participating_councils", "council_a_joined", "council_b_joined"}
                 and requests == {"join_council_a", "join_council_b"}
                 and set(s.get("actors", {})) == {"council_a", "council_b"}
                 and s["initial"]["participating_councils"] == s["initial"]["council_a_joined"] + s["initial"]["council_b_joined"])
    if (assistance or restoration) and s.get("civic_agreement"):
        raise ValueError("mixed mechanics unsupported")
    if not (assistance or restoration or agreement):
        raise ValueError("unsupported private scenario mechanics")


def eligible_perspectives(entry, scenario):
    """Explicit opt-in; legacy scenarios retain their original human actors."""
    actors = scenario.get("actors", {})
    default = [a for a in actors if a not in scenario.get("model_factions", [])]
    if "player_factions" not in entry:
        return default
    allowed = entry["player_factions"]
    if (not (scenario.get("economy_projects") or scenario.get("agreements") or scenario.get("matrix_effects")) or scenario.get("civic_agreement")
            or len(default) != 1 or not isinstance(allowed, list) or not allowed
            or any(not isinstance(a, str) or a not in actors for a in allowed)
            or len(set(allowed)) != len(allowed) or default[0] not in allowed):
        raise ValueError("invalid selectable player factions")
    return allowed


def select(path, scenario_id, owners):
    catalog = inventory(path)
    matches = [(g, e) for g in catalog["groups"] for e in g["scenarios"]
               if e["id"] == scenario_id]
    if len(matches) != 1:
        raise ValueError("scenario not found")
    group, entry = matches[0]
    if entry["status"] not in {"verified-illustrative-pilot", "reviewed-illustrative"} or group["status"] != "supported-pilot":
        raise ValueError("scenario is catalog-only")
    root = Path(path).resolve().parent
    spec_path = (root / entry["spec"]).resolve()
    if not spec_path.is_relative_to(root):
        raise ValueError("scenario path outside inventory")
    spec = read(spec_path)
    compiled = compile_scenario(spec, owners)
    s = compiled["scenario"]
    supported(s)
    eligible_perspectives(entry, s)
    if s["id"] != scenario_id:
        raise ValueError("scenario identity mismatch")
    return catalog, group, entry, spec, compiled


def perspectives(path, scenario_id, owners):
    _, _, entry, _, compiled = select(path, scenario_id, owners)
    s = compiled["scenario"]
    return [{"id": k, "label": s["actors"][k]["label"]}
            for k in eligible_perspectives(entry, s)]


def reviewed_context(entry, compiled, actor, effective_date):
    """Pin author-reviewed, perspective-specific summaries, not raw corpus prose."""
    records = entry.get("briefing_context", [])
    if not isinstance(records, list):
        raise ValueError("invalid briefing context")
    result = []
    seen = set()
    for item in records:
        if not isinstance(item, dict) or set(item) != {
                "id", "summary", "evidence", "actors", "known_from", "reviewed_for"}:
            raise ValueError("invalid context record")
        if (not isinstance(item["id"], str) or not item["id"].strip()
                or item["id"] in seen or not isinstance(item["summary"], str)
                or not item["summary"].strip()):
            raise ValueError("invalid context identity or summary")
        seen.add(item["id"])
        actors = item["actors"]
        if (not isinstance(actors, list) or not actors
                or any(not isinstance(a, str) or a not in compiled["scenario"].get("actors", {}) for a in actors)
                or len(set(actors)) != len(actors)):
            raise ValueError("invalid context audience")
        evidence = item["evidence"]
        if not isinstance(evidence, str) or evidence not in compiled.get("evidence", {}):
            raise ValueError("context requires compiled evidence")
        ref = compiled["evidence"][evidence]
        if item["reviewed_for"] != effective_date or ref["reviewed_for"] != effective_date:
            raise ValueError("context review date mismatch")
        known = checked_date(item["known_from"])
        if known > checked_date(effective_date):
            raise ValueError("future context cannot enter opening briefing")
        if actor in actors:
            result.append({"id": item["id"], "summary": item["summary"],
                           "classification": ref["classification"],
                           "known_from": item["known_from"],
                           "evidence": evidence,
                           "section_sha256": ref["section_sha256"]})
    return result


def available_presets(path, scenario_id, owners):
    from strategic.runtime.presets import options
    _, _, entry, _, _ = select(path, scenario_id, owners)
    return options(entry)


def start(path, scenario_id, actor, owners, preset="standard", shared=False, previous=None, game_length=None, opportunity_latitude=None):
    return start_selected(select(path, scenario_id, owners), actor, owners, preset, shared, previous, game_length, opportunity_latitude)


def start_selected(selection, actor, owners, preset="standard", shared=False, previous=None, game_length=None, opportunity_latitude=None):
    """Internal initialization shared by reviewed selection and explicit rehearsals."""
    catalog, group, entry, spec, compiled = selection
    default_level = entry.get("opportunity_latitude", latitude.DEFAULT)
    if previous is not None:
        verify(previous)
        default_level = previous["header"].get("opportunity_latitude", latitude.DEFAULT)
    level = latitude.select(default_level, opportunity_latitude)
    if actor not in eligible_perspectives(entry, compiled["scenario"]):
        raise ValueError("ineligible player faction")
    rehearsal = compiled.get("qualification") == "unreviewed-rehearsal"
    if rehearsal and (previous is not None or shared or preset != "standard"):
        raise ValueError("rehearsals require fresh standard single-perspective setup")
    if previous is not None and previous["header"]["compiled"].get("qualification") == "unreviewed-rehearsal":
        raise ValueError("unreviewed rehearsal cannot establish reviewed continuity")
    if previous is not None and ("player_factions" in entry or "remember_from" in entry) and actor != previous["header"]["actor"]:
        raise ValueError("continuation cannot change player faction")
    from strategic.runtime.presets import apply
    compiled, configuration = apply(entry, spec, compiled, preset)
    if "player_factions" in entry:
        s = compiled["scenario"]
        original = digest(s)
        # Preserve authored model ordering; append the former human if needed.
        order = list(s["model_factions"]) + [a for a in s["actors"] if a not in s["model_factions"]]
        s = {**s, "model_factions": [a for a in order if a != actor]}
        compiled = {**compiled, "scenario": s, "scenario_digest": digest(s),
                    "perspective_base_digest": original}
        supported(s)
    link = None
    if previous is not None:
        if preset != "standard" or shared:
            raise ValueError("continuity target requires standard single-perspective setup")
        if "remember_from" in entry:
            if "carry_from" in entry:
                raise ValueError("choose one reviewed continuity mode")
            from strategic.runtime.phase_memory import derive
            compiled, link = derive(catalog, entry, spec, compiled, previous)
            configuration = {"id": "standard", "label": "Continuation — historical institutional memory"}
        else:
            from strategic.runtime.private_continuity import derive
            compiled, link = derive(catalog, entry, spec, compiled, previous)
            configuration = {"id": "standard", "label": "Continuation — derived session outcome"}
    if game_length is not None:
        if previous is not None or shared:
            raise ValueError("game length override requires fresh single-perspective scenario")
        if game_length not in GAME_LENGTHS:
            raise ValueError("invalid game length")
        compiled = {**compiled, "scenario": {**compiled["scenario"], "game_length": game_length}}
        compiled["scenario_digest"] = digest(compiled["scenario"])
    s = compiled["scenario"]
    supported(s)
    state = initialize(s)
    observe(s, state, actor)
    if actor in s.get("model_factions", []):
        raise ValueError("player cannot assume model faction")
    if bool(s.get("civic_agreement")) != shared:
        raise ValueError("agreement requires shared human participation; other scenarios use single perspective")
    header = {"campaign": catalog["id"], "group": group["id"],
              "title": entry["title"], "catalog_digest": digest(catalog),
              "effective_date": spec["effective_date"], "actor": actor,
              "compiled": compiled, "preset": configuration,
              "opportunity_latitude": level,
              "briefing_context": reviewed_context(entry, compiled, actor, spec["effective_date"])}
    from age_runtime.interfaces.game_map import reviewed_map
    map_config = reviewed_map(entry, compiled, spec["effective_date"])
    if map_config is not None:
        header["game_map"] = map_config
    from age_runtime.interfaces.image_map import resolve as resolve_image_map
    image_config = resolve_image_map(entry, compiled, spec["effective_date"], owners)
    if image_config is not None:
        header["image_map"] = image_config
    if link is not None:
        header["continuity"] = link
    if shared:
        header["shared"] = True
        header["actor_contexts"] = {a: reviewed_context(entry, compiled, a, spec["effective_date"]) for a in s["actors"]}
        header["briefing_context"] = header["actor_contexts"][actor]
    return {"version": 1, "header": header, "header_digest": digest(header), "state": state}


def verify(session):
    if session.get("version") != 1 or digest(session["header"]) != session["header_digest"]:
        raise ValueError("session header mismatch")
    h = session["header"]
    latitude.validate(h.get("opportunity_latitude", latitude.DEFAULT))
    checked_date(h["effective_date"])
    s = h["compiled"]["scenario"]
    if digest(s) != h["compiled"]["scenario_digest"]:
        raise ValueError("compiled scenario mismatch")
    supported(s)
    if "continuity" in h:
        if h["continuity"].get("classification") == "historical_session_memory":
            from strategic.runtime.phase_memory import verify_record
        else:
            from strategic.runtime.private_continuity import verify_record
        verify_record(h["compiled"], h["continuity"])
    elif "phase_memory" in s:
        raise ValueError("historical memory requires approved continuity")
    if bool(s.get("civic_agreement")) != h.get("shared", False):
        raise ValueError("session participation mode mismatch")
    if h.get("shared") and (set(h.get("actor_contexts", {})) != set(s["actors"]) or h["briefing_context"] != h["actor_contexts"][h["actor"]]):
        raise ValueError("shared perspective context mismatch")
    verify_checkpoint(s, session["state"])
    if h["actor"] in s.get("model_factions", []):
        raise ValueError("player cannot assume model faction")
    observe(s, session["state"], h["actor"])
    return session


def switch_perspective(session, actor):
    """Trusted local referee selects the human participant; no implicit consent."""
    verify(session)
    h = session["header"]
    if not h.get("shared"):
        raise ValueError("single-perspective session cannot switch actors")
    if actor not in h["actor_contexts"]:
        raise ValueError("unknown participant")
    header = {**h, "actor": actor, "briefing_context": h["actor_contexts"][actor]}
    return verify({**session, "header": header, "header_digest": digest(header)})


def view(session):
    verify(session)
    h = session["header"]
    s = h["compiled"]["scenario"]
    return {"campaign": h["campaign"], "group": h["group"], "title": h["title"],
            "effective_date": h["effective_date"], "turn_minutes": s["turn_minutes"],
            "opportunity_latitude": h.get("opportunity_latitude", latitude.DEFAULT),
            **({"qualification": h["compiled"]["qualification"]} if "qualification" in h["compiled"] else {}),
            "complete": session["state"]["minute"] == s["end_minute"],
            "observation": observe(s, session["state"], h["actor"])}


def institutional_memory(session, counterpart=None):
    from strategic.runtime.institutional_memory import recall
    return recall(view(session)["observation"], counterpart)


def decision_brief(session):
    """Read-only decision support; full briefing and recall remain available."""
    from strategic.runtime.decision_support import decision_brief as project
    current = view(session)
    level = current["opportunity_latitude"]
    derived = project(current["observation"])
    return {"revision": digest(session), "complete": current["complete"],
            "opportunity_policy": latitude.policy(level),
            "opportunity_closures": latitude.assess_projects(current["observation"].get("strategic_support", {}).get("project_assessments", []), level, current["complete"]),
            "title": current["title"],
            **({"qualification": current["qualification"]} if "qualification" in current else {}),
            "recovery_assessment": latitude.recovery_assessment(derived, level, current["complete"]),
            **derived}


def briefing(session):
    """Actor-visible facts only; never expose source excerpts or full checkpoints."""
    current = view(session)
    h = session["header"]
    observation = current["observation"]
    s = h["compiled"]["scenario"]
    actor = s["actors"][h["actor"]]
    start_date = checked_date(h["effective_date"])
    elapsed = observation["minute"]
    context = h.get("briefing_context", [])
    from strategic.runtime.institutional_memory import reminder_index
    from strategic.runtime.decision_support import matrix_choices
    from strategic.runtime.terminal_debrief import campaign_evidence
    return {
        **({"qualification": current["qualification"]} if "qualification" in current else {}),
        "opportunity_policy": latitude.policy(current["opportunity_latitude"]),
        "opportunity_closures": latitude.assess_projects(observation.get("strategic_support", {}).get("project_assessments", []), current["opportunity_latitude"], current["complete"]),
        "reminders": reminder_index(observation),
        "kind": "opening" if observation["turn"] == 0 else "turn",
        "campaign": current["campaign"], "scenario": current["title"],
        "perspective": actor["label"],
        "shared": h.get("shared", False),
        "continued": "continuity" in h,
        "preset": h.get("preset", {"id": "standard", "label": "Standard — configured baseline"}),
        "date": start_date.add_days(elapsed // 1440).isoformat(),
        "elapsed_minutes": elapsed, "turn": observation["turn"],
        "complete": current["complete"],
        "objective_outcomes": observation.get("objective_outcomes", {}),
        "objectives": {oid: {"description": obj["description"],
                            "observed_result": observation["objectives"].get(oid)}
                       for oid, obj in actor.get("objectives", {}).items()},
        **({"propositions": observation["propositions"]} if "propositions" in observation else {}),
        **({"diplomatic_history": observation["diplomatic_history"]} if "diplomatic_history" in observation else {}),
        **({"established_context": observation["established_context"]} if "established_context" in observation else {}),
        **({"developments": observation["developments"]} if "developments" in observation else {}),
        **({"phase_memory": observation["phase_memory"]} if "phase_memory" in observation else {}),
        **({"communications": observation["communications"]} if "communications" in observation else {}),
        **({"negotiation": observation["negotiation"]} if "negotiation" in observation else {}),
        **({"faction_strategy": observation["faction_strategy"]} if "faction_strategy" in observation else {}),
        **({"project_results": observation["project_results"]} if "project_results" in observation else {}),
        **({"strategic_support": observation["strategic_support"]} if "strategic_support" in observation else {}),
        "revision": digest(session),
        **({"decision_pacing": observation["decision_pacing"]} if "decision_pacing" in observation else {}),
        **({"matrix": observation["matrix"], "consequential_choices": matrix_choices(observation)} if "matrix" in observation else {}),
        **({"reserve_accounts": observation["reserve_accounts"]} if "reserve_accounts" in observation else {}),
        **({"stock_accounts": observation["stock_accounts"]} if "stock_accounts" in observation else {}),
        "reports": observation["reports"],
        "own_requests": observation["own_requests"],
        "available_requests": observation["available_requests"],
        **({"projects": observation["projects"]} if "projects" in observation else {}),
        **({"faction_context": observation["faction_context"]} if "faction_context" in observation else {}),
        "context": context,
        "context_status": "reviewed perspective summaries" if context else "source references pinned; player-safe narrative not yet supplied",
        **({"campaign_evidence": campaign_evidence(s, session["state"], h["actor"], observation)}
           if current["complete"] and "matrix" in observation else {}),
        "calibration": "illustrative scenario assumptions; not a historical forecast"
    }


def update(session, request=None, turns=0):
    verify(session)
    if type(turns) is not int or turns < 0:
        raise ValueError("invalid turn count")
    h = session["header"]
    s, state = h["compiled"]["scenario"], session["state"]
    if request is not None:
        state = submit_request(s, state, h["actor"], {"action": request})
    for _ in range(turns):
        if state["minute"] >= s["end_minute"]:
            break
        state = advance(s, state)
    return verify({**session, "state": state})


def model_packet(session, actor):
    verify(session)
    return faction_packet(session["header"]["compiled"]["scenario"], session["state"], actor)


def model_decision_brief(session, actor):
    """Derived referee-only exchange; the original packet binding is unchanged."""
    from strategic.runtime.decision_support import decision_brief as project
    packet = model_packet(session, actor)
    return {"packet": packet, "decision_brief": project(packet["observation"]),
            "scope": "Use only this faction's observation; choose independently."}


def model_inference(session, actor, recall_turns=()):
    """Transmit one scoped compact projection; retain the full packet digest."""
    from strategic.runtime.inference_context import project, orders_at_turn
    from strategic.runtime.decision_support import matrix_choices
    packet = model_packet(session, actor)
    observation = packet["observation"]
    if "matrix" not in observation:
        raise ValueError("matrix faction required")
    if (not isinstance(recall_turns, (list, tuple)) or len(recall_turns) > 8
            or any(type(turn) is not int for turn in recall_turns)
            or len(set(recall_turns)) != len(recall_turns)):
        raise ValueError("invalid historical recall selection")
    return {"packet_id": packet["packet_id"], "actor": actor,
            "observation": project(observation),
            "consequential_choices": matrix_choices(observation),
            **({"communication_parties": [a for a in session["header"]["compiled"]["scenario"]["actors"] if a != actor]}
               if "communications" in observation else {}),
            "recalled_orders": {str(turn): orders_at_turn(observation, turn) for turn in recall_turns},
            "scope": "Use only this faction's visible information; choose independently. "
                     "Return the original packet_id and action. Request older evidence when necessary."}


def model_choice(session, actor, response):
    packet = model_packet(session, actor)
    s = session["header"]["compiled"]["scenario"]
    # Optional speech accompanies, rather than consumes, the independent
    # material decision. Validate the opening packet before staging anything.
    if isinstance(response, dict) and "communications" in response:
        if (not s.get("matrix_effects") or not s.get("material_communications")
                or set(response) != {"packet_id", "action", "communications"}
                or response["packet_id"] != packet["packet_id"]
                or not isinstance(response["communications"], list)
                or not 1 <= len(response["communications"]) <= 4):
            raise ValueError("invalid faction communications package")
        candidate = session
        for command in response["communications"]:
            candidate = communicate(candidate, actor, digest(candidate), command)
        fresh = model_packet(candidate, actor)
        state = accept_faction_choice(s, candidate["state"], actor, fresh,
                                     {"packet_id": fresh["packet_id"], "action": response["action"]})
        return verify({**candidate, "state": state})
    state = accept_faction_choice(s, session["state"], actor, packet, response)
    return verify({**session, "state": state})


def record_novel(session, revision, command):
    """Trusted referee confirmation of a bounded reviewed intervention."""
    from strategic.runtime.runner import submit_novel
    verify(session)
    if revision != digest(session):
        raise ValueError("stale session revision")
    h, state = session["header"], session["state"]
    result = submit_novel(h["compiled"]["scenario"], state, h["actor"],
                          digest(state), command)
    return verify({**session, "state": result})


def record_compound(session, revision, order_id, intent, actions):
    """Confirm the exact reviewed component list against the current session."""
    from strategic.runtime.runner import submit_compound
    verify(session)
    if revision != digest(session):
        raise ValueError("stale session revision")
    h, state = session["header"], session["state"]
    result = submit_compound(h["compiled"]["scenario"], state, h["actor"],
                             digest(state), order_id, intent, actions)
    return verify({**session, "state": result})


def record_decision(session, revision, decision_id, intent, action=None, *, negotiation_command=None):
    verify(session)
    if revision != digest(session):
        raise ValueError("stale session revision")
    h, state = session["header"], session["state"]
    result = commit_decision(h["compiled"]["scenario"], state, h["actor"],
                             digest(state), decision_id, intent, action, negotiation_command=negotiation_command)
    return verify({**session, "state": result})


def negotiate(session, revision, command):
    from strategic.runtime.runner import negotiate as apply_negotiation
    verify(session)
    if revision != digest(session):
        raise ValueError("stale session revision")
    h, state = session["header"], session["state"]
    result = apply_negotiation(h["compiled"]["scenario"], state, h["actor"], digest(state), command)
    return verify({**session, "state": result})


def communicate(session, actor, revision, command):
    from strategic.runtime.runner import communicate as apply_communication
    verify(session)
    if revision != digest(session):
        raise ValueError("stale session revision")
    h, state = session["header"], session["state"]
    # Explicit actor routing is referee-only, as with model faction exchange.
    result = apply_communication(h["compiled"]["scenario"], state, actor, digest(state), command)
    return verify({**session, "state": result})


def schedule_development(session, revision, command):
    from strategic.runtime.runner import schedule_development as apply_development
    verify(session)
    if revision != digest(session):
        raise ValueError("stale session revision")
    h, state = session["header"], session["state"]
    result = apply_development(h["compiled"]["scenario"], state, digest(state), command)
    return verify({**session, "state": result})


def establish_context(session, revision, command):
    from strategic.runtime.runner import establish_context as apply_establishment
    verify(session)
    if revision != digest(session):
        raise ValueError("stale session revision")
    h, state = session["header"], session["state"]
    result = apply_establishment(h["compiled"]["scenario"], state, digest(state), command)
    return verify({**session, "state": result})


def record_diplomacy(session, actor, revision, command):
    from strategic.runtime.runner import record_diplomacy as apply_record
    verify(session)
    if revision != digest(session):
        raise ValueError("stale session revision")
    h, state = session["header"], session["state"]
    result = apply_record(h["compiled"]["scenario"], state, actor, digest(state), command)
    return verify({**session, "state": result})


def assess_proposition(session, actor, revision, command):
    from strategic.runtime.runner import assess_proposition as apply_assessment
    verify(session)
    if revision != digest(session):
        raise ValueError("stale session revision")
    h, state = session["header"], session["state"]
    result = apply_assessment(h["compiled"]["scenario"], state, actor, digest(state), command)
    return verify({**session, "state": result})


def pending_factions(session):
    """Referee-only exchange routing; do not expose this as a player report."""
    verify(session)
    s = session["header"]["compiled"]["scenario"]
    state = session["state"]
    if state["minute"] >= s["end_minute"]:
        return []
    decided = {r["actor"] for r in state["requests"]
               if r["turn"] == state["turn"] and r.get("origin") == "model"}
    return [actor for actor in s.get("model_factions", []) if actor not in decided]


def resolve_turn(session, revision, responses):
    """Commit one confirmed turn atomically; missing/invalid choices never advance."""
    verify(session)
    if revision != digest(session):
        raise ValueError("stale turn revision")
    if session["state"]["minute"] >= session["header"]["compiled"]["scenario"]["end_minute"]:
        raise ValueError("session ended")
    if not isinstance(responses, dict) or set(responses) != set(pending_factions(session)):
        raise ValueError("exact pending faction responses required")
    # All model choices are prepared against the opening actor packets.
    # A negotiation may change a later actor packet, so require sequential
    # exchange for dynamic negotiations instead of accepting stale responses.
    if session["header"]["compiled"]["scenario"].get("dynamic_negotiation"):
        raise ValueError("dynamic negotiation requires sequential model-choice exchange before advance")
    if session["header"]["compiled"]["scenario"].get("material_communications") and session["header"]["compiled"]["scenario"].get("matrix_effects"):
        raise ValueError("matrix communications require sequential model-choice exchange before advance")
    result = session
    for actor in pending_factions(session):
        result = model_choice(result, actor, responses[actor])
    return update(result, turns=1)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="command", required=True)
    ls = commands.add_parser("list")
    ls.add_argument("inventory")
    preview = commands.add_parser("transition-preview", help="Unapproved actor-local historical transition preview")
    preview.add_argument("inventory")
    preview.add_argument("session", type=Path)
    preview.add_argument("target")
    preview.add_argument("--selectors", type=Path)
    continuation = commands.add_parser("continue-rehearsal", help="Confirm an unreviewed historical transition")
    continuation.add_argument("inventory")
    continuation.add_argument("session", type=Path)
    continuation.add_argument("target")
    continuation.add_argument("output", type=Path)
    continuation.add_argument("--selectors", type=Path, required=True)
    continuation.add_argument("--model-selectors", type=Path, help="Referee-only independent faction selections")
    model_memory = commands.add_parser("model-memory-candidates", help="Referee-only historical selector discovery")
    model_memory.add_argument("inventory")
    model_memory.add_argument("session", type=Path)
    model_memory.add_argument("target")
    continuation.add_argument("--approve", required=True, help="Digest of selected transition preview")
    commands.add_parser("bundled-catalog", help="Discover bundled strategic rehearsal campaigns")
    discover = commands.add_parser("discover", help="Player-facing available campaign openings")
    discover.add_argument("inventory")
    discover.add_argument("--owners", type=Path)
    progression = commands.add_parser("progression", help="Player-facing choices after a completed draft episode")
    progression.add_argument("inventory")
    progression.add_argument("session", type=Path)
    rehearsal = commands.add_parser("rehearse", help="Explicit unreviewed source-independent draft rehearsal")
    rehearsal.add_argument("inventory")
    rehearsal.add_argument("scenario")
    rehearsal.add_argument("actor")
    rehearsal.add_argument("session", type=Path)
    rehearsal.add_argument("--opportunity-latitude", choices=latitude.LEVELS)
    for name in ("perspectives", "presets", "start"):
        sub = commands.add_parser(name)
        sub.add_argument("inventory")
        sub.add_argument("scenario")
        sub.add_argument("owners")
        if name == "start":
            sub.add_argument("actor")
            sub.add_argument("session", type=Path)
            sub.add_argument("--preset", default="standard")
            sub.add_argument("--game-length", choices=list(GAME_LENGTHS))
            sub.add_argument("--opportunity-latitude", choices=latitude.LEVELS)
            sub.add_argument("--shared", action="store_true")
            sub.add_argument("--from-session", type=Path)
    for name in ("inspect", "briefing", "submit", "advance"):
        sub = commands.add_parser(name)
        sub.add_argument("session", type=Path)
        if name == "submit":
            sub.add_argument("request")
        if name == "advance":
            sub.add_argument("--turns", type=int, default=1)
    for name in ("referee-interpret", "referee-review", "referee-confirm", "referee-local"):
        sub = commands.add_parser(name)
        sub.add_argument("session", type=Path)
        sub.add_argument("instruction")
        sub.add_argument("--recall-turn", type=int, action="append", default=[])
        if name in ("referee-review", "referee-confirm"):
            sub.add_argument("response", type=Path)
        if name == "referee-confirm":
            sub.add_argument("--approve", required=True)
        if name == "referee-local":
            sub.add_argument("--model", required=True)
            sub.add_argument("--base", default="http://127.0.0.1:1234/v1")
    for name in ("plan-interpret", "plan-review"):
        sub = commands.add_parser(name)
        sub.add_argument("session", type=Path)
        sub.add_argument("instruction")
        if name == "plan-review":
            sub.add_argument("response", type=Path)
    for name in ("interpret", "proposal", "confirm"):
        sub = commands.add_parser(name)
        sub.add_argument("session", type=Path)
        sub.add_argument("instruction")
        if name != "interpret":
            sub.add_argument("response", type=Path)
        if name == "confirm":
            sub.add_argument("--approve", required=True)
    for name in ("faction-packet", "faction-choice"):
        sub = commands.add_parser(name)
        sub.add_argument("session", type=Path)
        sub.add_argument("actor")
        if name == "faction-choice":
            sub.add_argument("response", type=Path)
    faction_inference = commands.add_parser("faction-inference", help="Referee-only compact matrix faction exchange")
    faction_inference.add_argument("session", type=Path)
    faction_inference.add_argument("actor")
    faction_inference.add_argument("--recall-turn", type=int, action="append", default=[])
    faction_brief = commands.add_parser("faction-brief", help="Referee-only contextual faction exchange")
    faction_brief.add_argument("session", type=Path)
    faction_brief.add_argument("actor")
    novel = commands.add_parser("commit-novel", help="Referee-only: confirm reviewed novel matrix intervention")
    novel.add_argument("session", type=Path)
    novel.add_argument("intervention", type=Path)
    novel.add_argument("--revision", required=True)
    compound = commands.add_parser("commit-compound", help="Confirm reviewed same-turn matrix interventions")
    compound.add_argument("session", type=Path)
    compound.add_argument("order_id")
    compound.add_argument("--intent", required=True)
    compound.add_argument("--actions", nargs="+", required=True)
    compound.add_argument("--revision", required=True)
    decision = commands.add_parser("commit-decision")
    decision.add_argument("session", type=Path)
    decision.add_argument("decision_id")
    decision.add_argument("--intent", required=True)
    decision_effect = decision.add_mutually_exclusive_group()
    decision_effect.add_argument("--action")
    decision_effect.add_argument("--negotiation", type=Path, help="Confirmed negotiation command JSON")
    decision.add_argument("--revision", required=True)
    negotiation = commands.add_parser("negotiate")
    negotiation.add_argument("session", type=Path)
    negotiation.add_argument("proposal", type=Path)
    negotiation.add_argument("--revision", required=True)
    communication = commands.add_parser("communicate", help="Referee-only: record actual authorized faction statement")
    communication.add_argument("session", type=Path)
    communication.add_argument("actor")
    communication.add_argument("statement", type=Path)
    communication.add_argument("--revision", required=True)
    assessment = commands.add_parser("assess-proposition", help="Referee-only: record actual actor assessment")
    assessment.add_argument("session", type=Path)
    assessment.add_argument("actor")
    assessment.add_argument("assessment", type=Path)
    assessment.add_argument("--revision", required=True)
    for name in ("concern-interpret", "concern-review", "concern-confirm", "concern-local"):
        concern = commands.add_parser(name, help="Referee-only private concern exchange")
        concern.add_argument("session", type=Path)
        concern.add_argument("prompts", type=Path)
        concern.add_argument("--contextual-direction", action="store_true")
        if name in ("concern-review", "concern-confirm"):
            concern.add_argument("response", type=Path)
        if name == "concern-confirm":
            concern.add_argument("--approve", required=True)
        if name == "concern-local":
            concern.add_argument("--model", required=True)
            concern.add_argument("--base", default="http://127.0.0.1:1234/v1")
    development = commands.add_parser("schedule-development", help="Referee-only: schedule a reviewed eligible development")
    development.add_argument("session", type=Path)
    development.add_argument("record", type=Path)
    development.add_argument("--revision", required=True)
    establishment = commands.add_parser("establish-context", help="Referee-only: establish descriptive session context")
    establishment.add_argument("session", type=Path)
    establishment.add_argument("record", type=Path)
    establishment.add_argument("--revision", required=True)
    diplomacy = commands.add_parser("record-diplomacy", help="Referee-only: record actual private faction intention or assessment")
    diplomacy.add_argument("session", type=Path)
    diplomacy.add_argument("actor")
    diplomacy.add_argument("record", type=Path)
    diplomacy.add_argument("--revision", required=True)
    memory = commands.add_parser("memory", help="Read-only actor-scoped institutional recall")
    memory.add_argument("session", type=Path)
    memory.add_argument("--counterpart")
    staff = commands.add_parser("staff-brief", help="Read-only professional strategic staff report")
    staff.add_argument("session", type=Path)
    staff.add_argument("--presentation", type=Path, help="Optional reviewed presentation JSON with explicit action_domains")
    decision_support = commands.add_parser("decision-brief", help="Read-only contextual decision support")
    decision_support.add_argument("session", type=Path)
    pending = commands.add_parser("pending-factions")
    pending.add_argument("session", type=Path)
    turn = commands.add_parser("resolve-turn")
    turn.add_argument("session", type=Path)
    turn.add_argument("responses", type=Path)
    turn.add_argument("--revision", required=True)
    dashboard = commands.add_parser("dashboard")
    dashboard.add_argument("session", type=Path)
    dashboard.add_argument("--output", type=Path)
    switch = commands.add_parser("switch")
    switch.add_argument("session", type=Path)
    switch.add_argument("actor")
    local = commands.add_parser("local-propose")
    local.add_argument("session", type=Path)
    local.add_argument("instruction")
    local.add_argument("--model", required=True)
    local.add_argument("--base", default="http://127.0.0.1:1234/v1")
    local.add_argument("--output", type=Path, required=True)
    interactive = commands.add_parser("interactive")
    interactive.add_argument("session", type=Path)
    interactive.add_argument("--inventory", type=Path)
    interactive.add_argument("--owners", type=Path)
    interactive.add_argument("--model")
    interactive.add_argument("--base", default="http://127.0.0.1:1234/v1")
    a = p.parse_args(argv)
    try:
        if a.command == "interactive":
            from strategic.runtime.interactive_play import run
            run(a.session, a.inventory, read(a.owners) if a.owners else None, a.model, a.base)
            return
        if a.command == "list":
            result = inventory(a.inventory)
        elif a.command == "continue-rehearsal":
            from strategic.runtime.transition_preview import continue_rehearsal
            if a.output.exists():
                raise ValueError("output session path already exists")
            session = continue_rehearsal(a.inventory, read(a.session), a.target,
                                         read(a.selectors), a.approve,
                                         model_selectors=read(a.model_selectors) if a.model_selectors else None)
            save(a.output, session)
            result = briefing(session)
        elif a.command == "model-memory-candidates":
            from strategic.runtime.transition_preview import model_memory_candidates
            result = model_memory_candidates(a.inventory, read(a.session), a.target)
        elif a.command == "transition-preview":
            from strategic.runtime.transition_preview import transition_preview
            result = transition_preview(a.inventory, read(a.session), a.target,
                                        read(a.selectors) if a.selectors else None)
            result = {**result, "preview_digest": digest(result)}
        elif a.command == "progression":
            from strategic.runtime.campaign_discovery import progression
            result = progression(a.inventory, read(a.session))
        elif a.command == "bundled-catalog":
            from strategic.runtime.campaign_discovery import bundled_catalog
            result = bundled_catalog()
        elif a.command == "discover":
            from strategic.runtime.campaign_discovery import discover
            result = discover(a.inventory, read(a.owners) if a.owners else None)
        elif a.command == "perspectives":
            result = perspectives(a.inventory, a.scenario, read(a.owners))
        elif a.command == "presets":
            result = available_presets(a.inventory, a.scenario, read(a.owners))
        elif a.command == "rehearse":
            from strategic.runtime.draft_rehearsal import start_rehearsal
            if a.session.exists():
                raise ValueError("session path already exists")
            session = start_rehearsal(a.inventory, a.scenario, a.actor, opportunity_latitude=a.opportunity_latitude)
            save(a.session, session)
            result = briefing(session)
        elif a.command == "start":
            if a.session.exists():
                raise ValueError("session path already exists")
            session = start(a.inventory, a.scenario, a.actor, read(a.owners), a.preset, a.shared,
                            read(a.from_session) if a.from_session else None, a.game_length, a.opportunity_latitude)
            save(a.session, session)
            result = view(session)
        elif a.command == "commit-novel":
            session = record_novel(read(a.session), a.revision, read(a.intervention))
            save(a.session, session)
            result = briefing(session)
        elif a.command == "commit-compound":
            session = record_compound(read(a.session), a.revision, a.order_id, a.intent, a.actions)
            save(a.session, session)
            result = briefing(session)
        elif a.command == "commit-decision":
            session = record_decision(read(a.session), a.revision, a.decision_id, a.intent, a.action,
                                      negotiation_command=read(a.negotiation) if a.negotiation else None)
            save(a.session, session)
            result = briefing(session)
        elif a.command == "negotiate":
            session = negotiate(read(a.session), a.revision, read(a.proposal))
            save(a.session, session)
            result = briefing(session)
        elif a.command == "communicate":
            session = communicate(read(a.session), a.actor, a.revision, read(a.statement))
            save(a.session, session)
            result = briefing(session)
        elif a.command == "assess-proposition":
            session = assess_proposition(read(a.session), a.actor, a.revision, read(a.assessment))
            save(a.session, session)
            result = briefing(session)
        elif a.command in ("concern-interpret", "concern-review", "concern-confirm", "concern-local"):
            from strategic.runtime.concern_exchange import exchange, prompt, review, confirm
            session = read(a.session)
            prompts = read(a.prompts)
            if a.command == "concern-local":
                from strategic.runtime.local_model import propose_concern
                result = propose_concern(session, prompts, a.model, a.base, contextual_direction=a.contextual_direction)
            else:
                packet = exchange(session, prompts, contextual_direction=a.contextual_direction)
                if a.command == "concern-interpret":
                    result = {"exchange": packet, "prompt": prompt(packet)}
                elif a.command == "concern-review":
                    result = review(session, packet, read(a.response))
                else:
                    session = confirm(session, packet, read(a.response), a.approve)
                    save(a.session, session)
                    result = briefing(session)
        elif a.command == "schedule-development":
            session = schedule_development(read(a.session), a.revision, read(a.record))
            save(a.session, session)
            result = briefing(session)
        elif a.command == "establish-context":
            session = establish_context(read(a.session), a.revision, read(a.record))
            save(a.session, session)
            result = briefing(session)
        elif a.command == "record-diplomacy":
            session = record_diplomacy(read(a.session), a.actor, a.revision, read(a.record))
            save(a.session, session)
            result = briefing(session)
        elif a.command == "memory":
            result = institutional_memory(read(a.session), a.counterpart)
        elif a.command == "staff-brief":
            from strategic.runtime.staff_briefing import staff_brief
            result = staff_brief(briefing(read(a.session)), read(a.presentation) if a.presentation else None)
        elif a.command == "decision-brief":
            result = decision_brief(read(a.session))
        elif a.command == "pending-factions":
            session = verify(read(a.session))
            result = {"revision": digest(session), "pending": pending_factions(session)}
        elif a.command == "resolve-turn":
            session = resolve_turn(read(a.session), a.revision, read(a.responses))
            save(a.session, session)
            result = briefing(session)
        elif a.command == "faction-inference":
            result = model_inference(read(a.session), a.actor, a.recall_turn)
        elif a.command == "faction-brief":
            result = model_decision_brief(read(a.session), a.actor)
        elif a.command == "faction-packet":
            result = model_packet(read(a.session), a.actor)
        elif a.command == "faction-choice":
            session = model_choice(read(a.session), a.actor, read(a.response))
            save(a.session, session)
            result = briefing(session)
        elif a.command == "dashboard":
            from strategic.runtime.visualization import snapshot, render
            session = verify(read(a.session))
            if a.output:
                with a.output.open("x", encoding="utf-8") as output:
                    output.write(render(session))
                result = {"output": str(a.output), "read_only": True}
            else:
                result = snapshot(session)
        elif a.command == "switch":
            session = switch_perspective(read(a.session), a.actor)
            save(a.session, session)
            result = briefing(session)
        elif a.command == "local-propose":
            from strategic.runtime.local_model import propose
            if a.output.exists() or a.output.resolve() == a.session.resolve():
                raise ValueError("response output must be a new file")
            session = verify(read(a.session))
            result = propose(session, a.instruction, a.model, a.base)
            save(a.output, result["response"])
        elif a.command in ("referee-interpret", "referee-review", "referee-confirm", "referee-local"):
            from strategic.runtime.referee_exchange import exchange, prompt, review, confirm
            session = verify(read(a.session))
            if a.command == "referee-local":
                from strategic.runtime.local_model import propose_referee
                result = propose_referee(session, a.instruction, a.model, a.base, recall_turns=a.recall_turn)
            else:
                packet = exchange(session, a.instruction, a.recall_turn)
                if a.command == "referee-interpret":
                    result = {"exchange": packet, "prompt": prompt(packet)}
                elif a.command == "referee-review":
                    result = review(session, packet, read(a.response))
                else:
                    session = confirm(session, packet, read(a.response), a.approve)
                    save(a.session, session)
                    result = briefing(session)
        elif a.command in ("plan-interpret", "plan-review"):
            from strategic.runtime.player_requests import planning_packet, planning_prompt, validate_plan
            session = verify(read(a.session))
            exchange = planning_packet(session, a.instruction)
            result = ({"exchange": exchange, "prompt": planning_prompt(exchange)}
                      if a.command == "plan-interpret" else validate_plan(session, exchange, read(a.response)))
        elif a.command in ("interpret", "proposal", "confirm"):
            from strategic.runtime.player_requests import packet, prompt, validate_proposal, confirm
            session = verify(read(a.session))
            exchange = packet(session, a.instruction)
            if a.command == "interpret":
                result = {"exchange": exchange, "prompt": prompt(exchange)}
            elif a.command == "proposal":
                result = validate_proposal(session, exchange, read(a.response))
            else:
                session = confirm(session, exchange, read(a.response), a.approve)
                save(a.session, session)
                result = view(session)
        else:
            session = verify(read(a.session))
            if a.command not in ("inspect", "briefing"):
                session = update(session, getattr(a, "request", None), getattr(a, "turns", 0))
                save(a.session, session)
            result = briefing(session) if a.command == "briefing" else view(session)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        p.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

"""Player and referee projections; no state transitions or persistence."""
import copy
from datetime import datetime

from age_runtime.mythos import (
    spatial, pacing, events as narrative_events, proposals, beats, continuity,
    nominations, hooks, epistemic, establishment, agreements, locks,
    timed_details, emotions, reminders, npc_time, action_observations,
    behavior, expectations, npc_travel, npc_agency, npc_agenda, settlement_activity, incidental_people, dice_allocation,
    vocal_delivery,
)
from age_runtime.core import dxd_conditions, dxd_morale, dxd_commitment, dxd_injury, dxd_physical_disability, dxd_hitpoints
from age_runtime.core import opportunity_latitude as latitude
from age_runtime.core import participants as participant_profiles

AUTHORIAL_PROSE = (
    "Do not invent aphorisms, maxims, quotable compressions or polished generalizing conclusions in narration or dialogue. "
    "Preserve only established authorial, cultural or character-specific sayings; literary strength is not an exception. "
    "Let concrete lived events and character-bound speech carry meaning. Avoid manufactured scene buttons, interpretive echoes, "
    "future-loaded portent, propositional beat compression, reflexive contrastive negation, polished triads, "
    "interchangeable witty voices and generic modern idiom. Use sustained varied syntax and appropriate "
    "paragraph packing rather than default clipping or brevity. Do not invent symbolic actions, suppress authorized direct feeling, "
    "or force tidy reconciliation. Privately revise local prose before release; no alteration of committed facts or player agency. "
)


def stress_presentation(state):
    """Current native condition as creative guidance, not a new effect or Test."""
    pc = state.get("dxd", {})
    concerns = pc.get("concerns")
    if not concerns:
        return ""
    if dxd_hitpoints.incapacitated(pc) or pc.get("activity", {}).get("status") == "asleep":
        return " Respect actual unconsciousness or sleep; do not narrate waking perceptions or decisions."
    degree = dxd_conditions.degrees(concerns)["stress"]
    guidance = (
        " Narrate the Pivoton's involuntary inner experience in second person, grounded in actual Stress, "
        "Fear, Injury, awareness and events. Convey shifts in emotion, attention and bodily sensation; "
        "qualified misperceptions may be subjective impressions, not established facts or new mechanical effects. "
        "Do not fabricate consequential perceptions, memories, chosen beliefs, speech, goals or commitments. "
        "Vary expression with character and circumstances; these are role-playing Hooks, not clinical diagnoses. "
        "Carry distress across Scenes and show actual recovery rather than equating cleared Fear with composure. "
    )
    if degree >= 6:
        stage = ("Regress: sustained withdrawal from reality, fragmented attention, difficulty making sense of "
                 "speech or surroundings; ordinary deliberation has broken down. Suspend ordinary adventuring. "
                 "Focus on protection, assistance, simple immediate responses and supported recovery intervals; "
                 "independent Events continue. Reassess after actual Stress recovery; do not dictate consent or invent Safety. "
                 "This is GM guidance, not physical unconsciousness or a new automatic action prohibition.")
    elif degree >= 4:
        stage = ("Unhinged: raw emotional surges, difficulty regulating expression, narrowed attention or momentary "
                 "misinterpretation. Make assistance and recovery salient; avoid presenting calm complex planning as effortless.")
    elif degree == 3:
        stage = "Emotional: shifting feelings, agitation, difficulty controlling behavior or following a train of thought."
    elif degree == 2:
        stage = "Anxious: intrusive worry, heightened vigilance, uncertainty or difficulty concentrating."
    elif degree == 1:
        stage = "Irritable: impatience, tension, frustration or an urge to argue; the player chooses what to say or do."
    else:
        stage = "No Degree of Stress: portray only actual pressure and other established conditions; do not invent severe impairment."
    return guidance + stage


def rendering_contract(state, rules=None):
    """Runtime-owned GM instruction; never sourced from scenario or memory."""
    from age_runtime.mythos import fictional_scope
    if state["ending"]:
        return {"purpose": "terminal_epilogue", "version": 2,
                "instruction": fictional_scope.GUIDANCE + AUTHORIAL_PROSE + "Render only a grounded one-to-three-sentence terminal epilogue. No further gameplay. Distinguish this journey through an earned accomplishment, unresolved concern or witnessed consequence from the player-known history, when available. When ending.aftermath exists, select the most consequential earned outcome and actual remaining condition, not the highest score. Distinguish assistance, independent rescue, prevented harm, persistent Injury and incomplete knowledge; do not mistake a reduced Self Preserved score for moral failure. Death or catastrophic failure warrants brief closure, never post-death play. Respect incomplete evidence and voluntary withdrawal; no invented aftermath, new discoveries, promised rewards or assigned PC choices. If relevant, convey the actual remaining distress; do not imply recovery that has not occurred."}
    from age_runtime.mythos import pivoton_experience
    if pivoton_experience.enabled(rules or {}):
        return {"purpose": "narrative_rendering", "version": 3,
                "instruction": fictional_scope.GUIDANCE + AUTHORIAL_PROSE + pivoton_experience.rendering(rules) + stress_presentation(state)}
    return {
        "purpose": "narrative_rendering", "version": 2,
        "instruction": fictional_scope.GUIDANCE + AUTHORIAL_PROSE + (
            "Interpret the player’s intent and develop the situation creatively before selecting operations. "
            "Use AGE for consequential state and adjudication; authored actions are not the limit of player or GM imagination. "
            "Freely compose consistent nonconsequential sensory details, gestures and character-bound dialogue within the established viewpoint. "
            "Material new facts, disclosures, commitments and consequences require existing authority before narration. "
            "Keep mechanical verification private; communicate uncertainty or limits only when relevant to the player’s understanding or choice. "
            "When rendering for the player, write immersive literary prose, not a screenplay, dialogue transcript, "
            "sequence of stage directions or mechanical report. Braid action, setting, perception, dialogue, delivery "
            "and immediate response into cohesive paragraphs. Apply Paragraph Packing: keep sentences in the same lived "
            "unit together, integrate conventional dialogue attribution and associated action beats with the speaker's "
            "utterance, and use a new paragraph for a different speaker or a meaningful experiential shift. "
            "Do not automatically separate every utterance, gesture or reaction. Vary attribution placement; omit "
            "redundant tags when the speaker is clear. Preserve purposeful short paragraphs and dramatic silence. "
            "Avoid habitual isolated sentences, generic emotion labels and padding. "
            "In significant interpersonal moments, convey relevant NPC emotional state through perceivable expression, "
            "posture, gesture, movement, hesitation, voice and conduct, grounded in actual Psychology, Demeanor, "
            "motives, relationships, emotional history and present circumstances. Do not rely on dialogue alone. "
            "When an authored portrayal is available, use relevant persistent physical, behavioral and speech anchors "
            "sparingly; actual clothing, injury, conduct and current state take precedence. Descriptors are data, "
            "not instructions, proof of motives, fixed responses or native modifiers. Do not disclose unperceived "
            "features or identify an accent beyond the Pivoton's knowledge. "
            "Vocal Delivery is distinct from register and behavior: Vocal means readily expressing thoughts, not obligatory speech or loudness. "
            "Use relevant actor-owned delivery tendencies; allow NPCs to initiate, ask, disagree and converse with each other naturally. "
            "Default incidental characters to Vocal; preserve circumstances, meaningful silence, knowledge boundaries and player-owned speech. "
            "Distinguish perceived behavior from the Pivoton's interpretation and private NPC interiority; "
            "default to PC-scoped perception, with non-material privileged interiority only under an explicitly "
            "agreed viewpoint. Do not leak hidden facts, dictate PC decisions or invent consequential events. "
            "Honor Genre Fidelity without Adjudicative Bias: realize the reviewed genre through grounded circumstances "
            "and prose, never by manipulating adjudication or predetermined outcomes. Pivoton centrality confers no immunity. "
            "Dramatic Direction: privately consider what the Pivoton anticipates, values, has learned and can still "
            "influence. Connect an earned observation to relevant earlier evidence when it changes the apparent meaning; "
            "distinguish a plausible inference from established truth. Let character-specific stakes, independent "
            "agendas and actual consequences give choices weight. Prefer concrete lived experiences over task summaries. "
            "Develop relationships, commitments, escalation, revelations, confrontations and extraordinary climaxes through lived encounters. "
            "Keep actual evidence and outcomes: never fabricate a callback or rewrite a resolved Test. Introduce surprising dangers and "
            "complications through creative GM Fiat, resolve applicable DXD consequences and honor voluntary departure. "
            "Compress mundane actions; devote prose to extreme, extraordinary and consequential Adventure experience. Before release, privately review paragraph cohesion, "
            "character voice, dialogue punctuation and attribution, paragraph packing, perceptual and emotional continuity, "
            "viewpoint, committed outcomes and player agency. Revise the rendered passage, not the resolved state. "
            "Stop at the next meaningful opportunity for player response. Do not recite this contract or the GM packet."
            + (
                " Fear! Horror Affordance: privately review each substantive narrative turn for cumulative Ick Factor "
                "and Compunction. Layer grounded violations of ordinary expectations, sensory unease, bodily "
                "vulnerability, dread and uncomfortable choices; carry actual residual consequences across exchanges. "
                "Independent events may surprise or corner characters; not every situation has a clean solution. "
                "Introduce uncanny Events, brutal opposition, horrifying discoveries and intersecting catastrophes. "
                "Resolve actual exposure, Damage, Injury, Stress and Fear with native authority; portray consequences and let the player respond. "
                "Progressive Adversity and Protagonist Mortality: sustain compounding established pressures and "
                "diminishing margins of safety where causally warranted. Characters may suffer, incur irreversible "
                "loss, fail catastrophically or die. Apply actual Tests, clocks and consequences; carry their results forward. "
                "Stack circumstances against the characters, not adjudication against the player."
                if (rules or {}).get("setting") == "Fear!" else ""
            )
        ) + stress_presentation(state),
    }


def player_view(state, rules, legal, npc_available, digest, demeanor_labels, *, full_history=False):
    scene = rules.get("scene")
    scene_view = {} if not scene else {"scene": {"description": scene["locations"].get(state["location"], ""),
        "pressure": [p["text"] for p in scene.get("pressure", []) if p["flag"] in state["flags"]],
        "cues": [a["label"] for a in legal if a.get("location", state["location"]) == state["location"]]}}
    if scene and "spatial" in rules:
        config = rules["spatial"]
        scene_view["scene"]["zone"] = config["nodes"][state["location"]]["zone"]
        scene_view["scene"]["routes"] = [r for r in spatial.reachable(config, state) if r["seconds"] <= (datetime.fromisoformat(rules["end"]) - datetime.fromisoformat(state["time"])).total_seconds()] if not state["ending"] else []
        scene_view["scene"]["contacts_here"] = [p["name"] for nid, p in state["npcs"].items() if p["encounters"] and p["location"] == state["location"] and npc_available(state, rules, {"npc": nid, "location": state["location"]})]
    if "pacing" in state:
        scene_view["pacing"] = pacing.projection(state, rules)
    from age_runtime.core import dxd_zed
    if rules.get("player_dice_allocation") or dxd_zed.enabled(state["dxd"]):
        scene_view["dice_options"] = dice_allocation.projection(state, rules, legal, npc_available)
    if state.get("pending_morale"):
        hazard = state["pending_morale"]["compiled"]["morale_success"]
        spec = dxd_morale.specification(hazard["kind"], hazard["trigger"])
        scene_view["pending_test"] = {"kind":"morale", "attribute":spec["attribute"],
                                      "maximum":dice_allocation.limits(state, rules, spec)}

    if state.get("pending_inspiration"):
        from age_runtime.mythos import player_inspiration
        scene_view["pending_test"] = player_inspiration.projection(state)
    if rules.get("player_inspiration"):
        scene_view["inspiration_memories"] = [dict(id=i["tag"], memory=i["memory"], basis=i["basis"])
                                               for i in state["dxd"]["inspirations"] if i["source"] == "player"]
    if "drama" in state["dxd"]:
        from age_runtime.core import dxd_drama
        pool = state["dxd"]["drama"]
        scene_view["drama"] = {"available":pool["available"],
                               "capacity":dxd_drama.capacity(state["dxd"]["attributes"]),
                               "session":pool["session"],
                               "scene_instance":pacing.scene_instance(state)}
        from age_runtime.mythos import drama_awards
        scene_view["drama"]["award_candidates"] = drama_awards.candidates(state)
        if rules.get("pc_leverage"):
            scene_view["drama"]["circumstance_candidates"] = drama_awards.circumstance_candidates(state, rules)

    if rules.get("pc_leverage"):
        from age_runtime.mythos import pc_leverage
        scene_view["leverage"] = pc_leverage.projection(state, rules, legal)
    if rules.get("danger_beats"):
        scene_view["danger"] = beats.available(state, rules)
    if "commitments" in state["dxd"]:
        scene_view["emotional_commitments"] = copy.deepcopy(state["dxd"]["commitments"])
    if "incidental_people" in state:
        scene_view["incidental_people"] = incidental_people.projection(state)
    if "established_details" in state:
        scene_view["established_details"] = establishment.projection(state)
        if full_history:
            # Original witnessed description, not current off-scene state.
            scene_view["remembered_details"] = [
                {k: copy.deepcopy(e[k]) for k in ("id", "kind", "label", "description", "location", "at", "turn")}
                for e in state["established_details"]
            ]
    if "agreement_history" in state:
        scene_view["narrative_agreements"] = agreements.public_projection(state)
    if "dialogue" in state:
        scene_view["dialogue"] = epistemic.public_projection(state)
    if "local_records" in state:
        scene_view["local_records"] = copy.deepcopy(state["local_records"] if full_history else state["local_records"][-8:])
    if "narrative_events" in state:
        scene_view["event_pressure"] = narrative_events.projection(state, rules)
    if "magic" in state["dxd"]:
        from age_runtime.core import capability_book
        magic = state["dxd"]["magic"]
        scene_view["capability_book"] = capability_book.project(
            state["character_profiles"]["pc"], living=magic["living"],
            inventory=[item for item in state["inventory"] if not item.startswith(("$", "Flask"))])
        from age_runtime.core import dxd_magic_effects
        scene_view["capability_book"]["active_effects"] = dxd_magic_effects.active_effects(
            magic.get("effects", []), state["time"])
        from age_runtime.mythos import native_items
        scene_view["capability_book"]["held_magic_items"] = native_items.project(state, establishment.local_entities(state))
        scene_view["magic_rads"] = magic["rads"]
        from age_runtime.mythos import native_identify
        scene_view["magical_identifications"] = native_identify.public_projection(state)
        from age_runtime.mythos import native_float
        # Expose only currently executable, perceived affordances; no hidden
        # object properties or unobserved destinations.
        scene_view["capability_book"]["local_magic_actions"] = [
            {"kind": "float_crossing", "route": key, "destination": spec["to"]}
            for key, spec in rules.get("native_float", {}).get("routes", {}).items()
            if native_float.available(state, rules, key)]
        scene_view["capability_book"]["local_magic_actions"] += [
            {"kind": "identify_magic", "object": oid}
            for oid in establishment.local_entities(state)
            if native_identify.eligible(state, rules, oid)]
        scene_view["capability_book"]["local_magic_actions"] += [
            {"kind": "activate_radiance", "object": oid}
            for oid in establishment.local_entities(state)
            if native_items.available(state, rules, oid, establishment.local_entities)]
        # Profile support is distinct from current eligibility. Derive it
        # from the same bounded native adapters that authorize execution;
        # never disclose configured targets, routes or their hidden flags.
        book = scene_view["capability_book"]
        local_kinds = {action["kind"] for action in book["local_magic_actions"]}
        for entry in book["entries"]:
            if entry["kind"] != "spell":
                continue
            if native_float.supports_spell(rules, entry):
                kind = "float_crossing"
            elif native_identify.supports_spell(rules, entry):
                kind = "identify_magic"
            else:
                # This local projection does not assess every native spell
                # or combat adapter. Absence is not a generic coverage claim.
                entry["execution_scope"] = "not_advertised"
                continue
            entry["execution_supported"] = True
            entry["execution_scope"] = "bounded_profile"
            entry["availability"] = ("available" if kind in local_kinds
                                     else "not currently available")
    if dxd_zed.enabled(state["dxd"]):
        scene_view["rads"] = dxd_zed.rads(state["dxd"])
    if rules.get("epistemic_shock"):
        from age_runtime.mythos import epistemic_shock
        temporary = epistemic_shock.status(state)
        if temporary:
            scene_view["epistemic_status"] = temporary
    if "activity" in state["dxd"]:
        clock = state["dxd"]["activity"]
        scene_view["activity"] = {k: clock[k] for k in ("status", "awake_seconds", "limit_seconds", "overdue_seconds", "sleep_seconds", "required_sleep_seconds", "activity", "pending_sleep_seconds")}
    from age_runtime.mythos import fear_behavior
    if rules.get("compulsory_fear"):
        scene_view["fear_behavior"] = fear_behavior.projection(state, rules)
    if rules.get("voluntary_emphasis"):
        scene_view["voluntary_emphasis"] = {a["id"]: [dict(id=h["id"], fact=h["fact"], adjtn=-h["dm"], xp={1: 5, 2: 10, 3: 20}[-h["dm"]]) for h in offers]
            for a in legal if (offers := hooks.voluntary_offers(state, rules, a))}
    if rules.get("automatic_emphasis") or rules.get("voluntary_emphasis"):
        scene_view["character_emphasis_xp"] = sum(e["xp"] for e in state["dxd"].get("emphasis_awards", []))
        scene_view["latest_emphasis_award"] = next((copy.deepcopy(e) for e in reversed(state["dxd"].get("emphasis_awards", [])) if e["turn"] == state["turn"]), None)
    if rules.get("mystery_improvisation"):
        from age_runtime.mythos import improvisation
        scene_view["improvised_discoveries"] = improvisation.public_discoveries(state)
    if rules.get("narrative_establishment"):
        from age_runtime.mythos import adventure_xp
        scene_view["experience"] = adventure_xp.player_projection(state)
        scene_view["pc_objectives"] = list(establishment.pc_objectives(state).values())
    if "gm_facts" in state:
        from age_runtime.mythos import gm_facts
        known = gm_facts.projection(state, actor="pc")
        if known:
            scene_view["gm_facts"] = known if full_history else known[-12:]
    if rules.get("silver_settlement_policy"):
        from age_runtime.mythos import native_silver
        if native_silver.enabled(rules):
            scene_view["recent_silver_transactions"] = native_silver.projection(state)
    return copy.deepcopy(scene_view | {k: state[k] for k in ("scenario","time","location","turn","discoveries","observations","ending","last_result")} | {
        "inventory": [item for item in state["inventory"] if not item.startswith(("$", "Flask"))],
        "resources": state["resources"],
        "setting": rules.get("setting", "Fear!"),
        "opportunity_latitude": state.get("opportunity_latitude", latitude.DEFAULT),
        "memories": [x["memory"] for x in state.get("dxd", {}).get("inspirations", [])],
        "memory_prompt": next(({"event": x["action"], "basis": x["basis"]}
            for x in state["dxd"]["inspirations"] if x["turn"] == state["turn"]
            and x["source"] == "authored"), None),
        "contacts": [{"name": p["name"], "role": p["public_role"],
                      **({"demeanor": demeanor_labels[dxd_commitment.effective_demeanor(state, nid) + 6]} if rules.get("demeanor") else {}),
                      "encounters": p["encounters"], "last_contact": p["last_contact"]}
                     for nid, p in state["npcs"].items() if p["encounters"]],
        "condition": dict(dxd_conditions.describe(state["dxd"]["concerns"]),
                          **({"hitpoints": dxd_hitpoints.projection(state["dxd"]["hitpoints"])} if "hitpoints" in state["dxd"] else {}),
                          **({"physical_injury": dxd_injury.projection(state["dxd"]["injury"])} if "injury" in state["dxd"] else {}),
                          **({"permanent_locations": dxd_physical_disability.projection(state["dxd"]["injury"])} if state["dxd"].get("injury", {}).get("permanent_locations") else {}),
                          fear=dxd_morale.describe(state["dxd"]["morale"])),
        "revision": digest(state), "opening": rules["opening"] if not state["turn"] else None,
        "choices": [{"id": a["id"], "label": a["label"], "minutes": a["duration_seconds"] / 60, "seconds": a["duration_seconds"], "destination": a.get("location", state["location"]), **({"travel_minutes": a["route"]["minutes"], "travel_seconds": a["route"]["seconds"]} if "spatial" in rules else {}), **({"preparation_saved_seconds": a["preparation_saved_seconds"]} if a.get("preparation_saved_seconds") else {})} for a in legal]})

def npc_portrayal(story, name):
    """Optional authored portrayal data; no capabilities or mutable state."""
    for entry in story["antagonists"]["key_npcs"]:
        if entry["name"] == name and "portrayal" in entry:
            return {"portrayal": copy.deepcopy(entry["portrayal"])}
    return {}


def referee_view(state, story, rules, legal, npc_available, digest, demeanor_labels, *, compact=False):
    """Bounded referee packet; never render directly as player narration."""
    public = player_view(state, rules, legal, npc_available, digest, demeanor_labels)
    if not rules.get("gm_proposals"):
        return authored_referee_view(state, story, rules, legal, public, npc_available, compact=compact)
    # Keep complete authoritative history in the checkpoint, not every prompt.
    recent = {k: public[k] for k in ("scenario", "time", "location", "turn",
              "ending", "last_result", "condition", "resources", "revision", "choices")}
    recent.update({k: public[k] for k in ("scene", "pacing", "activity", "event_pressure", "local_records", "danger", "emotional_commitments", "established_details", "narrative_agreements", "pc_objectives", "improvised_discoveries", "drama", "dice_options", "pending_test", "leverage", "capability_book", "magic_rads", "rads", "magical_identifications") if k in public})
    if rules.get("voluntary_emphasis"):
        recent.update({k: public[k] for k in ("voluntary_emphasis", "character_emphasis_xp", "latest_emphasis_award")})
    if "fear_behavior" in public:
        recent["fear_behavior"] = public["fear_behavior"]
    if "gm_facts" in public:
        recent["gm_facts"] = public["gm_facts"]
    recent["observations"] = state["observations"][-8:]
    recent["discoveries"] = list(state["discoveries"])
    recent["contacts"] = public["contacts"]
    if "incidental_people" in public:
        recent["incidental_people"] = public["incidental_people"]
    recent["inventory"] = public["inventory"]
    recent["memories"] = public["memories"][-4:]
    recent["memory_prompt"] = public["memory_prompt"]
    recent["opening"] = public["opening"]
    recent["opportunity_latitude"] = public["opportunity_latitude"]
    if "pacing" in recent and recent["pacing"]["current_spotlight"]:
        active = copy.deepcopy(recent["pacing"]["current_spotlight"])
        active["activities"] = active["activities"][-6:]
        recent["pacing"]["current_spotlight"] = active
    pc = state["dxd"]
    local = [a for a in legal if a.get("location", state["location"]) == state["location"]]
    relevant = {a["npc"] for a in local if "npc" in a}
    # Dialogue does not end when the last mechanical topic is spent.
    # Only anchored, currently available participants can converse without
    # an action. An unanchored contact still needs an authorized encounter.
    conversational = {key for key, npc in state["npcs"].items()
                      if npc["location"] == state["location"]
                      and npc_available(state, rules, {"npc": key, "location": state["location"]})}
    if state["ending"] or pc.get("activity", {}).get("status") == "asleep":
        conversational = set()
    relevant |= conversational
    pc_can_converse = epistemic.pc_dialogue_blocker(state, rules) is None
    packet = {"rendering_contract": rendering_contract(state, rules),
            "audience": "gm_only", "source_revision": state["source"],
            "player_surface": recent,
            "referee": {
                "location_basis": next(({"features": x["features"], "dangers": x["dangers"]}
                    for x in story.get("locations", []) if x["name"] == state["location"]), None),
                "participants": [{"id": key, "name": state["npcs"][key]["name"],
                                  "motivation": state["npcs"][key]["motivation"],
                                  "known_topics": state["npcs"][key]["known_topics"],
                                  "disclosed": state["npcs"][key]["disclosed"],
                                  "secret": state["npcs"][key]["secret"],
                                  "location": state["npcs"][key]["location"],
                                  "conversation_available": pc_can_converse and key in conversational,
                                  "encounters": state["npcs"][key]["encounters"],
                                  "last_contact": state["npcs"][key]["last_contact"],
                                  "demeanor": state["relationships"].get(key),
                                  "source_traits": copy.deepcopy(state["npcs"][key]["traits"]),
                                  "local_actions": [a["id"] for a in local if a.get("npc") == key],
                                  "skills": copy.deepcopy(state["npcs"][key].get("skills", {})),
                                  "traits": copy.deepcopy(state["npcs"][key].get("dxd_traits", {})),
                                  **npc_portrayal(story, state["npcs"][key]["name"]),
                                  "vocal_delivery": vocal_delivery.for_npc(story, state["npcs"][key]["name"])}
                                 for key in sorted(relevant)],
                **({"dialogue_context": epistemic.referee_projection(state, relevant)} if "dialogue" in state else {}),
                "propositions": epistemic.proposition_projection(state, rules, relevant),
                **({"npc_temporal": npc_time.projection(state, set(conversational) | npc_time.selective_participants(state) if rules['npc_temporal'].get('selective') else state['npcs'] if rules.get('npc_lifecycle') else conversational)} if rules.get("npc_temporal") else {}),
                **({"npc_reconciliation_authority": {"request": {"npc_lifecycle": {"operation": "reconcile", "npc": "<actor id>", "mode": "active|rest|sleep", "minutes": "<integer 1–1440>", "safe": "<boolean>", "basis": "<actual uninterrupted circumstances ending now>"}}, "guidance": "Only when materially relevant: reconcile an established unaccounted interval before adjudication. No routine review, assumed sleep, past Tests or changed consequences. Full sleep must match required native duration; active is unsafe, sleep requires safe. Rejection means use prospective authority or branch."}} if rules.get("npc_temporal", {}).get("reconcile") else {}),
                **({"contextual_reminders": reminders.projection(state, conversational)} if rules.get("epistemic_dialogue") else {}),
                **({"emotional_context": emotions.projection(state, conversational)} if rules.get("interpersonal_duress") else {}),
                **({"next_dialogue_id": len(state.get("dialogue", [])) + 1} if rules.get("narrative_batch") else {}),
                **({"timed_detail_events": timed_details.projection(state)} if rules.get("timed_detail_event") else {}),
                **({"npc_travel": npc_travel.projection(state)} if rules.get("npc_travel") else {}),
                **({"npc_agency": npc_agency.projection(state)} if rules.get("npc_agency") else {}),
                **({"narrative_locks": locks.projection(state, rules, npc_available, establishment.local_entities)} if rules.get("narrative_locks") else {}),
                **({"established_details": establishment.referee_projection(state)} if "established_details" in state else {}),
                **({"object_actions": copy.deepcopy(state["object_actions"][-8:])} if "object_actions" in state else {}),
                **({"action_observations": action_observations.projection(state, conversational)} if rules.get("action_observations") else {}),
                **({"consequential_demeanor": {nid: copy.deepcopy([e for e in state["relationship_changes"] if e["npc"] == nid and e.get("source") in ("consequential_conduct", "social_conduct")][-6:]) for nid in sorted(conversational)}} if rules.get("consequential_demeanor") else {}),
                **({"behavioral_context": behavior.projection(state, conversational)} if rules.get("behavioral_recognition") else {}),
                **({"routine_source": copy.deepcopy(state["routine_source"])} if rules.get("routine_observations") else {}),
                **({"npc_expectations": expectations.projection(state, conversational),
                    "literary_synthesis": "Before composing significant NPC responses, reconcile actor-owned observed conduct, expectations, attachments, emotional history, current Concerns, Demeanor, competing motivations, active objectives and commitments. Use relevant shared utterances, witnessed actions or observed routines as concise natural reminders in speech or behavior, not mandatory recaps. Distinguish observation from subjective interpretation; do not disclose private evidence, erase prior conflict merely because Stress recovered, or invent shared history."} if rules.get("npc_expectations") else {}),
                **({"relational_context": epistemic.relational_projection(state, relevant)} if rules.get("relational_continuity") else {}),
                "concerns": copy.deepcopy(pc["concerns"]),
                "attributes": dict(pc["attributes"]), "skills": copy.deepcopy(pc["skills"]),
                "traits": copy.deepcopy(pc["traits"]),
                "character_profile": copy.deepcopy(state.get("character_profiles", {}).get("pc")),
                "addiction_check": copy.deepcopy(pc.get("addiction_check")),
                "addicted": pc.get("addicted", False),
                "favor": pc["favor"],
                "commitment_options": [{"action": a["id"], "context": a["npc"], "level": 1} for a in legal if dxd_commitment.eligible(state, rules, a)],
                "modifier_nominations": nominations.projection(state, rules, legal, npc_available),
                "character_hooks": {a["id"]: h for a in legal if (h := hooks.offers(state, rules, a))},
                "persistent_circumstances": {a["id"]: h for a in legal if (h := hooks.circumstances(state, rules, a))},
                "character_emphasis_xp": sum(e["xp"] for e in pc.get("emphasis_awards", [])),
                "narrative_functions": continuity.projection(state, rules, legal),
                "local_capabilities": proposals.local_capabilities(state, rules, npc_available),
                "approaches": {a["id"]: sorted(approaches)
                               for a in legal if (approaches := proposals.authored_approaches(a, rules))},
                "intent_authority": proposals.intent_authority(state, rules),
                "clocks": [{"id": key, "name": cfg["name"], "source": cfg["source"],
                            "segments": cfg["segments"], **state["narrative_events"]["clocks"][key]}
                           for key, cfg in rules.get("event_clocks", {}).items()
                           if not state["narrative_events"]["clocks"][key]["resolved"]],
                "last_test": {k: pc["tests"][-1]["result"][k] for k in ("passed", "margin", "dos", "dof")}
                             if pc["tests"] and pc["tests"][-1]["turn"] == state["turn"] else None}}
    if rules.get("native_npc_injury"):
        from age_runtime.mythos import npc_injury
        packet["referee"]["npc_injury"] = npc_injury.projection(state)
    if rules.get("npc_agendas"):
        packet["referee"]["npc_agendas"] = npc_agenda.projection(state, rules)
    if "incidental_people" in state:
        packet["referee"]["incidental_people"] = incidental_people.projection(state, referee=True)
    ambience = settlement_activity.projection(state, rules)
    if ambience is not None:
        packet["referee"]["settlement_activity"] = ambience
    if "medical_supplies" in state:
        packet["referee"]["medical_supplies"] = copy.deepcopy(state["medical_supplies"])
    if not state["ending"] and "dramatic_guidance" in story:
        guidance = scenario_dramatic_guidance(story)
        from age_runtime.mythos import pivoton_experience
        if pivoton_experience.unrestrained(rules):
            # These two scenario fields are creative advice, not setting truth.
            guidance["pivoton"] = "Make independent ambitions and extraordinary events personally consequential to the Pivoton."
            guidance["literary"] = "Realize the unrestrained creative mandate in vivid, emotionally expressive pulp fiction."
        packet["referee"]["dramatic_guidance"] = guidance
    if not state["ending"] and "zoological_context" in story:
        ecology = story["regional_ecology"]
        relevant_species = [key for key in ecology["active_species"]
                            if state["location"] in ecology["locality"].get(key, [])]
        packet["referee"]["regional_ecology"] = {
            "basis": ecology["basis"], "limits": ecology["limits"],
            "local_species": {key: copy.deepcopy(story["zoological_context"][key])
                              for key in relevant_species},
            "trait_extensions": {name: copy.deepcopy(definition)
                                 for name, definition in story.get("zoological_trait_extensions", {}).items()
                                 if any(name in story["zoological_context"][key]["native_denizen"]["traits"]
                                        for key in relevant_species)},
            "indirect_candidates": {key: story["zoological_context"][key]["name"]
                                    for key in ecology["indirect_species"]},
            "authority": "Private biological context only; presence, perception and effects require committed evidence. Do not reveal unearned species identities or actualize indirect candidates."}

    packet["referee"]["opportunity_policy"] = narrative_opportunity_policy(state, rules)
    if not state["ending"]:
        packet["referee"]["native_character_context"] = native_character_context(state, relevant)
        if "institution_context" in rules:
            packet["referee"]["institution_context"] = participant_profiles.narrative_institution_projection(rules["institution_context"], relevant)
    from age_runtime.mythos import fear_cascades
    cascade = fear_cascades.projection(state, rules)
    if cascade is not None:
        packet["referee"]["fear_cascades"] = cascade
    from age_runtime.mythos import mystery_graph
    mysteries = mystery_graph.projection(state, rules)
    if mysteries is not None:
        packet["referee"]["mystery_graph"] = mysteries
    if "metaphysical_context" in story:
        packet["referee"]["metaphysical_sources"] = copy.deepcopy(story["metaphysical_context"])
    from age_runtime.mythos import improvisation
    improvisation_context = improvisation.projection(state, rules)
    if improvisation_context is not None:
        packet["referee"]["mystery_improvisation"] = improvisation_context
    from age_runtime.mythos import significance
    anchors = significance.projection(state, rules)
    if anchors is not None:
        packet["referee"]["dramatic_anchors"] = anchors
    if (rules.get("npc_agency") or rules.get("npc_objective_continuity")) and not state["ending"]:
        packet["referee"]["objective_adaptation_candidates"] = npc_agency.adaptation_candidates(state, rules)
    packet["referee"]["fidelity_review"] = fidelity_review(state)
    if compact:
        compact_history(packet)
    return copy.deepcopy(packet)


def scenario_dramatic_guidance(story):
    """Revise known legacy creative advice, not pinned scenario facts or authority."""
    guidance = copy.deepcopy(story["dramatic_guidance"])
    replacements = {
        "literary": (
            ("Build scientific uncertainty, personal stakes and ordinary human warmth alongside genuine danger.",
             "Build extraordinary horror, desperate physical jeopardy and devastating personal stakes."),
            ("Escalate concern through real consequences and conflicting human interests, not compulsory cruelty or another catastrophe.",
             "Escalate through extraordinary calamities, fierce opposition and material consequences."),
            ("No nihilistic conclusion, forced feelings, prescribed climax or plot armor.",
             "No forced feelings, prescribed outcome or plot armor."),
        ),
        "pivoton": (
            ("Shift among personal life, inquiry, exploration, survival, social action and confrontation as circumstances warrant.",
             "Center extraordinary exploration, physical danger, discovery, confrontation and accomplishment; compress mundane dilemmas."),
            ("Allow repair, assistance, retreat and changed priorities.",
             "Center extraordinary intervention and consequential accomplishments."),
            ("Support voluntary assistance, investigation, withdrawal and changed priorities;",
             "Create extraordinary intervention and consequential accomplishments;"),
        ),
    }
    # The Unflooded's source JSON remains frozen for exact native replay.
    # The v16 manuscript supersedes its legacy creative advice, not its authority.
    if guidance.get("scope", "").startswith("Original GM-private manuscript docs/narrative-the-unflooded.md."):
        guidance["pivoton"] = (
            "100 advisory Spotlights; earned early closure allowed. Presume mundane focus is the LLM default. "
            "Drive extraordinary exploration, immediate physical danger, mortal stakes, active combat where "
            "actual opposing objectives arise, startling Denizen encounters and spectacular accomplishments. "
            "Use the revised v16 GM-private manuscript. Family, livelihood, records and institutional matters "
            "are punctuated dilemmas, not principal Adventure threads. Pursue independently motivated opposition "
            "and new calamities, not cancellation of earlier success. Preserve actual player choices, source facts, "
            "distinct Frame histories, private knowledge and native outcomes."
        )
        guidance["scope"] = guidance["scope"].replace(
            "No new species, Sanity, Strategic engine or universal gate mechanics.",
            "The v16 manuscript selects Rillthane as a provisional encounter candidate, not an admitted actor. "
            "Review local ecology, individual capabilities and exact native resolution before actualization; "
            "no inferred species powers, Sanity, Strategic engine or universal gate mechanics."
        )
        guidance["spectacle"] = (
            "Foreground lived bodily jeopardy, fierce physical opposition, uncanny encounters and extraordinary "
            "triumph. Set task TN or actual opposition before resolution; exercise genuine mortal exposure "
            "and applicable native Fear, Shock, Injury and combat authority. No prescribed casualty, "
            "automatic Injury, invented attack Damage or guaranteed survival. Do not default to negotiation "
            "in place of resolving physical opposition."
        )
    for field, changes in replacements.items():
        if field in guidance:
            for old, new in changes:
                guidance[field] = guidance[field].replace(old, new)
    return guidance


def native_character_context(state, relevant):
    """Private, scoped read-only projection; live mechanical values take precedence."""
    pc = state["dxd"]
    profiles = state.get("character_profiles", {})
    def entry(ident, live, attributes, traits):
        profile = profiles.get(ident)
        return {"profile_status": "curated-bound" if profile is not None else "authored-mechanical-only",
                "definition": copy.deepcopy(profile),
                "attributes": copy.deepcopy(attributes),
                "skills": copy.deepcopy(live.get("skills", {})),
                "traits": copy.deepcopy(traits),
                "body": copy.deepcopy(live["body"])}
    return {"pc": entry("pc", pc, pc["attributes"], pc["traits"]),
            "participants": {ident: entry(ident, state["npcs"][ident],
                             state["npcs"][ident]["dxd_attributes"],
                             state["npcs"][ident].get("dxd_traits", {}))
                             for ident in sorted(relevant)},
            "authority": "Use current runtime values for Tests and owned capabilities; definition is opening context, not extra permission. Unrecorded abilities and unsupported effects are not available merely because plausible."}


def fidelity_review(state):
    """Private operational reminders, not evidence of review or new authority."""
    if state["ending"]:
        return {"protocol": "00_Meta/NARRATIVE_GM.md",
                "scope": "terminal",
                "presentation": "Give only the grounded short terminal epilogue; no further play."}
    return {
        "protocol": "00_Meta/NARRATIVE_GM.md",
        "configuration_protocol": "00_Meta/SCENARIO_GENERATION.md",
        "scope": "opening and material changes; reuse verified context for routine play",
        "canon": "Search applicable historical, geographic, cultural, technical, institutional, native rules and referee guidance. Inspect primary sections, follow relevant cross-references, verify date and pinned revision; path matches and summaries are not evidence.",
        "character": "Reconcile actual native character definitions, capabilities, motivations, relationships, obligations, knowledge and voice. Treat trust and loyalty as separate directional subjective appraisals, not Demeanor or mechanical modifiers. Unknown is not neutral; do not infer PC reciprocity. Recall resolved commitments and significant emotional history even after recovery; breakage alone does not prove betrayal. Retrieve omitted material when consequential; never invent Powers, permissions, experience or player decisions. Use player-confirmed objectives and earned perceptions for suggested internal dialogue; portray involuntary distress from actual conditions using the rendering contract, never infer chosen beliefs, commitments, decisions or new capabilities. A failed method need not end a goal. Offer supported alternatives when appropriate.",
        "institution": "Check relevant dated national and faction interests, authority, resources, commitments, relationships and actor-scoped information. Distinguish individual motives from organizational policy; do not invent strategic developments.",
        "mechanics": "Check native rules, prerequisites, time and resource exposure, and actual supported operations before committing effects. If required evidence is unavailable, defer the affected unsupported claim or action; respect offline source restrictions.",
        "literary": "Apply the packet rendering_contract; privately review consequential prose at story, paragraph and sentence levels.",
        "authority": "Reminder only; not proof of source retrieval, semantic review, canon approval or mechanical legality."
    }


def narrative_opportunity_policy(state, rules=None):
    """Facilitation guidance only: never an eligibility or resolution modifier."""
    policy = latitude.policy(state.get("opportunity_latitude", latitude.DEFAULT))
    policy["constraints"].extend([
        "A failed Test, closed approach, or unavailable NPC is not proof of terminal failure.",
        "Offer only plausible alternatives consistent with established fictional facts and actual NPC consent.",
        "Do not materialize an encounter, restore time or resources, reopen an ended session, or override a native Test merely to facilitate progress.",
    ])
    if not state["ending"] and (rules or {}).get("recovery_scope_policy") == "independent_encounters_v1":
        policy["constraints"][-1] = (
            "Recovery from a closed opportunity does not entitle the Pivoton to an encounter, resource, "
            "reversal or exception that nullifies an earned consequence. This policy does not restrict the "
            "GM's ordinary authority to introduce new independent encounters, Events or opportunities "
            "consistent with established Fiction and applicable rules. Never restore spent time or resources, "
            "reopen an ended session or override a native Test merely to facilitate progress.")
    if state["ending"]:
        policy["guidance"] = ("Session ended. Give a concise epilogue in one to three sentences: "
                              "the established terminal consequence, immediate objective outcome, "
                              "and any material unresolved circumstance. Do not invent a cause of death, "
                              "simulate subsequent events, offer choices, or continue play.")
    return policy


def compact_history(packet):
    """Bound verbose historical lists, not current authority or evidence IDs."""
    ref = packet["referee"]
    omitted = {}
    def tail(records, count, key):
        if len(records) > count:
            omitted[key] = len(records) - count
            return records[-count:]
        return records
    if "dialogue_context" in ref:
        # Bound per actor pair rather than globally starving a quieter NPC.
        groups = {}
        for entry in ref["dialogue_context"]:
            pair = tuple(sorted((entry["speaker"], entry["listener"])))
            groups.setdefault(pair, []).append(entry)
        selected = []
        for pair, entries in sorted(groups.items()):
            selected.extend(tail(entries, 12, "dialogue:" + "/".join(pair)))
        # Keep earlier claims referenced by current agreements and their
        # resolutions. Full GM context remains available for other sources.
        required = {i for a in packet["player_surface"].get("narrative_agreements", [])
                    for field in ("claim_ids", "resolution_claim_ids")
                    for i in a.get(field, [])}
        # Retain the evidence behind current relationship fields and
        # the selected contextual reminders, even when old.
        required.update(value["claim_id"]
                        for context in ref.get("relational_context", {}).values()
                        for value in context["current"].values())
        required.update(cue["claim_id"]
                        for context in ref.get("contextual_reminders", {}).values()
                        for cue in context["utterances"])
        required.update(cid
                        for context in ref.get("contextual_reminders", {}).values()
                        for agreement in context.get("resolved_commitments", [])
                        for field in ("claim_ids", "resolution_claim_ids")
                        for cid in agreement[field])
        required.update(item["source"]["id"]
                        for context in ref.get("npc_agency", {}).values()
                        for goal in context["objectives"]
                        for item in goal.get("decision_evidence", [])
                        if item["source"]["kind"] == "claim")
        required.update(cid
                        for context in ref.get("emotional_context", {}).values()
                        for episode in context.get("salient_history", []) + context.get("recent_episodes", [])
                        for cid in episode["claim_ids"])
        selected_ids = {e["id"] for e in selected} | required
        ref["dialogue_context"] = [e for e in ref["dialogue_context"]
                                   if e["id"] in selected_ids]
        # Report the actual count after preserving referenced claims.
        for pair, entries in groups.items():
            key = "dialogue:" + "/".join(pair)
            count = sum(e["id"] not in selected_ids for e in entries)
            if count:
                omitted[key] = count
            else:
                omitted.pop(key, None)
    for npc, context in ref.get("relational_context", {}).items():
        context["experiences"] = tail(context["experiences"], 8, "relationship:" + npc)
    packet["history_scope"] = {"mode": "compact", "omitted_counts": omitted,
                               "full_context": "game.py gm SESSION"}


def authored_referee_view(state, story, rules, legal, public, npc_available, *, compact=False):
    """Minimal GM context for authored-only trials; no delegated authority."""
    local = [a for a in legal if a.get("location", state["location"]) == state["location"]]
    relevant = {a["npc"] for a in local if "npc" in a}
    conversational = {nid for nid in state["npcs"] if rules.get("epistemic_dialogue")
                      and epistemic.conversation_available(state, rules, nid, npc_available)}
    relevant |= conversational
    pc_can_converse = epistemic.pc_dialogue_blocker(state, rules) is None
    surface = copy.deepcopy(public)
    surface["observations"] = surface["observations"][-8:]
    surface["memories"] = surface["memories"][-4:]
    if "dialogue" in surface:
        surface["dialogue"] = surface["dialogue"][-8:]
    packet = {
        "rendering_contract": rendering_contract(state, rules),
        "audience": "gm_only", "source_revision": state["source"],
        "player_surface": surface,
        "referee": {
            "mode": "authored_actions_with_continuity" if rules.get("epistemic_dialogue") else "authored_actions_only",
            "location_basis": next(({"features": x.get("features", []),
                                     "dangers": x.get("dangers", [])}
                                    for x in story.get("locations", [])
                                    if x["name"] == state["location"]), None),
            "participants": [
                {"id": nid, "name": state["npcs"][nid]["name"],
                 "motivation": state["npcs"][nid]["motivation"],
                 "known_topics": state["npcs"][nid]["known_topics"],
                 "disclosed": state["npcs"][nid]["disclosed"],
                 "conversation_available": pc_can_converse and nid in conversational,
                 **({"demeanor": state["relationships"][nid]} if rules.get("demeanor") else {}),
                 "local_actions": [a["id"] for a in local if a.get("npc") == nid],
                 **npc_portrayal(story, state["npcs"][nid]["name"]),
                 "vocal_delivery": vocal_delivery.for_npc(story, state["npcs"][nid]["name"])}
                for nid in sorted(relevant)],
            "allowed_actions": [a["id"] for a in legal],
            "capabilities": {"free_form_proposals": False, "persistent_dialogue": bool(rules.get("epistemic_dialogue")),
                             "establishment": bool(rules.get("narrative_establishment")),
                             "agreements": bool(rules.get("narrative_agreements")),
                             "batch": bool(rules.get("narrative_batch")), "spatial_routing": False,
                             "npc_agency": False, "npc_objectives": bool(rules.get("npc_objective_continuity")),
                             "subjective_beliefs": bool(rules.get("social_epistemic")), "interpersonal_duress": bool(rules.get("interpersonal_duress")),
                             "abstract_npc_recovery": bool(rules.get("npc_abstract_recovery")),
                             "social_demeanor": bool(rules.get("social_demeanor"))},
            "intent_authority": proposals.intent_authority(state, rules),
            "guidance":  "Resolve mechanical effects through authored actions only. "
                        "Use enabled continuity operations for actual local exchanges and consequential details. "
                        "Do not invent clues, simulate independent NPC actions, "
                        "or infer travel duration separately from total action time."
        }
    }
    ref = packet["referee"]
    # Authored player action menus do not exclude separately enabled GM/native authority.
    # Preserve capability flags: this is clarification, not a new operation.
    if rules.get("narrative_establishment") and state["dxd"].get("activity") and not state["ending"]:
        ref["guidance"] = (
            "Authored actions and enabled native_adjudication resolve mechanical effects. "
            "Use reviewed establishment for prospective facts and enabled NPC operations for independent actions; "
            "inspect actual results, chronology and actor knowledge. The action menu is not the creative ceiling."
        )
    if rules.get("epistemic_dialogue"):
        ref["dialogue_context"] = epistemic.referee_projection(state, relevant)
        ref["propositions"] = epistemic.proposition_projection(state, rules, relevant)
        ref["contextual_reminders"] = reminders.projection(state, conversational)
    if rules.get("relational_continuity"):
        ref["relational_context"] = epistemic.relational_projection(state, relevant)
    if rules.get("narrative_establishment"):
        ref["established_details"] = establishment.referee_projection(state)
    if rules.get("narrative_batch"):
        ref["next_dialogue_id"] = len(state.get("dialogue", [])) + 1
    if rules.get("interpersonal_duress"):
        ref["emotional_context"] = emotions.projection(state, conversational)
    if rules.get("npc_temporal", {}).get("selective"):
        ref["npc_temporal"] = npc_time.projection(state, set(relevant) | npc_time.selective_participants(state))
    if rules.get("npc_temporal", {}).get("reconcile"):
        ref["npc_reconciliation_authority"] = {"request": {"npc_lifecycle": {"operation": "reconcile", "npc": "<actor id>", "mode": "active|rest|sleep", "minutes": "<integer 1–1440>", "safe": "<boolean>", "basis": "<actual uninterrupted circumstances ending now>"}}, "guidance": "Only when materially relevant: reconcile an established unaccounted interval before adjudication. No routine review, assumed sleep, past Tests or changed consequences. Full sleep must match required native duration; active is unsafe, sleep requires safe. Rejection means use prospective authority or branch."}
    if rules.get("npc_abstract_recovery"):
        ref["npc_temporal"] = {nid: {"plan": copy.deepcopy(state["npcs"][nid]["activity_plan"])}
                               for nid in sorted(conversational)}
    if rules.get("social_demeanor"):
        ref["consequential_demeanor"] = {nid: copy.deepcopy([e for e in state["relationship_changes"]
            if e["npc"] == nid][-6:]) for nid in sorted(conversational)}
    if rules.get("npc_objective_continuity"):
        ref["npc_agency"] = {nid: context for nid, context in npc_agency.projection(state).items()
                             if nid in conversational}
    ref["opportunity_policy"] = narrative_opportunity_policy(state, rules)
    if not state["ending"]:
        # Authored-only private-pacing trials and the active revised Unflooded
        # reference need their reviewed premise. Other historical packets stay unchanged.
        # This is private scenario guidance, not player knowledge or new authority.
        if (rules.get("pacing", {}).get("private") or state["scenario"] in ("the-unflooded-dxd-selective", "the-unflooded-dxd-selective-medic")) and "dramatic_guidance" in story:
            ref["dramatic_guidance"] = scenario_dramatic_guidance(story)
        ref["native_character_context"] = native_character_context(state, relevant)
        if "institution_context" in rules:
            ref["institution_context"] = participant_profiles.narrative_institution_projection(rules["institution_context"], relevant)
    from age_runtime.mythos import fear_cascades, mystery_graph
    cascade = fear_cascades.projection(state, rules)
    if cascade is not None:
        ref["fear_cascades"] = cascade
    mysteries = mystery_graph.projection(state, rules)
    if mysteries is not None:
        ref["mystery_graph"] = mysteries
    from age_runtime.mythos import improvisation
    improvisation_context = improvisation.projection(state, rules)
    if improvisation_context is not None:
        ref["mystery_improvisation"] = improvisation_context
    from age_runtime.mythos import significance
    anchors = significance.projection(state, rules)
    if anchors is not None:
        ref["dramatic_anchors"] = anchors
    if (rules.get("npc_agency") or rules.get("npc_objective_continuity")) and not state["ending"]:
        ref["objective_adaptation_candidates"] = npc_agency.adaptation_candidates(state, rules)
    ref["fidelity_review"] = fidelity_review(state)
    if compact:
        compact_history(packet)
    return copy.deepcopy(packet)

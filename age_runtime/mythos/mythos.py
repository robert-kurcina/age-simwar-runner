"""Bounded, replayable investigation trial. Not the full AIMythos ruleset."""
import copy
import hashlib
import json
from datetime import datetime, timedelta
from pathlib import Path
from age_runtime.core import opportunity_latitude as latitude
from age_runtime.core import participants as participant_profiles
from age_runtime.core.persistence import save
from age_runtime.mythos import projections, resolution, npc_agenda, settlement_activity, incidental_people, fear_behavior
from age_runtime.mythos import spatial, pacing, events as narrative_events, proposals, beats, continuity, nominations, hooks, epistemic, establishment, agreements, locks, timed_details, emotions, reminders, npc_time, action_observations, behavior, expectations, npc_travel, npc_agency, medical
from age_runtime.core import dxd_magic
from age_runtime.core import dxd, dxd_conditions, dxd_inspiration, dxd_character, dxd_modifiers, dxd_morale, dxd_psychology, dxd_commitment, dxd_context, dxd_progression, dxd_injury, dxd_hitpoints

ROOT = Path(__file__).resolve().parents[2] / "narrative" / "campaigns" / "mythos"
FRAMEWORK_ROOT = Path(__file__).resolve().parents[2] / "narrative" / "frameworks" / "mythos"

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def load(sid):
    from age_runtime.mythos import admission
    if admission.is_admitted(sid):
        return admission.load(sid)
    return _load_catalog(sid)


def effective_source(state):
    """Resolve committed prospective geography over the pinned base source."""
    from age_runtime.mythos import spatial_extension
    return spatial_extension.effective(state, *load(state["scenario"]))


def _load_catalog(sid):
    matches = [(root, s) for root in (ROOT, ROOT.parent / "sarna-len")
               if (root / "campaign.json").is_file()
               for s in read(root / "campaign.json")["scenarios"] if s["id"] == sid]
    if len(matches) != 1:
        raise ValueError("scenario is not yet executable or identity ambiguous")
    root, entry = matches[0]
    if not entry or entry["status"] != "trial":
        raise ValueError("scenario is not yet executable")
    story = read(root / entry["file"])["story_config"]
    if "regional_ecology" in story:
        ecology = story["regional_ecology"]
        # Only the bundled reviewed library is admissible. Include selected
        # definitions in the source digest so replay cannot silently rebind.
        library_path = "frameworks/mythos/fear-zoology.json"
        if ecology["library"] != library_path:
            raise ValueError("unsupported zoological library")
        # Resolve the reviewed logical identifier at its physical project location.
        library = read(FRAMEWORK_ROOT / "fear-zoology.json")
        ids = ecology["active_species"] + ecology["indirect_species"]
        if len(ids) != len(set(ids)) or not set(ids) <= set(library["species"]):
            raise ValueError("invalid regional species references")
        story["zoological_context"] = {key: library["species"][key] for key in ids}
        story["zoological_trait_extensions"] = library.get("trait_extensions", {})
        for key in ecology["active_species"]:
            profile = story["zoological_context"][key]["native_denizen"]
            attrs = profile["attributes"]
            if attrs is not None:
                expected = {name: None if value is None else dxd.denizen_attribute_dm(value)
                            for name, value in attrs.items()}
                if set(attrs) != set(dxd.ATTRIBUTES) or expected != profile["dms"]:
                    raise ValueError("invalid native denizen Attribute DMs")
                hp = max(1, 10 + sum(expected[name] for name in ("REF", "POW", "PRE", "MOV")))
                if hp != profile["calculated"]["hitpoints"]:
                    raise ValueError("invalid native denizen Hitpoints")
    rules = read(root / entry["rules"])
    if "selective_npc_temporal" in entry:
        if (entry["selective_npc_temporal"] is not True
                or not rules.get("npc_temporal") or not rules.get("activity")
                or not rules.get("narrative_establishment")):
            raise ValueError("invalid reviewed selective NPC temporal activation")
        rules["npc_temporal"].update(selective=True, reconcile=True)
        rules["npc_lifecycle"] = True
    if "spotlight_target" in entry:
        # Reviewed catalog pacing variant; no mutation of the original source.
        # The resolved budget participates in the existing source digest.
        target = entry["spotlight_target"]
        if type(target) is not int or target not in pacing.RECOMMENDED_BUDGETS or "pacing" not in rules:
            raise ValueError("invalid reviewed Spotlight target")
        rules["pacing"]["target_spotlights"] = target
    if "private_pacing" in entry:
        if entry["private_pacing"] is not True or "pacing" not in rules or "spotlight_target" in entry:
            raise ValueError("invalid private pacing profile")
        # The advisory allocation belongs exclusively to the private SQLite control plane.
        # Retain legacy source files; only the new catalog variants resolve without a target.
        rules["pacing"] = {"private": True}
        # Legacy authored guidance also contained an explicit allocation.
        guidance = story.get("dramatic_guidance", {})
        if isinstance(guidance.get("scope"), str):
            guidance["scope"] = guidance["scope"].removeprefix(
                "Original GM-private manuscript docs/narrative-the-unflooded.md. ")
        if isinstance(guidance.get("pivoton"), str):
            import re
            guidance["pivoton"] = re.sub(r"^\d+ advisory Spotlights; earned early closure allowed\. ",
                "Earned closure allowed. Ask AGE whether the Adventure is done. ", guidance["pivoton"])
    if "story_horizon" in entry:
        # Reviewed catalog-only profile; no live clock or source mutation.
        horizon = entry["story_horizon"]
        if (not isinstance(horizon, dict)
                or set(horizon) != {"advisory_end", "execution_end"}
                or horizon["advisory_end"] != rules["end"]
                or not rules.get("pacing") or not rules.get("activity")
                or not rules.get("bounded_waiting")):
            raise ValueError("invalid reviewed Story horizon")
        start = datetime.fromisoformat(rules["start"])
        advisory = datetime.fromisoformat(horizon["advisory_end"])
        end = datetime.fromisoformat(horizon["execution_end"])
        if not start < advisory < end <= start + timedelta(days=30):
            raise ValueError("invalid reviewed Story horizon bounds")
        rules["story_horizon"] = copy.deepcopy(horizon)
        rules["end"] = horizon["execution_end"]
        rules["ending_text"]["limit"] = (
            "This experimental Story has reached its execution limit; "
            "unresolved events remain unresolved.")
    if "epistemic_shock" in entry:
        if entry["epistemic_shock"] is not True or not rules.get("narrative_establishment") or not rules.get("activity"):
            raise ValueError("invalid reviewed Epistemic Shock activation")
        rules["epistemic_shock"] = True
    if "native_physical_activation" in entry:
        # Reviewed prospective PC-only profile. Do not rebind legacy checkpoints
        # or silently supply missing Bodypoint adjustments for other actors.
        activation = entry["native_physical_activation"]
        body = rules.get("dxd", {}).get("body_profiles", {}).get("pc")
        if (not isinstance(activation, dict)
                or set(activation) != {"pc_bodypoint_adjustment"}
                or type(activation["pc_bodypoint_adjustment"]) is not int
                or rules.get("resolution") != "dxd"
                or not rules.get("activity") or not rules.get("narrative_establishment")
                or not isinstance(body, dict) or "bodypoint_adjustment" in body
                or any(key in rules for key in ("native_injury", "native_injury_lifecycle", "native_hitpoints"))
                or entry.get("injury_accounting") != "cumulative_v1"):
            raise ValueError("invalid reviewed native physical activation")
        body["bodypoint_adjustment"] = activation["pc_bodypoint_adjustment"]
        rules.update(native_injury=True, native_injury_lifecycle=True, native_hitpoints=True)
    if "injury_accounting" in entry:
        if (entry["injury_accounting"] != "cumulative_v1"
                or not rules.get("native_injury") or not rules.get("native_injury_lifecycle")):
            raise ValueError("invalid reviewed Bodypoint accounting")
        rules["injury_accounting"] = entry["injury_accounting"]
    if "medical_treatment" in entry:
        if "medical_treatment" in rules:
            raise ValueError("duplicate reviewed Medic case")
        rules["medical_treatment"] = copy.deepcopy(entry["medical_treatment"])
        medical.validate_treatment(rules)
    if "clock_response_windows" in entry:
        if not rules.get("activity") or not rules.get("event_clocks"):
            raise ValueError("reviewed response windows require chronological activity and clocks")
        rules["clock_response_windows"] = copy.deepcopy(entry["clock_response_windows"])
    if "compulsory_fear" in entry:
        if not rules.get("activity") or not rules.get("spatial") or rules.get("resolution") != "dxd":
            raise ValueError("reviewed Fear behavior requires chronological DXD and spatial Safety")
        rules["compulsory_fear"] = copy.deepcopy(entry["compulsory_fear"])
    if "crucible_drives" in entry:
        if "crucible_drives" in rules:
            raise ValueError("duplicate Crucible opening drives")
        rules["crucible_drives"] = copy.deepcopy(entry["crucible_drives"])
    if "crucible_mobility" in entry:
        from age_runtime.mythos import crucible_drives
        crucible_drives.apply_mobility(rules, entry["crucible_mobility"])
    if "crucible_drive_policy" in entry:
        from age_runtime.mythos import crucible_drive
        crucible_drive.activate(rules, entry["crucible_drive_policy"])
    if "npc_crisis_responses" in entry:
        if "npc_crisis_responses" in rules:
            raise ValueError("duplicate NPC crisis response profile")
        rules["npc_crisis_responses"] = copy.deepcopy(entry["npc_crisis_responses"])
    if "standalone_pivoton_experience" in entry:
        # Explicit reviewed creative-only opt-in. No implied XP-driven NPC
        # policy or fabricated assignments; keep integrated profiles distinct.
        from age_runtime.mythos import pivoton_experience
        if (entry["standalone_pivoton_experience"] is not True
                or entry.get("pivoton_experience") != pivoton_experience.UNRESTRAINED_POLICY
                or any(k in rules for k in ("crucible_drives", "crucible_drive_policy", "npc_crisis_responses"))
                or not rules.get("narrative_establishment")):
            raise ValueError("invalid standalone Pivoton experience treatment")
    if "pivoton_experience" in entry:
        from age_runtime.mythos import pivoton_experience, crucible_drive
        if (entry["pivoton_experience"] not in pivoton_experience.POLICIES
                or "pivoton_experience" in rules
                or not (crucible_drive.enabled(rules) or entry.get("standalone_pivoton_experience") is True)):
            raise ValueError("invalid reviewed Pivoton experience treatment")
        rules["pivoton_experience"] = entry["pivoton_experience"]
    if "native_dxd_activation" in entry:
        # A reviewed catalog profile, not a user-provided overlay. The merged
        # rules are covered by the existing checkpoint source digest.
        activation = entry["native_dxd_activation"]
        required = {"drama_dice", "player_dice_allocation", "pending_morale_choice",
                    "voluntary_emphasis", "automatic_emphasis", "pc_leverage"}
        if (not isinstance(activation, dict) or set(activation) != required
                or any(activation[k] is not True for k in required - {"automatic_emphasis", "pc_leverage"})
                or activation["automatic_emphasis"] is not False
                or not isinstance(activation["pc_leverage"], dict)):
            raise ValueError("invalid reviewed native DXD activation")
        rules.update(copy.deepcopy(activation))
    if "session_resource_policy" in entry:
        # Prospective PC-only ordinary Sarna Len boundary. Pin the resolved
        # policy; do not infer Deity exceptions or migrate older checkpoints.
        from age_runtime.mythos import session_resources
        if "session_resource_policy" in rules:
            raise ValueError("duplicate reviewed session resource policy")
        rules["session_resource_policy"] = entry["session_resource_policy"]
        session_resources.validate(rules)
    if "hook_policy" in entry or "ad_hoc_character_hooks" in entry:
        if any(k in rules for k in ("hook_policy", "ad_hoc_character_hooks")):
            raise ValueError("duplicate reviewed Hook policy")
        rules["hook_policy"] = entry.get("hook_policy")
        rules["ad_hoc_character_hooks"] = copy.deepcopy(entry.get("ad_hoc_character_hooks"))
        hooks.validate_policy(rules)
    if "confirmed_damage_policy" in entry:
        from age_runtime.mythos import confirmed_damage
        if "confirmed_damage_policy" in rules:
            raise ValueError("duplicate reviewed confirmed Damage policy")
        rules["confirmed_damage_policy"] = entry["confirmed_damage_policy"]
        confirmed_damage.validate_policy(rules)
    if "npc_morale_policy" in entry:
        from age_runtime.mythos import npc_morale
        if "npc_morale_policy" in rules:
            raise ValueError("duplicate reviewed NPC Morale policy")
        rules["npc_morale_policy"] = entry["npc_morale_policy"]
        npc_morale.validate_policy(rules)
    if "silver_settlement_policy" in entry:
        from age_runtime.mythos import native_silver
        if "silver_settlement_policy" in rules:
            raise ValueError("duplicate reviewed silver settlement policy")
        rules["silver_settlement_policy"] = entry["silver_settlement_policy"]
        native_silver.validate_policy(rules)
    if "metaphysical_sources" in rules:
        from age_runtime.mythos import metaphysical_sources
        library_path = FRAMEWORK_ROOT / "fear-metaphysical-sources.json"
        library = read(library_path)
        metaphysical_sources.validate_selection(rules["metaphysical_sources"], library)
        story["metaphysical_context"] = metaphysical_sources.projection(rules["metaphysical_sources"], library)
    # A bounded native Trait-to-Narrative-Test binding, not creature combat.
    # Only authored unnoticed-movement approaches may opt into this mapping.
    for beat in rules.get("danger_beats", {}).values():
        for approach in beat["approaches"].values():
            if "denizen_adhesion" in approach:
                species = approach["denizen_adhesion"]
                ecology = story.get("regional_ecology", {})
                if (species not in ecology.get("active_species", [])
                        or beat["location"] not in ecology["locality"].get(species, [])
                        or not approach["test"].get("narrative")
                        or "fixed_dm" in approach["test"]
                        or "denizen_detection" in approach):
                    raise ValueError("invalid denizen adhesion binding")
                level = story["zoological_context"][species]["native_denizen"]["traits"].get("Adhesive substrate")
                if type(level) is not int or not 1 <= level <= 3:
                    raise ValueError("Adhesive substrate Trait required")
                approach["test"]["fixed_dm"] = -level
            if "denizen_detection" not in approach:
                continue
            species = approach["denizen_detection"]
            ecology = story.get("regional_ecology", {})
            if (species not in ecology.get("active_species", [])
                    or beat["location"] not in ecology["locality"].get(species, [])
                    or not approach["test"].get("narrative")
                    or "fixed_dm" in approach["test"]):
                raise ValueError("invalid denizen detection binding")
            detect = story["zoological_context"][species]["native_denizen"]["traits"].get("Detect")
            if type(detect) is not int or detect < 1:
                raise ValueError("native Detect Trait required")
            approach["test"]["fixed_dm"] = -detect
    return story, rules

def npc_profiles(story, rules):
    """Bind active NPCs to original authored identities and capabilities."""
    source = {n["name"]: n for n in story["antagonists"]["key_npcs"]}
    profiles = {}
    for nid, cfg in rules.get("npcs", {}).items():
        n = source[cfg["source_name"]]
        profiles[nid] = {
            "name": n["name"], "public_role": cfg["public_role"],
            "location": cfg["location"], "motivation": n["motivation"],
            "attributes": copy.deepcopy(n["attributes"]),
            "traits": copy.deepcopy(n["traits"]), "secret": n["secret"],
            "known_topics": list(cfg["known_topics"]),
            "encounters": 0, "disclosed": [], "last_contact": None,
        }
    for a in rules["actions"]:
        if "npc" not in a:
            continue
        p = profiles[a["npc"]]
        if a.get("location") not in rules["npcs"][a["npc"]].get("eligible_locations", [p["location"]]):
            raise ValueError("NPC interaction location mismatch")
        if "disclosure" in a and (a["disclosure"] not in p["known_topics"]
                                 or a["disclosure"] not in a.get("grant", [])):
            raise ValueError("NPC disclosure must be known and granted")
    if "spatial" in rules:
        for nid, cfg in rules["npcs"].items():
            allowed = cfg.get("eligible_locations", [cfg["location"]])
            if not allowed or any(x not in rules["spatial"]["nodes"] for x in allowed) or (cfg["location"] is not None and cfg["location"] not in allowed):
                raise ValueError("invalid NPC spatial eligibility")
    return profiles

def initial(sid, seed, opportunity_latitude=None):
    story, rules = load(sid)
    level = latitude.select(rules.get("opportunity_latitude", latitude.DEFAULT), opportunity_latitude)
    return _initial(sid, seed, story, rules, opportunity_latitude=level)


def _initial(sid, seed, story, rules, *, opportunity_latitude=None):
    from age_runtime.mythos import vocal_delivery
    vocal_delivery.validate_story(story)
    from age_runtime.mythos import player_inspiration
    player_inspiration.validate_policy(rules)
    from age_runtime.mythos import crucible_drives
    crucible_drives.validate(rules)
    from age_runtime.mythos import npc_response
    npc_response.validate(rules)
    if "injury_accounting" in rules and (rules["injury_accounting"] != "cumulative_v1"
            or rules.get("resolution") != "dxd" or not rules.get("native_injury")
            or not rules.get("native_injury_lifecycle")):
        raise ValueError("invalid reviewed Bodypoint accounting")
    if "weariness_recovery" in rules and (
            rules["weariness_recovery"] != dxd_conditions.BLOCK_RECOVERY
            or rules.get("resolution") != "dxd"):
        raise ValueError("invalid reviewed Weariness recovery rules")
    latitude.validate(rules.get("opportunity_latitude", latitude.DEFAULT))
    if "recovery_scope_policy" in rules and (
            rules["recovery_scope_policy"] != "independent_encounters_v1"
            or not rules.get("narrative_establishment") or not rules.get("activity")
            or rules.get("resolution") != "dxd"):
        raise ValueError("invalid reviewed recovery scope policy")
    if "environmental_context" in rules:
        from age_runtime.mythos import narrative_memory
        narrative_memory.validate_environment(rules)
    continuity.validate(rules)
    from age_runtime.mythos import aftermath
    aftermath.validate(rules)
    # A neutral inquiry is a bounded, certain conversation, not a general
    # conditional-effects interpreter. Its positive payload remains an ordinary
    # authored action for proposition validation and native consequences.
    for action in rules["actions"]:
        inquiry = action.get("neutral_inquiry")
        if "neutral_inquiry" not in action:
            continue
        allowed = {"id", "label", "location", "npc", "minutes", "seconds",
                   "interval_seconds", "activity", "requires_flags", "excludes_flags",
                   "grant", "discovery", "concern_success", "neutral_inquiry"}
        if (not isinstance(inquiry, dict) or set(inquiry) != {"outcome_flag", "negative_observation"}
                or any(not isinstance(v, str) or not v.strip() for v in inquiry.values())
                or set(action) - allowed or action.get("npc") not in rules["npcs"]
                or not action.get("grant") or not action.get("discovery")
                or inquiry["outcome_flag"] in action.get("requires_flags", [])
                or inquiry["outcome_flag"] in action["grant"]
                or not any(inquiry["outcome_flag"] in cfg.get("grant", [])
                           for cfg in rules.get("event_clocks", {}).values())):
            raise ValueError("invalid bounded neutral inquiry")
    from age_runtime.mythos import contextual_flags
    contextual_flags.validate(rules)
    if rules.get("setting") == "Sarna Len":
        for action in rules["actions"]:
            reward = action.get("resource_reward", {})
            if (not isinstance(reward, dict) or set(reward) - set(rules["resources"])
                    or any(type(v) is not int or v < 1 for v in reward.values())
                    or (reward and action.get("repeatable"))):
                raise ValueError("invalid reviewed nonrepeatable adventure reward")
    fear_behavior.validate(rules)
    from age_runtime.mythos import morale_support
    morale_support.validate(rules)
    morale_support.validate_recovery(rules)
    narrative_events.validate_dated(rules)
    epistemic.validate_propositions(rules)
    from age_runtime.mythos import pc_leverage
    pc_leverage.validate_rules(rules)
    from age_runtime.mythos import mystery_graph
    mystery_graph.validate(rules)
    if rules.get("mystery_improvisation") and (not rules.get("narrative_establishment") or not rules.get("mystery_graph")):
        raise ValueError("mystery improvisation requires establishment and a reviewed mystery graph")
    proposals.validate_local(rules)
    if "bounded_waiting" in rules:
        waits = rules["bounded_waiting"]
        if (not rules.get("activity") or not isinstance(waits, list) or not waits
                or any(type(m) is not int or not 1 <= m <= 720 for m in waits)
                or waits != sorted(set(waits))):
            raise ValueError("invalid bounded waiting configuration")
    if rules.get("resolution") != "dxd":
        raise ValueError("unsupported narrative resolver")
    if "institution_context" in rules:
        participant_profiles.validate_narrative_institutions(
            rules["institution_context"], datetime.fromisoformat(rules["start"]).date().isoformat(),
            {"pc", *rules["npcs"]})
    state = {"scenario": sid, "seed": seed, "source": digest([story, rules]),
            "time": rules["start"], "location": rules["start_location"], "turn": 0,
            "inventory": story["protagonist"]["starting_inventory"],
            "attributes": story["protagonist"]["default_attributes"],
            "discoveries": [], "used": [], "history": [], "ending": None,
            "resources": copy.deepcopy(rules["resources"]), "containment": 0, "last_result": None,
            "relationships": copy.deepcopy(rules["relationships"]), "flags": [],
            "observations": [], "events_seen": [], "npcs": npc_profiles(story, rules)}
    if opportunity_latitude is not None:
        state["opportunity_latitude"] = latitude.validate(opportunity_latitude)
        state["settings_digest"] = digest([state["source"], seed, opportunity_latitude])
    if rules.get("epistemic_dialogue"):
        state["dialogue"] = []
    if rules.get("social_epistemic"):
        state["dynamic_propositions"] = {}
        state["belief_revisions"] = []
    if rules.get("narrative_establishment"):
        state["established_details"] = []
    if rules.get("incidental_people"):
        if not rules.get("narrative_establishment"):
            raise ValueError("incidental people require narrative establishment")
        state["incidental_people"] = {}
    if rules.get("narrative_properties"):
        state["detail_changes"] = []
    if rules.get("narrative_custody"):
        state["custody_transfers"] = []
    if rules.get("narrative_agreements"):
        state["agreement_history"] = []
    if rules.get("narrative_locks"):
        state["narrative_locks"] = []
    if rules.get("interpersonal_duress"):
        state["emotional_episodes"] = []
    if rules.get("consequential_objects"):
        state["object_actions"] = []
    if rules.get("action_observations"):
        state["action_observations"] = []
    if rules.get("behavioral_recognition"):
        state["behavioral_recognition"] = []
    if rules.get("routine_observations"):
        state["routine_observations"] = []
        state["routine_source"] = None
    if rules.get("npc_expectations"):
        state["npc_expectations"] = []
    if rules.get("npc_travel"):
        state["npc_travel"] = []
    if rules.get("timed_detail_event") or rules.get("medical_treatment"):
        state["timed_detail_events"] = []
    if rules.get("medical_treatment"):
        state["medical_supplies"] = {rules["medical_treatment"]["caregiver"]: 1}
    if rules.get("medical_bandaging"):
        if not (rules.get("native_injury_lifecycle") and rules.get("timed_detail_event") and rules.get("npc_temporal")):
            raise ValueError("medical bandaging requires injury lifecycle and timed NPC events")
        supplies = rules["medical_bandaging"]["caregivers"]
        if not isinstance(supplies, dict) or set(supplies) - set(state["npcs"]) or any(type(n) is not int or not 0 <= n <= 16 for n in supplies.values()):
            raise ValueError("invalid reviewed medical supplies")
        state["medical_supplies"] = dict(supplies)
    if rules.get("local_proposals"):
        state["local_records"] = []
    dxd_character.validate_profile_bindings(rules["dxd"])
    if "character_profiles" in rules["dxd"]:
        profiles = rules["dxd"]["character_profiles"]
        state["character_profiles"] = copy.deepcopy(profiles)
        if "professional_progression" in rules["dxd"]:
            careers = rules["dxd"]["professional_progression"]["careers"]
            for profile in state["character_profiles"].values():
                profile["proficiencies"]["qualification"] = dxd_progression.describe(profile, careers)
                im = rules["dxd"]["professional_progression"].get("skill_im")
                if im is not None:
                    profile["proficiencies"]["progression"]["fast_track_audit"] = dxd_progression.audit_skills(profile, im)
    if "pacing" in rules:
        state["pacing"] = pacing.initial(rules["pacing"], rules["scene"], state["location"])
    if "spatial" in rules:
        spatial.validate(rules["spatial"], rules["locations"])
        state["transitions"] = []
    if rules.get("demeanor"):
        state["relationship_changes"] = []
    if rules.get("opposition"):
        state["opposition"] = {"marks": 0, "resolved": False}
    if "event_clocks" in rules or "encounter_table" in rules:
        state["narrative_events"] = narrative_events.initial(rules)
    if "progression" in rules:
        state["progression"] = {"stage": rules["progression"]["initial_stage"],
                                "arrested": False, "changes": []}
    if rules.get("resolution") == "dxd":
        cfg = rules["dxd"]
        bodies = cfg["body_profiles"]
        raw = {"pc": cfg["attributes"], **cfg["npc_attributes"],
               **cfg.get("inactive_major_attributes", {})}
        if len(raw) != 1 + len(cfg["npc_attributes"]) + len(cfg.get("inactive_major_attributes", {})) or set(raw) != set(bodies):
            raise ValueError("DXD body profile coverage mismatch")
        def proficiencies_for(key):
            profile = cfg.get("character_profiles", {}).get(key)
            if profile is not None:
                return profile["proficiencies"]
            if key == "pc":
                return {"skills": cfg["skills"], "traits": cfg.get("traits", {})}
            return {}
        derived = {key: dxd_character.derive(
            value, bodies[key], affinity_optional=rules.get("setting") == "Fear!",
            property_rules=bodies[key].get("property_rules", "legacy"),
            proficiencies=proficiencies_for(key))
            for key, value in raw.items()}
        active_names = {p["name"] for p in state["npcs"].values()}
        authored_names = {p["name"] for p in story["antagonists"]["key_npcs"]}
        inactive_names = set(cfg.get("inactive_major_attributes", {}))
        if (set(cfg["npc_attributes"]) != set(state["npcs"])
                or active_names & inactive_names
                or active_names | inactive_names != authored_names):
            raise ValueError("DXD major NPC coverage mismatch")
        state["dxd"] = {"attributes": derived["pc"]["attributes"], "body": derived["pc"],
                        "skills": copy.deepcopy(cfg["skills"]), "traits": copy.deepcopy(cfg.get("traits", {})),
                        "favor": cfg["favor"]["initial"], "tests": [], "inspirations": [], "memory_edits": [], "morale": dxd_morale.initial(),
                        "concerns": dxd_conditions.initial(derived["pc"]["attributes"],
                            weariness_recovery=rules.get("weariness_recovery")),
                        "inactive_major_attributes": {key: derived[key]["attributes"] for key in inactive_names},
                        "inactive_major_bodies": {key: derived[key] for key in inactive_names}}
        if cfg.get("pml_concern_adjustments"):
            if rules.get("setting") != "Sarna Len" or cfg["pml_concern_adjustments"] is not True:
                raise ValueError("PML Concern adjustments require reviewed Sarna Len opt-in")
            pml = bodies["pc"].get("pml")
            if type(pml) is not int or pml < 1:
                raise ValueError("PML Concern adjustments require explicit PML")
            capacity = state["dxd"]["concerns"]["capacity"]
            capacity["endurance"] += pml // 2
            capacity["resilience"] += pml // 2
            capacity["recovery_rate"] += pml // 3
        if rules.get("drama_dice"):
            if "pacing" not in state:
                raise ValueError("Drama Dice require Scene and Spotlight pacing")
            from age_runtime.core import dxd_drama
            state["dxd"]["drama"] = dxd_drama.initial()
        if rules.get("native_hitpoints"):
            state["dxd"]["hitpoints"] = dxd_hitpoints.initial(derived["pc"]["physical"]["base_hitpoints"])
        if rules.get("native_injury"):
            state["dxd"]["injury"] = dxd_injury.initial(derived["pc"]["physical"]["bodypoints"],
                                                    *([derived["pc"]["attributes"]["SIZ"], state["dxd"]["concerns"]["capacity"]["recovery_rate"]]
                                                      if rules.get("native_injury_lifecycle") else []),
                                                    accounting=rules.get("injury_accounting", "legacy"))
        if rules.get("emotional_commitment"):
            state["dxd"]["commitments"] = []
        if "character_profiles" in state:
            state["dxd"]["concerns"]["capacity"]["resilience"] += state["dxd"]["skills"].get("Grit", 0)
            if rules.get("native_disabilities"):
                dxd_context.initialize(state)
        if rules.get("intrinsic_psychology"):
            if "character_profiles" not in state or not rules.get("interpersonal_duress"):
                raise ValueError("intrinsic Psychology requires native profiles and NPC Concerns")
            dxd_psychology.initialize_intrinsic(state["dxd"]["concerns"], state["dxd"]["traits"])
        if "activity" in rules:
            state["dxd"]["activity"] = dxd_conditions.activity_initial(derived["pc"]["attributes"], rules["activity"]["initial_awake_seconds"],
                property_rules=bodies["pc"].get("property_rules", "legacy"),
                infatigible=(dxd_character.current_trait_level(proficiencies_for("pc"), "v-Infatigible")
                    if bodies["pc"].get("property_rules") == dxd_character.CURRENT_HUMAN_RULES else 0))
        for nid, profile in state["npcs"].items():
            profile["dxd_attributes"] = derived[nid]["attributes"]
            profile["body"] = derived[nid]
            if "character_profiles" in state:
                profile["skills"] = copy.deepcopy(state["character_profiles"][nid]["proficiencies"]["skills"])
                profile["dxd_traits"] = copy.deepcopy(state["character_profiles"][nid]["proficiencies"]["traits"])
            if rules.get("interpersonal_duress"):
                profile["concerns"] = dxd_conditions.initial(profile["dxd_attributes"],
                    weariness_recovery=rules.get("weariness_recovery"))
                profile["concerns"]["capacity"]["resilience"] += profile.get("skills", {}).get("Grit", 0)
                if rules.get("intrinsic_psychology"):
                    dxd_psychology.initialize_intrinsic(profile["concerns"], profile["dxd_traits"])
    from age_runtime.mythos import native_identify
    native_identify.validate(rules)
    from age_runtime.mythos import native_combat_magic
    native_combat_magic.validate(rules)
    from age_runtime.mythos import native_float
    native_float.validate(rules)
    from age_runtime.mythos import native_dispel
    native_dispel.validate(rules)
    from age_runtime.mythos import native_items
    native_items.validate(rules)
    if "native_magic" in rules:
        # Reviewed opt-in only. No magic for neutral Fear! ZED placeholders.
        config = rules["native_magic"]
        if (config is not True or rules.get("setting") != "Sarna Len"
                or "activity" not in state["dxd"] or "pc" not in state.get("character_profiles", {})
                or state["dxd"]["body"]["affinity"] is None):
            raise ValueError("native magic requires reviewed Sarna Len profile and activity clock")
        pc = state["dxd"]
        zucked = pc["traits"].get("[Zucked]", 0)
        if zucked:
            zucked = dxd_progression.level(zucked)
        pc["magic"] = {"living": dxd_magic.initial_manapool(pc["attributes"], zucked=zucked),
                       "nonuse_seconds": 0, "rads": 0}
    npc_agenda.validate(rules)
    settlement_activity.validate(rules)
    incidental_people.validate(rules)
    from age_runtime.mythos import npc_injury
    npc_injury.initialize(state, rules)
    npc_time.initialize(state, rules)
    npc_agenda.initialize_presence(state, rules)
    npc_agenda.observe_boundary(state, rules)
    npc_agency.initialize(state, rules)
    return state

def npc_available(state, rules, action):
    if "npc" not in action:
        return True
    nid = action["npc"]
    npc = state["npcs"][nid]
    cfg = rules["npcs"][nid]
    destination = action.get("location")
    return (not dxd_injury.incapacitated(npc.get("injury"))
            and not npc_travel.pending(state, nid)
            and npc.get("activity", {}).get("status") != "asleep"
            and not continuity.blocked(state, cfg)
            and all(f in state["flags"] for f in cfg.get("requires_flags", []))
            and destination in cfg.get("eligible_locations", [npc["location"]])
            and (npc["location"] is None or npc["location"] == destination))

def _available_local_npcs(state, rules):
    """Anchored NPCs eligible to witness or participate at the PC's location."""
    return {nid for nid, npc in state["npcs"].items()
            if npc["location"] == state["location"]
            and npc_available(state, rules, {"npc": nid, "location": state["location"]})}


def action_prerequisites(state, rules, action):
    """Shared factual prerequisites, independent of offer or completion time."""
    return ((not action.get("local_only") or action.get("location") == state["location"])
            and not any(f in state["flags"] for f in action.get("excludes_flags", []))
            and all(f in state["flags"] for f in action.get("requires_flags", []))
            and (not action.get("requires_any_flags") or any(f in state["flags"] for f in action["requires_any_flags"]))
            and all(f in state["used"] for f in action.get("requires_used", []))
            and len(state["discoveries"]) >= action.get("requires", 0)
            and all(state["relationships"][k] >= v for k, v in action.get("requires_relationship", {}).items())
            and npc_available(state, rules, action))


def _local_action_available(state, rules, action):
    """Revalidate factual and temporal prerequisites after elapsed activity."""
    return (action_prerequisites(state, rules, action)
            and (not action.get("available_from") or state["time"] >= action["available_from"])
            and (not action.get("available_until") or state["time"] <= action["available_until"])
            and locks.action_available(state, rules, action, npc_available, establishment.local_entities)
            and beats.completion_available(state, rules, action)
            and proposals.completion_available(state, rules, action, npc_available))

def spatial_options(state, rules, candidates):
    config = rules["spatial"]
    now = datetime.fromisoformat(state["time"])
    result = []
    for action in candidates:
        destination = action.get("location", state["location"])
        trip = spatial.route(config, state["location"], destination, state["time"], state["flags"])
        if trip is None:
            continue
        local = action["duration_seconds"] - trip["seconds"] if "until" in action else action["duration_seconds"]
        if local <= 0:
            continue
        arrival = now + timedelta(seconds=trip["seconds"])
        finish = arrival + timedelta(seconds=local)
        if action.get("available_from") and arrival < datetime.fromisoformat(action["available_from"]):
            continue
        if action.get("available_until") and finish > datetime.fromisoformat(action["available_until"]):
            continue
        result.append(dict(action, duration_seconds=trip["seconds"] + local, local_seconds=local, route=trip))
    for trip in spatial.reachable(config, state):
        result.append({"id": "move:" + trip["destination"], "label": "Go to " + trip["destination"],
                       "location": trip["destination"], "duration_seconds": trip["seconds"], "local_seconds": 0,
                       "interval_seconds": 60 if trip["seconds"] <= 360 else 600 if trip["seconds"] <= 3600 else 3600,
                       "route": {k: v for k, v in trip.items() if k != "destination"}, "repeatable": True})
    return result

def options(state, rules):
    if (state.get("pending_morale") or state.get("pending_inspiration")):
        return []
    if state["ending"]:
        return []
    injury = state["dxd"].get("injury")
    if dxd_hitpoints.incapacitated(state["dxd"]):
        if injury and dxd_injury.projection(injury)["status"] == "dead":
            return []
        remaining = int((datetime.fromisoformat(rules["end"]) - datetime.fromisoformat(state["time"])).total_seconds())
        duration = min(remaining, dxd_injury.next_boundary(injury) or 600, dxd_hitpoints.awakening_boundary(state["dxd"]) or 600)
        if duration <= 0:
            return []
        return [{"id": "await_assistance", "label": "Advance time while incapacitated", "location": state["location"],
                 "duration_seconds": duration, "local_seconds": duration, "interval_seconds": 60,
                 "repeatable": True, "route": {"nodes": [state["location"]], "seconds": 0, "minutes": 0, "terrain": []}}]
    clock = state["dxd"].get("activity")
    if clock and clock["status"] == "asleep":
        remaining = int((datetime.fromisoformat(rules["end"]) - datetime.fromisoformat(state["time"])).total_seconds())
        if remaining <= 0:
            return []
        duration = min(remaining, max(60, clock["required_sleep_seconds"] - clock["sleep_seconds"]))
        result = [{"id": "continue_sleep", "label": "Continue sleeping", "location": state["location"],
                   "duration_seconds": duration, "local_seconds": duration, "activity": "sleep",
                   "interval_seconds": 3600, "repeatable": True, "route": {"nodes": [state["location"]], "seconds": 0, "minutes": 0, "terrain": []}}]
        if clock["sleep_seconds"] >= 3600 and remaining >= 60:
            result.append(dict(result[0], id="wake_early", label="Attempt to wake early", duration_seconds=60,
                               local_seconds=60, interval_seconds=60))
        return result
    from age_runtime.mythos import epistemic_shock
    delay = epistemic_shock.status(state)
    if delay.get("delay"):
        remaining = int((datetime.fromisoformat(rules["end"]) - datetime.fromisoformat(state["time"])).total_seconds())
        seconds = min(delay["seconds"], remaining)
        return [{"id": "regain_composure", "label": "Regain composure", "location": state["location"],
                 "duration_seconds": seconds, "local_seconds": seconds, "interval_seconds": 10,
                 "repeatable": True, "route": {"nodes": [state["location"]], "seconds": 0, "minutes": 0, "terrain": []}}] if seconds > 0 else []
    candidates = [a for a in rules["actions"] if (a.get("repeatable") or a["id"] not in state["used"])
                  and action_prerequisites(state, rules, a)
                  and continuity.reconsideration_allowed(state, a)
                  and ("spatial" in rules or not a.get("available_from") or state["time"] >= a["available_from"])
                  and (not a.get("available_until") or state["time"] < a["available_until"])
                  and ("disclosure" not in a or a["disclosure"] not in state["npcs"][a["npc"]]["disclosed"])] + [
                      {"id":"observe", "label":"Spend time observing the surroundings", "location":state["location"], "minutes":rules.get("observe_minutes", 30)}]
    if clock and state["location"] == rules["activity"]["sleep_location"]:
        available = int((datetime.fromisoformat(rules["end"]) - datetime.fromisoformat(state["time"])).total_seconds())
        duration = min(available, dxd_conditions.required_sleep(state["dxd"]["concerns"], state["dxd"]["attributes"]))
        if duration > 0:
            candidates.append({"id": "sleep_room", "label": "Sleep at the boarding house" if rules["activity"]["sleep_location"] == "Sailor's Rest Boarding House" else "Sleep at " + rules["activity"]["sleep_location"],
                               "location": state["location"], "seconds": duration, "activity": "sleep",
                               "interval_seconds": 3600, "repeatable": True,
                               "cost": {"cash_cents": rules["activity"]["sleep_cost_cents"]}})
    if clock and rules.get("bounded_waiting"):
        # Stationary waiting is not automatically safe or restorative.
        remaining = int((datetime.fromisoformat(rules["end"]) -
                         datetime.fromisoformat(state["time"])).total_seconds())
        for minutes in rules["bounded_waiting"]:
            if minutes * 60 <= remaining:
                candidates.append({"id": f"wait:{minutes}", "label": f"Wait here for {minutes} minutes",
                                   "location": state["location"], "minutes": minutes,
                                   "activity": "low_energy", "interval_seconds": 600 if minutes < 60 else 3600,
                                   "repeatable": True})
    candidates += locks.actions(state, rules, npc_available, establishment.local_entities)
    timed = []
    for a in candidates:
        seconds = int((datetime.fromisoformat(a["until"]) - datetime.fromisoformat(state["time"])).total_seconds()) if "until" in a else pacing.duration(a)
        seconds, saved = proposals.prepared_duration(state, a, seconds)
        timed.append(dict(a, duration_seconds=seconds, **({"preparation_saved_seconds": saved} if saved else {})))
    candidates = timed
    if "spatial" in rules:
        candidates = spatial_options(state, rules, candidates)
    remaining = (datetime.fromisoformat(rules["end"]) - datetime.fromisoformat(state["time"])).total_seconds()
    legal = [a for a in candidates if 0 < a["duration_seconds"] <= remaining
            and (not a.get("available_until") or datetime.fromisoformat(state["time"]) + timedelta(seconds=a["duration_seconds"]) <= datetime.fromisoformat(a["available_until"]))
            and all(state["resources"][k] >= v for k, v in a.get("cost", {}).items())]
    return fear_behavior.restrict(state, rules, legal)

def resolve_dxd(state, rules, action):
    """Compatibility entry point for native player Test resolution."""
    return resolution.resolve(state, rules, action, digest)


DEMEANORS = ("Violent", "Hatred", "Disrespect", "Untrusting", "Dislike", "Guarded",
             "Neutral", "Like", "Respect", "Loyal", "Trust", "Charmed", "Reverence")

def change_demeanor(state, key, delta):
    """Bound ordinary persistent changes in rolling fictional-time windows.

    Month is interpreted as 30 days. Temporary changes and exceptional
    rulings are deliberately not supported by this first implementation.
    """
    now = datetime.fromisoformat(state["time"])
    history = [e for e in state["relationship_changes"] if e["npc"] == key and e["delta"] != 0]
    def recent(days):
        return [e["delta"] for e in history
                if now - datetime.fromisoformat(e["at"]) < timedelta(days=days)]
    week, month = recent(7), recent(30)
    if delta > 0:
        delta = min(delta, max(0, 3 - sum(max(0, x) for x in month)))
        if any(x < 0 for x in month):
            delta = min(delta, max(0, 1 - sum(max(0, x) for x in week)))
    elif delta < 0:
        delta = -min(3, -delta + int(bool(history and history[-1]["delta"] > 0)),
                     max(0, 3 + sum(min(0, x) for x in week)))
    old = state["relationships"][key]
    new = max(-6, min(6, old + delta))
    if new != old:
        state["relationships"][key] = new
        dxd_commitment.supersede_demeanor(state, key)
        state["relationship_changes"].append({"npc": key, "at": state["time"], "delta": new - old})

def consequential_demeanor(state, rules, request):
    """Apply the existing persistent Demeanor limits to a witnessed incident."""
    if not rules.get("consequential_demeanor") or not isinstance(request, dict) or set(request) != {"npc", "observation", "severity", "basis"}:
        raise ValueError("invalid consequential Demeanor request")
    npc, oid, severity = request["npc"], request["observation"], request["severity"]
    if not isinstance(npc, str) or npc not in state["npcs"] or state["ending"] or state["dxd"].get("activity", {}).get("status") == "asleep":
        raise ValueError("Demeanor participant unavailable")
    if state["npcs"][npc]["location"] != state["location"] or not npc_available(state, rules, {"npc": npc, "location": state["location"]}):
        raise ValueError("Demeanor requires available local NPC")
    obs = next((o for o in state["action_observations"] if o["id"] == oid and o["npc"] == npc), None)
    if not obs or obs["kind"] != "witnessed" or obs["actor"] != "pc" or obs["turn"] != state["turn"] or obs["location"] != state["location"]:
        raise ValueError("Demeanor requires current directly attributed conduct")
    if not isinstance(severity, str) or severity not in rules["consequential_demeanor"]:
        raise ValueError("invalid Demeanor severity")
    if any(e["npc"] == npc and e.get("action") == obs["action"] for e in state["relationship_changes"]):
        raise ValueError("incident already adjudicated for Demeanor")
    basis = establishment.text(request["basis"], 240)
    old = state["relationships"][npc]
    count = len(state["relationship_changes"])
    change_demeanor(state, npc, rules["consequential_demeanor"][severity])
    provenance = {"source": "consequential_conduct", "action": obs["action"], "observation": oid,
                  "severity": severity, "basis": basis, "turn": state["turn"],
                  "requested_delta": rules["consequential_demeanor"][severity]}
    if len(state["relationship_changes"]) == count:
        # Record adjudication even when ordinary limits prevent a change.
        state["relationship_changes"].append({"npc": npc, "at": state["time"], "delta": 0, **provenance})
    else:
        state["relationship_changes"][-1].update(provenance)
    assert state["relationships"][npc] <= old

def social_demeanor(state, rules, request):
    """Bounded consequence of an actual exchange, not a trust meter or forced forgiveness."""
    if not rules.get("demeanor") or not (rules.get("social_epistemic") or rules.get("social_demeanor")) or not isinstance(request, dict) or set(request) != {"npc", "claims", "kind", "basis"}:
        raise ValueError("invalid social Demeanor request")
    nid, refs, kind = request["npc"], request["claims"], request["kind"]
    if not isinstance(nid, str) or nid not in state["npcs"] or state["ending"] or state["dxd"].get("activity", {}).get("status") == "asleep":
        raise ValueError("social Demeanor unavailable")
    if not epistemic.conversation_available(state, rules, nid, npc_available):
        raise ValueError("social Demeanor requires available local NPC")
    if kind not in ("harm", "reparation"):
        raise ValueError("unsupported social consequence")
    if not isinstance(refs, list) or not 1 <= len(refs) <= 4 or any(type(i) is not int for i in refs) or len(set(refs)) != len(refs):
        raise ValueError("invalid social consequence claims")
    claims = [c for c in state["dialogue"] if c["id"] in refs and {c["speaker"], c["listener"]} == {"pc", nid}
              and c["turn"] == state["turn"] and c["location"] == state["location"]]
    if len(claims) != len(refs) or not any(c["speaker"] == "pc" for c in claims):
        raise ValueError("consequence requires current actual player conduct")
    history = state["relationship_changes"]
    if any(e["npc"] == nid and (set(e.get("claims", [])) & set(refs) or
           e.get("source") == "social_conduct" and e.get("turn") == state["turn"]) for e in history):
        raise ValueError("social consequence already adjudicated")
    if kind == "reparation":
        if not any(c["speaker"] == nid for c in claims) or not any(e["npc"] == nid and e["delta"] < 0 for e in history):
            raise ValueError("reparation requires acknowledged conduct and prior relationship harm")
    basis = establishment.text(request["basis"], 240)
    count = len(history)
    delta = 1 if kind == "reparation" else -1
    change_demeanor(state, nid, delta)
    provenance = {"source": "social_conduct", "kind": kind, "claims": list(refs),
                  "basis": basis, "turn": state["turn"], "requested_delta": delta}
    if len(history) == count:
        history.append({"npc": nid, "at": state["time"], "delta": 0, **provenance})
    else:
        history[-1].update(provenance)

def advance_opposition(state, rules, action, success):
    """A single authored pressure clock; no duplicate exposure roll."""
    cfg = rules.get("opposition")
    if not cfg:
        return
    clock = state["opposition"]
    if clock["resolved"]:
        return
    amount = action.get("opposition_marks", 0)
    if not success:
        amount += action.get("opposition_failure_marks", 0)
    clock["marks"] = min(cfg["segments"], clock["marks"] + amount)
    if clock["marks"] == cfg["segments"]:
        clock["resolved"] = True
        state["flags"].append(cfg["grant"])
        state["observations"].append(cfg["observation"])

def activity_segment(state, rules, seconds, mode, *, safe=False, interruptible=False, engaged=None, travel_exclusions=(), abstract=False, strain=None):
    """Apply recovery and events in chronological order, stopping at explicit interruptions."""
    pc = state["dxd"]
    clock = pc["activity"]
    start = datetime.fromisoformat(state["time"])
    finish = start + timedelta(seconds=seconds)
    cursor = start
    events = sorted((e for e in rules.get("events", []) if e["id"] not in state["events_seen"]
                     and start < datetime.fromisoformat(e["at"]) <= finish), key=lambda e: e["at"])
    boundaries = sorted(set([finish] + [datetime.fromisoformat(e["at"]) for e in events]))
    from age_runtime.mythos import continuing_pressure, epistemic_shock
    reason = None
    while cursor < finish:
        medical.interrupt_unavailable(state, rules, npc_available, engaged=engaged, moving=mode == "travel")
        npc_agenda.observe_boundary(state, rules, engaged=engaged)
        boundary = next(b for b in boundaries if b > cursor)
        if "magic" in pc:
            from age_runtime.core import dxd_magic_effects
            boundary = dxd_magic_effects.next_boundary(
                pc["magic"].get("effects", []), cursor, boundary)
        boundary = timed_details.next_boundary(state, cursor, boundary)
        from age_runtime.mythos import npc_injury
        boundary = npc_injury.next_boundary(state, cursor, boundary)
        boundary = npc_time.next_boundary(state, cursor, boundary)
        boundary = npc_travel.next_boundary(state, cursor, boundary)
        if "narrative_events" in state:
            interval = narrative_events.next_boundary(state, rules)
            if interval is not None:
                boundary = min(boundary, cursor + timedelta(seconds=interval))
        exposure = narrative_events.exposure_boundary(state, rules, mode)
        if exposure is not None:
            boundary = min(boundary, cursor + timedelta(seconds=exposure))
        injury = pc.get("injury")
        interval = dxd_injury.next_boundary(injury)
        if interval is not None:
            boundary = min(boundary, cursor + timedelta(seconds=interval))
        stun = dxd_hitpoints.stun_boundary(pc)
        if stun is not None:
            boundary = min(boundary, cursor + timedelta(seconds=stun))
        awakening = dxd_hitpoints.awakening_boundary(pc)
        if awakening is not None:
            boundary = min(boundary, cursor + timedelta(seconds=awakening))
        if strain is not None:
            strain_boundary = strain.boundary()
            if strain_boundary is not None:
                boundary = min(boundary, cursor + timedelta(seconds=strain_boundary))
        pressure_boundary = continuing_pressure.boundary(state, mode)
        if pressure_boundary is not None:
            boundary = min(boundary, cursor + timedelta(seconds=pressure_boundary))
        span = int((boundary - cursor).total_seconds())
        before = dxd_conditions.degrees(pc["concerns"])["stress"]
        interval_safe = safe and (not rules.get("compulsory_fear") or fear_behavior.safe(state, rules))
        actual = span if mode == "incapacitated" else dxd_conditions.advance_activity(pc["concerns"], clock, span, mode, safe=interval_safe and pressure_boundary is None,
                                                 seed=state["seed"], attributes=pc["attributes"])
        awakened = False
        if "hitpoints" in pc:
            restored_hp = dxd_hitpoints.advance(pc, actual, restful=mode in ("rest", "quiet", "sleep", "low_energy"))
            if restored_hp:
                epistemic_shock.clear_fazed_on_recovery(state)
            awakened = dxd_hitpoints.advance_unconscious(pc, actual)
        if injury:
            dxd_injury.advance(injury, actual)
            regime = rules.get("injury_recuperation", {}).get("regime")
            if regime:
                eligible = (interval_safe and mode in ("rest", "quiet", "sleep") and engaged is None
                            and injury["capacity"] > injury["injury"] > 0
                            and state["location"] in rules["injury_recuperation"]["locations"])
                recovered = dxd_injury.recuperate(injury, actual,
                    regime="post_dying" if injury.get("ever_dying") else regime, eligible=eligible)
                if recovered:
                    epistemic_shock.clear_fazed_on_recovery(state)
                    state["observations"].append(f"Extended recuperation restored {recovered} Bodypoints.")
        if rules.get("compulsory_fear"):
            dxd_morale.calm(pc["morale"], safe=safe and fear_behavior.safe(state, rules),
                            stress_degrees_removed=max(0, before - dxd_conditions.degrees(pc["concerns"])["stress"]))
        else:
            dxd_morale.calm(pc["morale"], safe=safe, stress_degrees_removed=before - dxd_conditions.degrees(pc["concerns"])["stress"])
        if "magic" in pc:
            magic = pc["magic"]
            # No sustained or deliberate magical use is enabled yet.
            # Credit only the actual elapsed span, not requested duration.
            transition = dxd_magic.advance_nonuse(magic["living"], pc["attributes"]["SIZ"],
                                                   magic["nonuse_seconds"], actual)
            magic.update(transition)
        cursor += timedelta(seconds=actual)
        state["time"] = cursor.isoformat()
        if strain is not None:
            strain.advance(pc, actual)
        continuing_pressure.advance(state, actual, mode)
        npc_time.advance(state, rules, actual, engaged=engaged)
        npc_injury.advance(state, actual)
        clock_response = narrative_events.advance_time(state, rules, actual, in_transit=mode == "travel")
        visible_events = advance_events(state, rules, cursor, in_transit=mode == "travel")
        narrative_events.advance_exposure(state, rules, actual, mode)
        npc_travel.resolve(state, rules, cursor)
        medical.interrupt_unavailable(state, rules, npc_available, engaged=engaged, moving=mode == "travel")
        response = timed_details.resolve(state, rules, cursor, npc_available, establishment.local_entities)
        clock_response = clock_response or response
        npc_agenda.observe_boundary(state, rules, engaged=engaged)
        if mode != "travel":
            fear_behavior.calm_at_safety(state, rules)
        if injury and dxd_injury.projection(injury)["status"] == "dead":
            reason = "character_death"
            break
        if dxd_hitpoints.advance_stun(pc, actual):
            state["observations"].append("You lose consciousness.")
            reason = "unconsciousness"
            break
        if awakened:
            state["observations"].append("You regain consciousness.")
            reason = "regained_consciousness"
            break
        if mode not in ("sleep", "incapacitated") and clock["pending_sleep_seconds"] == 0:
            dxd_conditions.begin_sleep(pc["concerns"], clock, pc["attributes"])
            reason = "involuntary_sleep"
            break
        if mode == "travel" and any(flag in state["flags"] for flag in travel_exclusions):
            reason = "route_closed"
            break
        # Abstract quiet intervals stop at native compulsory restrictions,
        # not at irrelevant changes to authored choice IDs.
        if abstract and ((state.get("pending_morale") or state.get("pending_inspiration")) or fear_behavior.constrained(state, rules)):
            reason = "compulsory_interruption"
            break
        # Only reviewed, actually observed timed resolutions interrupt awake
        # anchored work; do not expose a hidden clock or invent partial routes.
        # Complete all same-boundary world/native effects before handing back.
        if (cursor < finish and clock_response and mode in ("active", "rest", "low_energy", "quiet", "restorative")
                and (interruptible or mode == "active")):
            reason = "event"
            break
        # A notice at the exact finish cannot interrupt time already worked.
        # Its world effects still precede completion prerequisite checks.
        if cursor < finish and interruptible and any(e.get("interrupt_activity") for e in visible_events):
            reason = "event"
            break
    return reason

def history_entry(action, proposal, commitment):
    if commitment is not None:
        return {"action": action, "proposal": copy.deepcopy(proposal), "commitment": copy.deepcopy(commitment)}
    return action if proposal is None else {"proposal": copy.deepcopy(proposal)}

def has_playable_action(state, rules):
    """An empty authored menu is not exhaustion of reviewed proposal authority."""
    return bool(options(state, rules) or beats.available(state, rules)
                or proposals.local_capabilities(state, rules, npc_available))


def finish_activity(state, rules, action, a, success, reason=None, proposal=None):
    state["last_result"] = {"action": action, "success": success}
    if "task_duration" in a:
        state["last_result"]["task_duration"] = copy.deepcopy(a["task_duration"])
    if reason:
        state["last_result"]["interrupted"] = reason
    if state.get("transitions") and state["transitions"][-1]["turn"] == state["turn"]:
        state["last_result"]["transition"] = state["transitions"][-1]
    if "activity" in state["dxd"]:
        pc = state["dxd"]
        dxd_conditions.refresh_sleep_limit(pc["concerns"], pc["activity"], pc["attributes"])
    pacing.reconcile_scene(state, rules)
    pacing.record(state, a)
    state["history"].append(history_entry(action, proposal, a.get("commitment")))
    if reason == "deadline" or ("pacing" not in rules and state["turn"] >= rules["max_turns"]) or not has_playable_action(state, rules):
        state["ending"] = ending_projection(state, rules, "limit", action)
    return state

def step(state, action, proposal=None, commitment=None):
    _, rules = effective_source(state)
    return _step(copy.deepcopy(state), rules, action, proposal, commitment)


def _step(state, rules, action, proposal=None, commitment=None):
    if (state.get("pending_morale") or state.get("pending_inspiration")):
        raise ValueError("resolve pending Morale Test first")
    if state["ending"]:
        raise ValueError("session ended; further gameplay unavailable")
    if dxd_hitpoints.incapacitated(state["dxd"]) and (action != "await_assistance" or proposal is not None or commitment is not None):
        raise ValueError("physical incapacity prevents voluntary action")
    from age_runtime.mythos import epistemic_shock
    if epistemic_shock.status(state).get("delay") and not dxd_hitpoints.incapacitated(state["dxd"]) and state["dxd"].get("activity", {}).get("status") != "asleep":
        if action != "regain_composure" or proposal is not None or commitment is not None:
            raise ValueError("ordinary Delay prevents significant action until composure returns")
        a = next((a for a in options(state, rules) if a["id"] == action), None)
        if a is None:
            raise ValueError("composure interval unavailable")
        state["turn"] += 1
        reason = activity_segment(state, rules, a["duration_seconds"], "active", interruptible=True)
        return finish_activity(state, rules, action, a, not bool(reason), reason)
    if fear_behavior.constrained(state, rules) and not dxd_hitpoints.incapacitated(state["dxd"]) and state["dxd"].get("activity", {}).get("status") != "asleep":
        if proposal is not None or commitment is not None or action not in {a["id"] for a in options(state, rules)}:
            raise ValueError("compulsory Fear requires withdrawal or awaiting Safety")
    from age_runtime.mythos import dice_allocation
    from age_runtime.mythos import pc_leverage
    request, leverage_choice = pc_leverage.split(proposal, rules)
    if leverage_choice is not None and proposal.get("action") != action:
        raise ValueError("leverage action mismatch")
    request, dice_choice = dice_allocation.split(request, rules)
    if dice_choice is not None and proposal.get("action") != action:
        raise ValueError("dice allocation action mismatch")
    request, emphasis = hooks.split(request, rules)
    if emphasis is not None and proposal.get("action") != action:
        raise ValueError("Character Emphasis action mismatch")
    request, nomination = nominations.split(request)
    a = next((a for a in options(state, rules) if a["id"] == action), None)
    if request is not None and action.startswith("beat:"):
        a = beats.compile_beat(state, rules, request)
    elif request is not None and action.startswith("local:"):
        a = proposals.compile_local(state, rules, request, npc_available)
        # Compilers also serve read-only previews. Only execution may discard
        # stale resumable work when its evidence no longer matches.
        prior = proposals.pending_work(state, a["id"])
        if prior and (not a["local_spec"].get("resumable") or prior["evidence"] != state["discoveries"]):
            state["pending_work"].pop(a["id"], None)
    elif a is None:
        raise ValueError("action unavailable")
    elif request is not None:
        a = proposals.compile_action(state, rules, request, [a])
        if a["id"] != action:
            raise ValueError("proposal action mismatch")
    if a["id"] != action:
        raise ValueError("proposal action mismatch")
    a = nominations.apply(state, rules, a, nomination)
    a = pc_leverage.apply(state, rules, a, leverage_choice)
    dice_allocation.validate(state, rules, a.get("test"), dice_choice)
    if dice_choice is not None:
        a = dict(a, dice_choice=copy.deepcopy(dice_choice))
    if commitment is not None:
        dxd_commitment.validate(state, rules, a, commitment)
        a = dict(a, commitment=copy.deepcopy(commitment))
    hooks.validate_choice(state, rules, a, emphasis)
    a = proposals.resolve_duration(state, a)
    started = datetime.fromisoformat(state["time"])
    elapsed = started + timedelta(seconds=a["duration_seconds"])
    deadline = datetime.fromisoformat(rules["end"])
    deadline_limited = elapsed > deadline
    if deadline_limited:
        if "task_duration" not in a or not a.get("local_capability") or not state["dxd"].get("activity"):
            raise ValueError("action exceeds scenario deadline")
        # A reviewed variable task can start if its minimum fits. A longer
        # roll consumes only the available time, without a completion Test.
        seconds = int((deadline - started).total_seconds())
        a = dict(a, duration_seconds=seconds, local_seconds=seconds)
    state["turn"] += 1
    if rules.get("routine_observations"):
        state["routine_source"] = None
    clock = state["dxd"].get("activity")
    if action == "await_assistance":
        reason = activity_segment(state, rules, a["duration_seconds"], "incapacitated")
        return finish_activity(state, rules, action, a, reason != "character_death", reason)
    if "spatial" in rules and a["route"]["seconds"] and rules["spatial"].get("sequential_travel"):
        # Opt-in source-bound semantics preserve legacy checkpoint replay.
        departure = state["time"]
        completed = [state["location"]]
        grades = []
        seconds = 0
        reason = None
        for edge in spatial.trip_edges(rules["spatial"], a["route"]):
            if not spatial.edge_available(edge, datetime.fromisoformat(state["time"]), state["flags"]):
                reason = "route_closed"
                break
            cost = spatial.edge_seconds(edge)
            if clock:
                reason = activity_segment(state, rules, cost, "travel",
                                          travel_exclusions=edge.get("excludes_flags", ()))
            else:
                arrival = datetime.fromisoformat(state["time"]) + timedelta(seconds=cost)
                advance_events(state, rules, arrival, in_transit=True)
                state["time"] = arrival.isoformat()
                if any(flag in state["flags"] for flag in edge.get("excludes_flags", [])):
                    reason = "route_closed"
            if reason:
                break
            from age_runtime.mythos import contextual_flags
            contextual_flags.relocate(state, rules, edge["to"])
            completed.append(edge["to"])
            grades.append(edge["terrain"])
            seconds += cost
        if seconds:
            state["transitions"].append({"turn": state["turn"], "start": departure,
                "arrival": (datetime.fromisoformat(departure) + timedelta(seconds=seconds)).isoformat(),
                "nodes": completed, "seconds": seconds, "minutes": seconds / 60, "terrain": grades})
        if reason:
            return finish_activity(state, rules, action, a, False, reason, proposal)
    elif "spatial" in rules and a["route"]["seconds"]:
        departure = state["time"]
        arrival = datetime.fromisoformat(departure) + timedelta(seconds=a["route"]["seconds"])
        travel_exclusions = spatial.exclusion_flags(rules["spatial"], a["route"])
        if clock:
            reason = activity_segment(state, rules, a["route"]["seconds"], "travel",
                                      travel_exclusions=travel_exclusions)
            if reason:
                # No partial edge position is modeled: retain the last anchored node.
                return finish_activity(state, rules, action, a, False, reason, proposal)
        else:
            advance_events(state, rules, arrival, in_transit=True)
            if any(flag in state["flags"] for flag in travel_exclusions):
                state["time"] = arrival.isoformat()
                return finish_activity(state, rules, action, a, False, "route_closed", proposal)
        state["transitions"].append({"turn": state["turn"], "start": departure, "arrival": arrival.isoformat(), **a["route"]})
    from age_runtime.mythos import contextual_flags
    contextual_flags.relocate(state, rules, a.get("location", state["location"]))
    fear_behavior.calm_at_safety(state, rules)
    npc_agenda.observe_boundary(state, rules, engaged=a.get("npc"))
    if rules.get("routine_observations"):
        activity_observers = _available_local_npcs(state, rules)
    if clock:
        # Events during travel may invalidate the intended local action.
        if not _local_action_available(state, rules, a):
            return finish_activity(state, rules, action, a, False, "availability_changed", proposal)
        engaged = a.get("npc")
        sleep_episode = state["npcs"][engaged].get("activity", {}).get("sleep_episode") if engaged else None
        if engaged:
            npc_time.interrupt(state, engaged)
        mode = a.get("activity", "active")
        if action == "sleep_room":
            for key, amount in a.get("cost", {}).items():
                state["resources"][key] -= amount
            dxd_conditions.begin_sleep(state["dxd"]["concerns"], clock, state["dxd"]["attributes"])
        elif a.get("cost"):
            for key, amount in a["cost"].items():
                state["resources"][key] -= amount
        if a.get("native_spell"):
            from age_runtime.mythos import native_combat_magic
            native_combat_magic.pay(state, a)
        work_started = datetime.fromisoformat(state["time"])
        reason = activity_segment(state, rules, a.get("local_seconds", a["duration_seconds"]), mode,
                                  safe=a.get("safe", False), interruptible=mode in ("rest", "low_energy", "sleep", "restorative", "quiet") or a.get("local_spec", {}).get("resumable", False), engaged=engaged)
        if mode == "sleep":
            pc = state["dxd"]
            before = dxd_conditions.degrees(pc["concerns"])["stress"]
            woke = False
            if (action == "wake_early" and not reason) or clock["sleep_seconds"] >= clock["required_sleep_seconds"]:
                woke = dxd_conditions.wake(pc["concerns"], clock, pc["attributes"], seed=state["seed"],
                                          forced=action == "wake_early")
            dxd_morale.calm(pc["morale"], safe=False, stress_degrees_removed=before - dxd_conditions.degrees(pc["concerns"])["stress"])
            return finish_activity(state, rules, action, a, woke if action == "wake_early" else not bool(reason), reason)
        if reason:
            proposals.pause_work(state, a, work_started, reason)
            return finish_activity(state, rules, action, a, False, reason, proposal)
        if deadline_limited:
            return finish_activity(state, rules, action, a, False, "deadline", proposal)
        if (rules.get("npc_lifecycle") or a.get("ameliorative")) and engaged and state["npcs"][engaged].get("activity", {}).get("sleep_episode") != sleep_episode:
            return finish_activity(state, rules, action, a, False, "npc_sleep_interruption", proposal)
        if not _local_action_available(state, rules, a):
            return finish_activity(state, rules, action, a, False, "availability_changed", proposal)
    else:
        # Dated milestones precede completion effects, including at a tie.
        advance_events(state, rules, elapsed)
        state["time"] = elapsed.isoformat()
        npc_time.advance_abstract(state, rules, started, elapsed, engaged=a.get("npc"))
        if not _local_action_available(state, rules, a):
            for key, amount in a.get("cost", {}).items():
                state["resources"][key] -= amount
            return finish_activity(state, rules, action, a, False, "availability_changed", proposal)
    # Read the committed outcome only after travel, activity and availability
    # revalidation. A negative result consumes time, not the discovery opportunity.
    inquiry = a.get("neutral_inquiry")
    if inquiry and inquiry["outcome_flag"] not in state["flags"]:
        a = dict(a, repeatable=True)
        for field in ("grant", "discovery", "concern_success"):
            a.pop(field, None)
        state["observations"].append(inquiry["negative_observation"])
    if action != "observe" and not a.get("repeatable") and action not in state["used"]:
        state["used"].append(action)
    if not clock:
        for key, amount in a.get("cost", {}).items():
            state["resources"][key] -= amount
    npc = state["npcs"].get(a.get("npc"))
    if npc is not None:
        if npc["location"] is None:
            npc["location"] = state["location"]
        npc["encounters"] += 1
        npc["last_contact"] = state["time"]
    success = True
    if "test" in a:
        pacing.reconcile_scene(state, rules)
        a = (hooks.apply_voluntary(state, rules, a, emphasis)
             if rules.get("voluntary_emphasis") else hooks.apply(state, rules, a))
        if leverage_choice is not None and not pc_leverage.eligible(state, rules, a, leverage_choice):
            return finish_activity(state, rules, action, a, False, "leverage_expired", proposal)
        success = resolve_dxd(state, rules, a)
    primary_result = state["dxd"]["tests"][-1]["result"] if "test" in a else None
    if primary_result is not None and not success:
        continuity.record_refusal(state, a, state["dxd"]["tests"][-1])
    if primary_result is not None:
        if rules.get("voluntary_emphasis"):
            hooks.record_voluntary(state, a, rules)
        elif rules.get("automatic_emphasis"):
            hooks.record(state, a, state["dxd"]["tests"][-1])
    if commitment is not None:
        entry = dxd_commitment.record(state, a, primary_result)
        dxd_context.acquire_commitment_disability(state["dxd"], entry)
        if entry["emotional_disability"]:
            dxd_psychology.refresh_intrinsic(state["dxd"]["concerns"], state["dxd"]["traits"])
    if a.get("test", {}).get("interaction"):
        # Signed margin is the Test Effect; ordinary Demeanor limits still apply.
        change_demeanor(state, a["npc"], primary_result["margin"])
        if commitment is not None:
            entry["demeanor_at_commitment"] = state["relationships"][a["npc"]]
    if success:
        if a.get("arrest_progression"):
            state["progression"]["arrested"] = True
            state["progression"]["changes"].append({"at": state["time"], "kind": "arrest", "stage": state["progression"]["stage"]})
        if "disclosure" in a:
            npc["disclosed"].append(a["disclosure"])
        if "discovery" in a and a["discovery"] not in state["discoveries"]:
            state["discoveries"].append(a["discovery"])
        if rules.get("setting") == "Sarna Len":
            # Only the original source action can authorize a reward.
            authored = next((x for x in rules["actions"] if x["id"] == action), {})
            for key, amount in authored.get("resource_reward", {}).items():
                state["resources"][key] += amount
        for flag in a.get("grant", []):
            if flag not in state["flags"]:
                state["flags"].append(flag)
        for key, delta in a.get("relationship", {}).items():
            if rules.get("demeanor"):
                change_demeanor(state, key, delta)
            else:
                state["relationships"][key] = max(0, min(5, state["relationships"][key] + delta))
    if not success and rules.get("demeanor"):
        for key, delta in a.get("relationship_failure", {}).items():
            change_demeanor(state, key, delta)
    for flag in a.get("grant_failure", []) if not success else []:
        if flag not in state["flags"]:
            state["flags"].append(flag)
    if not success and a.get("failure_observation"):
        state["observations"].append(a["failure_observation"])
    advance_opposition(state, rules, a, success)
    effects = a.get("success" if success else "failure", {})
    for key, delta in effects.items():
        state[key] = max(0, min(5, state[key] + delta))
    if rules.get("resolution") == "dxd":
        concerns = state["dxd"]["concerns"]
        dxd_conditions.add(concerns, **a.get("concern_always", {}))
        dxd_conditions.add(concerns, **a.get("concern_success" if success else "concern_failure", {}))
        before = dxd_conditions.degrees(concerns)["stress"]
        if not clock:
            dxd_conditions.recover(concerns, a.get("local_seconds", a["duration_seconds"]) // 60, **a.get("recovery", {}))
        dxd_morale.calm(state["dxd"]["morale"], safe=a.get("recovery", {}).get("safe", False) and (not rules.get("compulsory_fear") or fear_behavior.safe(state, rules)),
                        stress_degrees_removed=before - dxd_conditions.degrees(concerns)["stress"])
        # Injury Fear follows actual committed physical consequences. Reuse
        # the existing secondary Morale choice; never test a dead/unconscious PC.
        injury_morale = False
        if (a.get("danger_beat") and a.get("morale_on_injury")
                and not success and primary_result["dof"]):
            before_injury = state["dxd"]["injury"]["injury"]
            beats.record(state, rules, a, primary_result)
            a = dict(a, beat_recorded=True)
            if (state["dxd"]["injury"]["injury"] > before_injury
                    and not dxd_hitpoints.incapacitated(state["dxd"])):
                a["morale_success"] = a["morale_on_injury"]
                injury_morale = True
        if (success or injury_morale) and "morale_success" in a:
            from age_runtime.mythos import dice_allocation
            hazard = a["morale_success"]
            spec = dxd_morale.specification(hazard["kind"], hazard["trigger"])
            if (rules.get("pending_morale_choice") and rules.get("player_dice_allocation")
                    and any(dice_allocation.limits(state, rules, spec).values())):
                state["pending_morale"] = {"action":action, "compiled":copy.deepcopy(a),
                    "proposal":copy.deepcopy(proposal), "primary_result":copy.deepcopy(primary_result),
                    "success":success,
                    "activity_observers":sorted(activity_observers) if rules.get("routine_observations") else []}
                state["last_result"] = {"action":action,"success":success,"pending_morale":True}
                state["history"].append(history_entry(action, proposal, a.get("commitment")))
                return state
            resolve_secondary_morale(state, rules, a)
    return finish_resolved_action(state, rules, action, a, proposal, primary_result, success,
                                  activity_observers if rules.get("routine_observations") else [])


def resolve_secondary_morale(state, rules, a, choice=None):
    concerns = state["dxd"]["concerns"]
    hazard = a["morale_success"]
    spec = dxd_morale.specification(hazard["kind"], hazard["trigger"])
    spec["morale_event"] = a["id"] + ":morale"
    spec["inspiration"] = hazard["inspiration"]
    from age_runtime.mythos import morale_support
    support = morale_support.gather(state, rules, hazard, npc_available)
    resolve_dxd(state, rules, {"id": spec["morale_event"], "test": spec,
                               **({"dice_choice": choice} if choice is not None else {}),
                               **({"morale_support": support} if "support" in hazard else {})})
    outcome = state["dxd"]["tests"][-1]["result"]
    reaction = dxd_morale.apply(state["dxd"]["morale"], concerns,
        kind=hazard["kind"], trigger=hazard["trigger"], result=outcome,
        event=spec["morale_event"], turn=state["turn"],
        grit=state["dxd"]["skills"].get("Grit", 0))
    if not reaction["passed"]:
        state["observations"].append(hazard["reaction"])
        if "cosmic_failure" in hazard:
            revelation = hazard["cosmic_failure"]
            dxd_psychology.acquire(state["dxd"]["morale"], concerns,
                revelation=revelation["revelation"], understood=True, destabilized=True,
                disability=revelation["disability"], turn=state["turn"])


def finish_resolved_action(state, rules, action, a, proposal, primary_result, success,
                           activity_observers, *, record_history=True):
    clock = state["dxd"].get("activity")
    npc = state["npcs"].get(a.get("npc"))
    activity_observers = set(activity_observers)
    support_result = None
    if success and rules.get("native_items"):
        from age_runtime.mythos import native_items
        native_items.complete(state, rules, action)
    if success and a.get("ameliorative"):
        from age_runtime.mythos import morale_support
        support_result = morale_support.apply_recovery(state, a)
    if a.get("danger_beat") and not a.get("beat_recorded"):
        beats.record(state, rules, a, primary_result)
    if a.get("local_capability"):
        proposals.record_local(state, a, success, primary_result)
    narrative_events.complete_action(state, rules, a, success, a.get("local_seconds", a["duration_seconds"]))
    fear_behavior.calm_at_safety(state, rules)
    if clock:
        dxd_conditions.refresh_sleep_limit(state["dxd"]["concerns"], clock, state["dxd"]["attributes"])
    state["last_result"] = {"action": action, "success": success}
    if support_result is not None:
        state["last_result"]["ameliorative"] = support_result
    if "task_duration" in a:
        state["last_result"]["task_duration"] = copy.deepcopy(a["task_duration"])
    if rules.get("routine_observations"):
        available = _available_local_npcs(state, rules)
        state["routine_source"] = {"turn": state["turn"], "location": state["location"],
                                   "eligible_observers": sorted(available),
                                   "activity_observers": sorted(available & activity_observers)}
    if a.get("preparation_saved_seconds"):
        state["last_result"]["preparation_saved_seconds"] = a["preparation_saved_seconds"]
    if proposal is not None:
        if primary_result is not None:
            state["last_result"]["adjudication"] = {k: primary_result[k] for k in ("passed", "dos", "dof", "margin")}
        else:
            state["last_result"]["adjudication"] = {"passed": success, "resolution": "certain"}
        if "approach" in proposal:
            state["last_result"]["approach"] = proposal["approach"]
    if "spatial" in rules and a["route"]["seconds"]:
        state["last_result"]["transition"] = state["transitions"][-1]
    if npc is not None:
        state["last_result"]["participant"] = npc["name"]
    pacing.reconcile_scene(state, rules)
    pacing.record(state, a)
    if record_history:
        state["history"].append(history_entry(action, proposal, a.get("commitment")))
    terminal = a.get("terminal") and (success or not a.get("terminal_on_success"))
    if terminal or ("pacing" not in rules and state["turn"] >= rules["max_turns"]) or not has_playable_action(state, rules):
        state["ending"] = ending_projection(state, rules, action if terminal else "limit", action)
    return state

def event_visible(state, event, *, in_transit=False):
    """Dated world effects are independent of the observer's access."""
    return (all(flag in state["flags"] for flag in event.get("visible_requires", []))
            and not any(flag in state["flags"] for flag in event.get("visible_excludes", []))
            and (not event.get("locations") or (not in_transit and state["location"] in event["locations"])))


def advance_events(state, rules, elapsed, *, in_transit=False):
    """Apply dated events once; return only events perceptible at resolution."""
    visible = []
    for event in sorted(rules.get("events", []), key=lambda e: e["at"]):
        if event["id"] in state["events_seen"] or elapsed < datetime.fromisoformat(event["at"]):
            continue
        state["events_seen"].append(event["id"])
        from age_runtime.mythos import contextual_flags
        for location in event.get("invalidate_context", []):
            contextual_flags.invalidate(state, rules, location)
        for flag in event.get("grant", []):
            if flag not in state["flags"]:
                state["flags"].append(flag)
        progression = state.get("progression")
        if "stage" in event:
            if progression is None:
                raise ValueError("stage event requires progression")
            if not progression["arrested"] and event["stage"] > progression["stage"]:
                progression["stage"] = event["stage"]
                progression["changes"].append({"at": event["at"], "kind": "advance", "stage": event["stage"]})
                state["observations"].append(event["manifestation"])
            elif progression["arrested"]:
                state["observations"].append("The changes previously recorded appear to have stabilized for now.")
        if event_visible(state, event, in_transit=in_transit):
            visible.append(event)
            if event.get("observation"):
                state["observations"].append(event["observation"])
    return visible

def ending_projection(state, rules, reason, action):
    """Common terminal record for completed and interrupted activities."""
    if state["dxd"].get("injury") and dxd_injury.projection(state["dxd"]["injury"])["status"] == "dead":
        reason = "character_death"
    flags = rules.get("ending_flags", {
        "account_prepared": "written_account", "account_relayed": "account_relayed",
        "account_entrusted": "account_entrusted"})
    from age_runtime.mythos import aftermath
    closure = aftermath.projection(state, rules)
    return {"reason": reason, "evidence_count": len(state["discoveries"]),
            **({"aftermath": closure} if closure is not None else {}),
            **{key: flag in state["flags"] for key, flag in flags.items()},
            "epilogue": ("Your character has died. The investigation ends here." if reason == "character_death" and reason not in rules["ending_text"] else rules["ending_text"][reason]), "scores": ({} if rules.get("setting") == "Sarna Len" else scores(state, action, consequential_closure=closure is not None))}


def scores(state, action, *, consequential_closure=False):
    # Provisional trial rubric; integer tenths avoid floating point accumulation.
    truth = min(100, 10 + 8 * len(state["discoveries"]) + (10 if "written_account" in state["flags"] else 0)
                + (20 if "account_relayed" in state["flags"] else 15 if "account_entrusted" in state["flags"] else 0))
    if "dxd" in state:
        concern = dxd_conditions.degrees(state["dxd"]["concerns"])
        self_preserved = max(10, 100 - 12 * concern["stress"]
                             - 6 * concern["fatigue"] - 6 * concern["weariness"])
    else:
        raise ValueError("unsupported narrative resolver")
    if "progression" in state:
        self_preserved = max(10, self_preserved - 12 * (state["progression"]["stage"] - 1))
    if state["dxd"].get("injury") and dxd_injury.projection(state["dxd"]["injury"])["status"] == "dead":
        self_preserved = 0
    if consequential_closure:
        from age_runtime.mythos import aftermath
        self_preserved = aftermath.preservation_score(self_preserved, state["dxd"])
    contained = min(100, 10 + 18 * state["containment"])
    return {"Truth Preserved": truth / 10, "Self Preserved": self_preserved / 10,
            "Horror Contained": contained / 10}

def apply_memory(state, event, memory):
    """Enrich a committed Inspiration's wording, never its mechanics.

    Only the latest Turn's already-triggered Inspiration is eligible.
    Wording is untrusted narrative input, not a source of new facts.
    """
    if (state.get("pending_morale") or state.get("pending_inspiration")):
        raise ValueError("resolve pending Morale Test first")
    if state["ending"]:
        raise ValueError("session ended; memory editing unavailable")
    if not isinstance(event, str) or not isinstance(memory, str):
        raise ValueError("invalid memory input")
    memory = memory.strip()
    if not 1 <= len(memory) <= 280 or any(ord(ch) < 32 or ord(ch) == 127 for ch in memory):
        raise ValueError("memory must be one short printable paragraph")
    pc = state["dxd"]
    found = [x for x in pc["inspirations"] if x["turn"] == state["turn"] and x["action"] == event]
    if len(found) != 1 or found[0]["source"] != "authored":
        raise ValueError("no eligible unedited Inspiration")
    found[0]["memory"] = memory
    found[0]["source"] = "model"
    pc["memory_edits"].append({"turn": state["turn"], "event": event, "memory": memory})

def _abstract_elapsed(state, rules, request):
    """One stationary low-energy interval; use native chronological boundaries.

    Trusted GM establishes feasibility and player acceptance prospectively.
    No provision, travel, sleep initiation, safety or other new authority.
    """
    if (set(request) != {"kind", "minutes", "basis", "accepted"}
            or type(request["minutes"]) is not int or not 1 <= request["minutes"] <= 720
            or request["accepted"] is not True
            or not isinstance(request["basis"], str)
            or not 1 <= len(request["basis"].strip()) <= 240
            or len(request["basis"]) > 240
            or any(ord(c) < 32 or ord(c) == 127 for c in request["basis"])):
        raise ValueError("invalid abstract elapsed request")
    pc = state["dxd"]
    clock = pc.get("activity")
    if (state["ending"] or (state.get("pending_morale") or state.get("pending_inspiration")) or not clock
            or not rules.get("bounded_waiting") or "pacing" not in state
            or pacing.current(state) is not None
            or clock["status"] == "asleep" or dxd_hitpoints.incapacitated(pc)
            or fear_behavior.constrained(state, rules)):
        raise ValueError("abstract elapsed unavailable")
    started = datetime.fromisoformat(state["time"])
    remaining = int((datetime.fromisoformat(rules["end"]) - started).total_seconds())
    if remaining <= 0:
        raise ValueError("abstract elapsed unavailable at horizon")
    requested = request["minutes"] * 60
    state["turn"] += 1
    if rules.get("routine_observations"):
        state["routine_source"] = None
    reason = activity_segment(state, rules, min(requested, remaining),
                              "low_energy", interruptible=True, abstract=True)
    actual = int((datetime.fromisoformat(state["time"]) - started).total_seconds())
    if actual <= 0:
        raise ValueError("abstract elapsed did not advance time")
    dxd_conditions.refresh_sleep_limit(pc["concerns"], clock, pc["attributes"])
    pacing.reconcile_scene(state, rules)
    if state["time"] >= rules["end"]:
        state["ending"] = ending_projection(state, rules, "limit", "abstract_elapsed")
        reason = reason or "deadline"
    elif reason == "character_death":
        state["ending"] = ending_projection(state, rules, reason, "abstract_elapsed")
    state["last_result"] = {"action": "abstract_elapsed",
                            "success": actual == requested and reason is None,
                            "elapsed_seconds": actual,
                            **({"interrupted": reason} if reason else {})}


def _sleep_at_refuge(state, rules, request):
    """One accepted free local lodging opportunity, using existing sleep execution."""
    if (set(request) != {"kind", "fact", "accepted"}
            or request["accepted"] is not True
            or not isinstance(request["fact"], str)
            or not rules.get("narrative_establishment") or not rules.get("activity")
            or not state["dxd"].get("activity")
            or state["dxd"]["activity"]["status"] != "awake"
            or state["ending"] or (state.get("pending_morale") or state.get("pending_inspiration"))
            or dxd_hitpoints.incapacitated(state["dxd"])
            or fear_behavior.constrained(state, rules)
            or state["location"] == rules["activity"]["sleep_location"]):
        raise ValueError("local refuge sleep unavailable")
    from age_runtime.mythos import gm_facts
    # GM supplies actual permission, suitability and free accommodation;
    # the engine can check locality, knowledge and current fact identity only.
    fact = next((f for f in gm_facts.projection(state)
                 if f["id"] == request["fact"]), None)
    if (fact is None or "pc" not in fact["known_by"]
            or fact["location"] != state["location"] or "superseded_by" in fact):
        raise ValueError("local refuge sleep requires current local PC-known fact")
    # Narrow one-operation adapter; do not mutate scenario source, persist a
    # service, waive an authored charge, or declare this location Safety.
    local = dict(rules, activity=dict(rules["activity"],
                 sleep_location=state["location"], sleep_cost_cents=0))
    before = len(state["history"])
    _step(state, local, "sleep_room")
    if len(state["history"]) != before + 1 or state["history"][-1] != "sleep_room":
        raise ValueError("unexpected refuge sleep history")
    state["history"].pop()  # replay uses the outer fact-bound narrative request


def _apply_narrative(state, rules, request):
    if state.get("pending_inspiration"):
        from age_runtime.mythos import player_inspiration
        player_inspiration.finish(state, rules, request, digest, ending_projection)
        state["history"].append({"narrative": copy.deepcopy(request)})
        return
    if state.get("pending_morale"):
        if not isinstance(request, dict) or set(request) != {"kind", "dice"} or request["kind"] != "resolve_morale":
            raise ValueError("resolve pending Morale Test first")
        if state["pending_morale"].get("confirmed_damage") is True:
            from age_runtime.mythos import confirmed_damage
            confirmed_damage.resolve_pending(state, rules, request, resolve_dxd)
            state["history"].append({"narrative": copy.deepcopy(request)})
            return
        from age_runtime.mythos import dice_allocation
        pending = state["pending_morale"]
        _, choice = dice_allocation.split({"action":pending["action"], "dice":request["dice"]}, rules)
        a = pending["compiled"]
        spec = dxd_morale.specification(a["morale_success"]["kind"], a["morale_success"]["trigger"])
        dice_allocation.validate(state, rules, spec, choice)
        resolve_secondary_morale(state, rules, a, choice)
        del state["pending_morale"]
        finish_resolved_action(state, rules, pending["action"], a, pending["proposal"],
                               pending["primary_result"], pending["success"],
                               pending["activity_observers"], record_history=False)
        state["history"].append({"narrative": copy.deepcopy(request)})
        return
    from age_runtime.mythos import epistemic_shock
    if (epistemic_shock.status(state).get("delay") and isinstance(request, dict)
            and request.get("kind") in ("abstract_elapsed", "sleep_at_refuge", "identify_magic", "float_crossing", "dispel_magic", "activate_radiance", "leverage_exposure")):
        raise ValueError("ordinary Delay prevents significant action until composure returns")
    if isinstance(request, dict) and request.get("kind") == "abstract_elapsed":
        _abstract_elapsed(state, rules, request)
    elif isinstance(request, dict) and request.get("kind") == "sleep_at_refuge":
        _sleep_at_refuge(state, rules, request)
    elif isinstance(request, dict) and request.get("kind") == "confirmed_damage":
        from age_runtime.mythos import confirmed_damage
        confirmed_damage.execute(state, rules, request, resolve_dxd, ending_projection)
    elif isinstance(request, dict) and request.get("kind") == "native_adjudication":
        from age_runtime.mythos import native_adjudication
        native_adjudication.execute(state, rules, request, activity_segment, resolve_dxd, ending_projection)
    elif isinstance(request, dict) and request.get("kind") == "identify_magic":
        from age_runtime.mythos import native_identify
        native_identify.execute(state, rules, request, activity_segment)
    elif isinstance(request, dict) and request.get("kind") == "float_crossing":
        from age_runtime.mythos import native_float
        entry = native_float.execute(state, rules, request, activity_segment)
        state["last_result"] = {"action": "float_crossing", "success": entry["completed"]}
        if entry.get("interruption"):
            state["last_result"]["interrupted"] = entry["interruption"]
        if state["dxd"].get("injury") and dxd_injury.projection(state["dxd"]["injury"])["status"] == "dead":
            state["ending"] = ending_projection(state, rules, "character_death", "float_crossing")
        else:
            pacing.reconcile_scene(state, rules)
    elif isinstance(request, dict) and request.get("kind") == "dispel_magic":
        from age_runtime.mythos import native_dispel
        entry = native_dispel.execute(state, rules, request, activity_segment)
        state["last_result"] = {"action": "dispel_magic", "success": entry["completed"]}
        if entry.get("interruption"):
            state["last_result"]["interrupted"] = entry["interruption"]
        if state["dxd"].get("injury") and dxd_injury.projection(state["dxd"]["injury"])["status"] == "dead":
            state["ending"] = ending_projection(state, rules, "character_death", "dispel_magic")
        else:
            pacing.reconcile_scene(state, rules)
    elif isinstance(request, dict) and request.get("kind") == "activate_radiance":
        from age_runtime.mythos import native_items
        entry = native_items.execute(state, rules, request, activity_segment, establishment.local_entities)
        state["last_result"] = {"action": "activate_radiance", "success": entry["completed"]}
        if entry.get("interruption"):
            state["last_result"]["interrupted"] = entry["interruption"]
        if state["dxd"].get("injury") and dxd_injury.projection(state["dxd"]["injury"])["status"] == "dead":
            state["ending"] = ending_projection(state, rules, "character_death", "activate_radiance")
    elif isinstance(request, dict) and request.get("kind") == "leverage_exposure":
        from age_runtime.mythos import pc_leverage
        pc_leverage.expose(state, rules, request)
    elif isinstance(request, dict) and request.get("kind") == "drama_award":
        from age_runtime.mythos import drama_awards
        drama_awards.record(state, request)
    elif isinstance(request, dict) and request.get("kind") == "drama_circumstance":
        from age_runtime.mythos import drama_awards
        drama_awards.record_circumstance(state, rules, request)
    else:
        pacing.control(state, rules, request)
    state["history"].append({"narrative": copy.deepcopy(request)})


def narrative_step(state, request):
    result = copy.deepcopy(state)
    _, rules = effective_source(result)
    _apply_narrative(result, rules, request)
    return result

def narrative(path, request, revision):
    # Stamp new live operations, never historical replay. Pure narrative_step
    # applies the exact supplied request; callers may opt in with the same marker.
    if isinstance(request, dict) and request.get("kind") == "native_adjudication":
        request = dict(request)
        request.setdefault("activity_receipt", "v1")
    return _commit(path, revision, narrative_step, request)

def _apply_dialogue(state, rules, request):
    if state.get("pending_inspiration"):
        raise ValueError("resolve pending Inspiration Test first")
    blocker = epistemic.pc_dialogue_blocker(state, rules)
    if blocker:
        raise ValueError(blocker)
    epistemic.record(state, rules, request, npc_available)
    from age_runtime.mythos import pc_leverage
    pc_leverage.record_disclosure(state, rules, state["dialogue"][-1])
    npc_time.interrupt(state, request["npc"])
    state["history"].append({"dialogue": copy.deepcopy(request)})


def dialogue_step(state, request):
    result = copy.deepcopy(state)
    _, rules = effective_source(result)
    _apply_dialogue(result, rules, request)
    return result

def dialogue(path, request, revision):
    return _commit(path, revision, dialogue_step, request)

def _apply_establishment(state, rules, request):
    if (state.get("pending_morale") or state.get("pending_inspiration")):
        raise ValueError("resolve pending Morale Test first")
    if state["ending"]:
        raise ValueError("session ended; further establishment unavailable")
    if isinstance(request, dict) and set(request) == {"spatial_extension"}:
        from age_runtime.mythos import spatial_extension
        spatial_extension.record(state, rules, request["spatial_extension"])
        state["history"].append({"establish": copy.deepcopy(request)})
        return
    if isinstance(request, dict) and set(request) == {"continuing_pressure"}:
        from age_runtime.mythos import continuing_pressure
        continuing_pressure.record(state, rules, request["continuing_pressure"])
        state["history"].append({"establish": copy.deepcopy(request)})
        return
    if isinstance(request, dict) and set(request) == {"adventure_xp"}:
        from age_runtime.mythos import adventure_xp
        adventure_xp.record(state, rules, request["adventure_xp"])
        state["history"].append({"establish": copy.deepcopy(request)})
        return
    if isinstance(request, dict) and set(request) == {"npc_morale"}:
        from age_runtime.mythos import npc_morale
        npc_morale.record(state, rules, request["npc_morale"], npc_available, establishment.text)
        state["history"].append({"establish": copy.deepcopy(request)})
        return
    if isinstance(request, dict) and set(request) == {"npc_crisis_response"}:
        from age_runtime.mythos import npc_response
        npc_response.schedule(state, rules, request["npc_crisis_response"], npc_available, establishment.text)
        state["history"].append({"establish": copy.deepcopy(request)})
        return
    if isinstance(request, dict) and set(request) == {"crucible_xp"}:
        from age_runtime.mythos import crucible_drive
        crucible_drive.record(state, rules, request["crucible_xp"])
        state["history"].append({"establish": copy.deepcopy(request)})
        return
    if isinstance(request, dict) and set(request) in ({"gm_fact"}, {"gm_fact_disclosure"}):
        # GM world establishment is independent of PC action capability.
        # Replay uses the same operation; no native effects are inferred.
        if not rules.get("narrative_establishment"):
            raise ValueError("GM fact establishment unavailable")
        from age_runtime.mythos import gm_facts
        if "gm_fact" in request:
            gm_facts.record(state, rules, request["gm_fact"])
        else:
            gm_facts.disclose(state, rules, request["gm_fact_disclosure"])
        state["history"].append({"establish": copy.deepcopy(request)})
        return
    if isinstance(request, dict) and set(request) == {"dramatic_timing_lock"}:
        from age_runtime.mythos import events
        events.lock_timing(state, rules, request["dramatic_timing_lock"])
        state["history"].append({"establish": copy.deepcopy(request)})
        return
    if isinstance(request, dict) and set(request) == {"dramatic_timing"}:
        from age_runtime.mythos import events
        events.timing_adjustment(state, rules, request["dramatic_timing"])
        state["history"].append({"establish": copy.deepcopy(request)})
        return
    if isinstance(request, dict) and set(request) == {"assisted_awakening"}:
        medical.awaken(state, rules, request["assisted_awakening"], npc_available, establishment.text)
        state["history"].append({"establish": copy.deepcopy(request)})
        return
    if isinstance(request, dict) and set(request) == {"medical_treatment"}:
        medical.schedule_treatment(state, rules, request["medical_treatment"], npc_available, establishment.text)
        state["history"].append({"establish": copy.deepcopy(request)})
        return
    if isinstance(request, dict) and set(request) == {"medical_bandage"}:
        medical.schedule(state, rules, request["medical_bandage"], npc_available, establishment.text)
        state["history"].append({"establish": copy.deepcopy(request)})
        return
    # Existing NPC-only handlers validate their own actors and dependencies.
    # Do not use PC conditions as an additional restriction on those actions.
    independent_npc = establishment.independent_npc_operation(rules, request)
    if not independent_npc and dxd_injury.incapacitated(state["dxd"].get("injury")):
        raise ValueError("physical incapacity prevents ordinary establishment")
    if not independent_npc and fear_behavior.constrained(state, rules):
        raise ValueError("compulsory Fear prevents ordinary establishment until Safety")
    if isinstance(request, dict) and set(request) == {"demeanor_review"}:
        from age_runtime.mythos import demeanor_review
        demeanor_review.record(state, rules, request["demeanor_review"], npc_available, change_demeanor)
    elif isinstance(request, dict) and set(request) == {"consequential_demeanor"}:
        consequential_demeanor(state, rules, request["consequential_demeanor"])
    elif isinstance(request, dict) and set(request) == {"social_demeanor"}:
        social_demeanor(state, rules, request["social_demeanor"])
    else:
        establishment.record(state, rules, request, npc_available)
    if not (isinstance(request, dict) and set(request) in ({"pc_objective"}, {"mystery"})):
        npc_agenda.observe_boundary(state, rules)
    state["history"].append({"establish": copy.deepcopy(request)})


def establish_step(state, request):
    result = copy.deepcopy(state)
    _, rules = effective_source(result)
    _apply_establishment(result, rules, request)
    return result

def batch_step(state, request):
    """Apply ordered, nonmechanical operations to an isolated checkpoint.

    Constituent history entries retain existing replay and sequence semantics.
    No partial checkpoint is returned or saved on failure.
    """
    _, rules = effective_source(state)
    if not rules.get("narrative_batch") or state["ending"]:
        raise ValueError("narrative batch unavailable")
    if not isinstance(request, dict) or set(request) != {"operations"}:
        raise ValueError("invalid narrative batch")
    operations = request["operations"]
    if not isinstance(operations, list) or not 1 <= len(operations) <= 24:
        raise ValueError("narrative batch requires 1 to 24 operations")
    # Existing validators and history writers remain authoritative. One
    # private working copy suffices for the whole atomic batch.
    result = copy.deepcopy(state)
    for index, op in enumerate(operations, 1):
        if not isinstance(op, dict) or len(op) != 1:
            raise ValueError(f"invalid narrative operation {index}")
        try:
            if isinstance(op.get("establish"), dict) and "spatial_extension" in op["establish"]:
                raise ValueError("spatial extension requires standalone establishment")
            if (result["dxd"].get("activity", {}).get("status") == "asleep"
                    and ("establish" not in op or not establishment.independent_npc_operation(rules, op["establish"]))):
                raise ValueError("sleep permits only independent NPC establishment in a narrative batch")
            if "dialogue" in op:
                _apply_dialogue(result, rules, op["dialogue"])
            elif "establish" in op:
                _apply_establishment(result, rules, op["establish"])
            else:
                raise ValueError("unsupported narrative operation")
        except ValueError as exc:
            raise ValueError(f"narrative operation {index}: {exc}") from exc
    return result

def routine_living_step(state, request):
    """Compress an accepted routine itinerary using only existing authority.

    Each constituent retains its own replay record. The report is transient;
    no invented meal, travel, recovery or expenditure effects are inferred.
    """
    if (not isinstance(request, dict)
            or set(request) != {"basis", "accepted", "provisioned", "steps"}
            or request["accepted"] is not True or request["provisioned"] is not True
            or not isinstance(request["basis"], str)
            or not 1 <= len(request["basis"].strip()) <= 240
            or len(request["basis"]) > 240
            or any(ord(c) < 32 or ord(c) == 127 for c in request["basis"])
            or not isinstance(request["steps"], list)
            or not 1 <= len(request["steps"]) <= 24):
        raise ValueError("invalid routine living request; acceptance and adequate provisions required")
    _, rules = effective_source(state)
    # Validate the whole request before any work; later real-world availability
    # changes are distinct from malformed instructions.
    for step in request["steps"]:
        if not isinstance(step, dict):
            raise ValueError("invalid routine step")
        kind = step.get("kind")
        if kind == "elapsed":
            valid = (set(step) == {"kind", "minutes"}
                     and type(step["minutes"]) is int and 1 <= step["minutes"] <= 720)
        elif kind == "move":
            valid = (set(step) == {"kind", "destination"}
                     and isinstance(step["destination"], str)
                     and step["destination"] in rules["locations"])
        elif kind in ("meal", "rest", "sleep", "continue_sleep"):
            valid = set(step) == {"kind"}
        else:
            valid = False
        if not valid:
            raise ValueError("invalid routine step")
    if (state["ending"] or (state.get("pending_morale") or state.get("pending_inspiration")) or "pacing" not in state
            or pacing.current(state) is not None or not state["dxd"].get("activity")
            or not rules.get("bounded_waiting")):
        raise ValueError("routine living unavailable")
    result = copy.deepcopy(state)
    started = result["time"]
    initial_resources = dict(result["resources"])
    completed = 0
    reason = "completed"
    for step in request["steps"]:
        pc = result["dxd"]
        if (result["ending"] or (result.get("pending_morale") or result.get("pending_inspiration"))
                or dxd_hitpoints.incapacitated(pc)
                or fear_behavior.constrained(result, rules)):
            reason = "native_restriction"
            break
        kind = step["kind"]
        asleep = pc["activity"]["status"] == "asleep"
        if asleep != (kind == "continue_sleep"):
            reason = "activity_changed"
            break
        before_time = result["time"]
        before_observations = len(result["observations"])
        if kind == "elapsed":
            _apply_narrative(result, rules, {"kind": "abstract_elapsed",
                "minutes": step["minutes"], "basis": request["basis"], "accepted": True})
        else:
            if kind == "move":
                action = "move:" + step["destination"]
            else:
                action = {"meal": "buy_meal", "rest": "rest_room",
                          "sleep": "sleep_room", "continue_sleep": "continue_sleep"}[kind]
            offer = next((a for a in options(result, rules) if a["id"] == action), None)
            if offer is None:
                reason = "routine_unavailable"
                break
            # Movement is limited to a clear route inside one authored zone.
            # No implicit cross-zone excursion, transit fee or new access.
            if kind == "move":
                nodes = rules.get("spatial", {}).get("nodes", {})
                route = offer.get("route", {})
                origin_zone = nodes.get(result["location"], {}).get("zone")
                if (not origin_zone or not route.get("nodes")
                        or any(nodes[n]["zone"] != origin_zone for n in route["nodes"])
                        or any(t != "Clear" for t in route["terrain"])):
                    reason = "nonlocal_route"
                    break
            elif (offer.get("location", result["location"]) != result["location"]
                  or offer.get("route", {}).get("seconds", 0)):
                reason = "local_service_required"
                break
            # Never use a routine wrapper to run an authored Test or terminal
            # action. Existing reviewed service costs/effects remain intact.
            if offer.get("test") or offer.get("terminal") or offer.get("npc"):
                reason = "consequential_action"
                break
            finish = datetime.fromisoformat(before_time) + timedelta(seconds=offer["duration_seconds"])
            if any(e.get("interrupt_activity") and e["id"] not in result["events_seen"]
                   and datetime.fromisoformat(before_time) < datetime.fromisoformat(e["at"]) < finish
                   and event_visible(result, e, in_transit=kind == "move")
                   for e in rules.get("events", [])):
                reason = "known_interrupt_boundary"
                break
            result = _step(result, rules, action)
        if result["time"] <= before_time:
            raise ValueError("routine step failed to advance time")
        completed += 1
        if result["ending"]:
            reason = "terminal"
            break
        if (result.get("pending_morale") or result.get("pending_inspiration")):
            reason = "pending_decision"
            break
        if result["last_result"].get("interrupted") or not result["last_result"]["success"]:
            reason = "interruption"
            break
        # At an exact completion tie the work succeeds, but do not chain
        # another routine step past a newly perceived reviewed consequence.
        if kind in ("elapsed", "meal", "rest") and any(
                rules["event_clocks"][key]["observation"] in result["observations"][before_observations:]
                for key in rules.get("clock_response_windows", ())):
            reason = "observation"
            break
    if not completed:
        raise ValueError("no routine step committed: " + reason)
    return result, {"started": started, "ended": result["time"],
                    "elapsed_seconds": int((datetime.fromisoformat(result["time"]) -
                                            datetime.fromisoformat(started)).total_seconds()),
                    "executed_steps": completed, "requested_steps": len(request["steps"]),
                    "stop": reason, "last_result": copy.deepcopy(result["last_result"]),
                    "resource_changes": {k: result["resources"][k] - v
                                         for k, v in initial_resources.items()
                                         if result["resources"][k] != v}}


def routine_living(path, request, revision):
    report = {}
    def transition(state, request):
        result, summary = routine_living_step(state, request)
        report.update(summary)
        return result
    public = _commit(path, revision, transition, request)
    public["routine_living"] = report
    return public


def time_skip_step(state, request):
    """Compose ordinary legal activity steps on an isolated checkpoint.

    Return (state, transient report). History contains only native actions;
    the report is not checkpoint authority. Stop conservatively at existing
    operation boundaries. This pilot does not subdivide native actions.
    """
    if (not isinstance(request, dict) or set(request) != {"mode", "minutes", "accepted_wait"}
            or request["mode"] not in ("waiting", "sleep", "incapacitated")
            or type(request["minutes"]) is not int or not 1 <= request["minutes"] <= 720
            or type(request["accepted_wait"]) is not bool
            or request["accepted_wait"] != (request["mode"] == "waiting")):
        raise ValueError("invalid time-skip request; waiting requires explicit acceptance")
    _, rules = effective_source(state)
    if state["ending"] or (state.get("pending_morale") or state.get("pending_inspiration")) or not state["dxd"].get("activity"):
        raise ValueError("time-skip unavailable")
    result = copy.deepcopy(state)
    mode = request["mode"]
    start = datetime.fromisoformat(result["time"])
    budget = request["minutes"] * 60
    steps = 0
    reason = "operation_limit"

    def choices(current):
        return {a["id"] for a in options(current, rules) if not a["id"].startswith("wait:")}

    while steps < 48:
        elapsed = int((datetime.fromisoformat(result["time"]) - start).total_seconds())
        if elapsed >= budget:
            reason = "duration_reached"
            break
        pc = result["dxd"]
        incapacitated = dxd_hitpoints.incapacitated(pc)
        sleeping = pc["activity"]["status"] == "asleep"
        if ((mode == "incapacitated" and not incapacitated)
                or (mode == "sleep" and (incapacitated or not sleeping))
                or (mode == "waiting" and (incapacitated or sleeping or fear_behavior.constrained(result, rules)))):
            reason = "activity_changed"
            break
        legal = options(result, rules)
        eligible = [a for a in legal if
                    (a["id"].startswith("wait:") if mode == "waiting" else
                     a["id"] == ("continue_sleep" if mode == "sleep" else "await_assistance"))
                    and a.get("location", result["location"]) == result["location"]
                    and not a.get("route", {}).get("seconds", 0)
                    and 0 < a["duration_seconds"] <= budget - elapsed]
        if not eligible:
            reason = "no_fitting_activity"
            break
        action = min(eligible, key=lambda a: (a["duration_seconds"], a["id"]))
        before_time = result["time"]
        before_observations = len(result["observations"])
        before_choices = choices(result)
        result = _step(result, rules, action["id"])
        steps += 1
        if not before_time < result["time"]:
            raise ValueError("time-skip activity failed to advance time")
        if result["ending"]:
            reason = "terminal"
            break
        if (result.get("pending_morale") or result.get("pending_inspiration")):
            reason = "pending_decision"
            break
        if result["last_result"].get("interrupted") or not result["last_result"]["success"]:
            reason = "interruption"
            break
        if len(result["observations"]) != before_observations:
            reason = "observation"
            break
        if choices(result) != before_choices:
            reason = "choices_changed"
            break
        if result["time"] >= rules["end"]:
            reason = "horizon"
            break
        if int((datetime.fromisoformat(result["time"]) - start).total_seconds()) >= budget:
            reason = "duration_reached"
            break
    if not steps:
        raise ValueError("no legal time-skip activity fits request")
    return result, {"mode": mode, "started": start.isoformat(), "ended": result["time"],
                    "requested_seconds": budget,
                    "elapsed_seconds": int((datetime.fromisoformat(result["time"]) - start).total_seconds()),
                    "operations": steps, "stop": reason}


def time_skip(path, request, revision):
    """Verify/replay and save atomically through the existing commit boundary."""
    report = {}
    def transition(state, request):
        result, summary = time_skip_step(state, request)
        report.update(summary)
        return result
    public = _commit(path, revision, transition, request)
    public["time_skip"] = report
    return public


def establish(path, request, revision):
    transition = batch_step if isinstance(request, dict) and "operations" in request else establish_step
    return _commit(path, revision, transition, request)

def verify(state):
    """Replay against a single source snapshot, never the caller's state.

    Preserve the historic ordering of Inspiration edits and all constituent
    operations. Each transition receives its own rules copy because legacy
    helpers may attach references from authored action records to state.
    """
    sid = state["scenario"]
    story, rules = load(sid)
    if state.get("source") != digest([story, rules]):
        raise ValueError("session source revision mismatch; use matching scenario sources or start a fresh session")
    level = state.get("opportunity_latitude")
    if "opportunity_latitude" in state:
        latitude.validate(level)
    replay = _initial(sid, state["seed"], copy.deepcopy(story), copy.deepcopy(rules),
                      opportunity_latitude=level)
    edits = state["dxd"]["memory_edits"]
    cursor = 0
    for entry in state["history"]:
        operation = copy.deepcopy(entry)
        from age_runtime.mythos import spatial_extension
        _, config = spatial_extension.effective(replay, copy.deepcopy(story), copy.deepcopy(rules))
        if isinstance(operation, dict) and "establish" in operation:
            _apply_establishment(replay, config, operation["establish"])
            continue
        if isinstance(operation, dict) and "dialogue" in operation:
            _apply_dialogue(replay, config, operation["dialogue"])
            continue
        if isinstance(operation, dict) and "narrative" in operation:
            _apply_narrative(replay, config, operation["narrative"])
            if operation["narrative"].get("kind") in ("resolve_morale", "abstract_elapsed"):
                while cursor < len(edits) and edits[cursor]["turn"] == replay["turn"]:
                    e = edits[cursor]
                    apply_memory(replay, e["event"], e["memory"])
                    cursor += 1
            continue
        if isinstance(operation, dict) and "commitment" in operation:
            replay = _step(replay, config, operation["action"], operation.get("proposal"), operation["commitment"])
        elif isinstance(operation, dict):
            proposal = operation["proposal"]
            replay = _step(replay, config, proposal["action"], proposal)
        else:
            replay = _step(replay, config, operation)
        while not (replay.get("pending_morale") or replay.get("pending_inspiration")) and cursor < len(edits) and edits[cursor]["turn"] == replay["turn"]:
            e = edits[cursor]
            apply_memory(replay, e["event"], e["memory"])
            cursor += 1
    if cursor != len(edits) or replay != state:
        raise ValueError("session replay mismatch")


def view(state, *, full_history=False):
    _, rules = effective_source(state)
    return projections.player_view(state, rules, options(state, rules),
                                   npc_available, digest, DEMEANORS,
                                   full_history=full_history)


def gm_context(state, *, compact=False):
    story, rules = effective_source(state)
    legal = options(state, rules)
    packet = projections.referee_view(state, story, rules, legal,
                                      npc_available, digest, DEMEANORS,
                                      compact=compact)
    from age_runtime.mythos import fictional_scope
    packet["referee"]["fictional_scope"] = fictional_scope.GUIDANCE
    if compact:
        packet["history_scope"]["guidance"] = (
            "Counts describe entries trimmed from direct GM history collections relative to the "
            "noncompact GM packet, not all history absent from this packet. Some records may "
            "also appear in contextual memory or the player surface. Both modes have bounded "
            "views; retrieve relevant older material through scoped Memory Book or full GM context."
        )
    if compact and not state["ending"]:
        from age_runtime.mythos import narrative_memory
        public = projections.player_view(state, rules, legal, npc_available,
                                         digest, DEMEANORS, full_history=True)
        participants = [p["id"] for p in packet["referee"]["participants"]]
        packet["referee"]["contextual_memory"] = narrative_memory.contextual_projection(
            state, public, rules, participants)
    if rules.get("narrative_establishment"):
        from age_runtime.mythos import gm_facts
        packet["referee"]["gm_facts"] = gm_facts.context(state, compact=compact)
        if compact:
            # This collection is added after compact_history has run.
            omitted = len(state.get("gm_facts", [])) - len(packet["referee"]["gm_facts"])
            if omitted:
                packet["history_scope"]["omitted_counts"]["gm_facts"] = omitted
        packet["referee"]["gm_fact_authority"] = (
            "Use establish gm_fact to record new descriptive world truth: id fact:..., location or null, "
            "description, basis, known_by actor IDs (empty means GM only), optional supersedes current fact ID. "
            "Use gm_fact_disclosure with id, known_by, basis for newly earned knowledge. "
            "Facts are persistent GM adjudications, not native state changes or automatic player knowledge. "
            "Reconcile authored options with established facts; use native operations for material mechanics. "
            "Retrieve older facts through Memory Book kind=gm_fact, scope=gm or player; actor filter selects knowledgeable actors."
        )
    if rules.get("medical_treatment") and not state["ending"]:
        packet["referee"]["medical_treatment"] = {
            "reviewed_case": copy.deepcopy(rules["medical_treatment"]),
            "supplies": copy.deepcopy(state["medical_supplies"]),
            "events": [copy.deepcopy(e) for e in state["timed_detail_events"]
                       if e.get("authority") == "medical_treatment"],
            "guidance": "Establish actual local care, consent and clinic supplies; use medical_treatment with npc, fact, basis. Resolve the actual caregiver's Medic Test on completed work. One reviewed accident application; no ordinary bandaging healing or assumed full recuperation."}
    from age_runtime.mythos import native_silver
    if native_silver.enabled(rules) and not state["ending"]:
        packet["referee"]["silver_settlement_authority"] = (
            "Use money as Adventure stakes and extraordinary reward; compress routine transactions. "
            "After actual agreed settlement (not promise, proposed price, loan or recap), establish a "
            "current local fact known to both PC and counterparty. Use establish silver_transaction "
            "with id txn:..., fact, npc, kind receipt/expense/purchase, positive integer silver, "
            "pc_authorization, npc_confirmation, basis. Purchase also requires object: an actual "
            "ordinary seller-owned, seller-held local object delivered to PC with title. "
            "Check ability and authority to pay, actual consent and negotiated terms; never credit "
            "an authored reward again or invent receipts for unsupported obligations. "
            "Native purse and custody are authoritative; no automatic XP or extra time."
        )
        packet["referee"]["recent_silver_transactions"] = native_silver.projection(state)
    if rules.get("native_magic") and not state["ending"]:
        packet["referee"]["ordinary_mana_review"] = (
            "Current Sarna Len ordinary magical use: first living mana and exhalation, no extra AP; "
            "Flow exchanges one additional actual mana per AP reduced, up to Spell Level and AP. "
            "Available Mana is highest eligible current source, not sum. Further personal living mana "
            "requires VSE and Zedsurge/Cellburn review; dead mana cannot ignite. Actual spent mana "
            "adds Fatigue, living adds Rads; spawned specialization output is not spendable reserve or Flow. "
            "Check ownership, attunement, actual connectivity, effect, specialization and timing before use. "
            "Only invoke reviewed native operation for its supported costs/effects; do not infer Flow, "
            "external sources, nitcache, Cellburn or specialization effects from a generic capability quote. "
            "Report unresolved native authority rather than asserting a cast or manually patching resources."
        )
    from age_runtime.mythos import session_resources
    if session_resources.enabled(rules) and not state["ending"]:
        packet["referee"]["session_resource_authority"] = (
            "Only at a confirmed actual next game session after intervening play and a closed Spotlight: "
            "narrative-request kind next_session, confirmation 'begin next game session'. "
            "Atomically expire unspent Drama, replace ordinary PC Favor with reviewed starting pool, "
            "and advance game-session index without fictional time or other recovery. "
            "Do not invoke on sleep, checkpoint restoration, Scene changes or ordinary Spotlight completion. "
            "No simulated downtime or Major NPC/Deity exception in this profile."
        )
    from age_runtime.mythos import adventure_xp, continuing_pressure, demeanor_review
    if demeanor_review.enabled(rules) and not state["ending"]:
        packet["referee"]["demeanor_review_authority"] = demeanor_review.GUIDANCE
        packet["referee"]["first_impressions"] = copy.deepcopy(state.get("first_impressions", {}))
        packet["referee"]["earned_demeanor"] = copy.deepcopy([e for e in state["relationship_changes"]
                                                           if e.get("source") == "earned_conduct"])
    if continuing_pressure.enabled(rules) and not state["ending"]:
        packet["referee"]["continuing_pressure_authority"] = continuing_pressure.GUIDANCE
        packet["referee"]["continuing_pressure"] = continuing_pressure.projection(state)
    if adventure_xp.enabled(rules) and not state["ending"]:
        packet["referee"]["adventure_xp_authority"] = adventure_xp.GUIDANCE
        packet["referee"]["adventure_xp_awards"] = copy.deepcopy(state["dxd"].get("adventure_awards", []))
        review = adventure_xp.review(state, rules)
        if review is not None:
            packet["referee"]["adventure_xp_review"] = review
    if rules.get("bounded_waiting") and "pacing" in state and not state["ending"]:
        packet["referee"]["abstract_elapsed_authority"] = (
            "Trusted GM narrative-request: kind abstract_elapsed, minutes 1–720, "
            "basis (short private explanation), accepted true. Stationary low-energy interval only; "
            "close active Spotlight first and establish player acceptance and feasibility. "
            "Do not cross known consequential decisions or hazards; native boundaries and visible "
            "interrupting events may stop early. No travel, safe recovery, provisioning or sleep initiation. "
            "Inspect actual elapsed time and result; never assume requested time passed."
        )
    if rules.get("narrative_establishment") and rules.get("activity") and not state["ending"]:
        packet["referee"]["local_refuge_sleep_authority"] = (
            "GM narrative-request: kind sleep_at_refuge, fact (current local PC-known GM fact), accepted true. "
            "Establish actual available free lodging, permission, suitability and player acceptance; "
            "use normal sleep_room at the authored sleep location. Native sleep duration, interruptions, "
            "waking and recovery apply. Does not declare Safety or grant additional recovery."
        )
    if rules.get("bounded_waiting") and "pacing" in state and not state["ending"]:
        packet["referee"]["routine_living_authority"] = (
            "GM routine-living request: basis, accepted true, provisioned true, steps (1–24). "
            "Steps: elapsed with minutes 1–720; move with destination in same clear zone; "
            "meal, rest, sleep, continue_sleep at actual legal local services. "
            "Use only accepted feasible routine between closed Spotlights. Adequate nutrition, "
            "hydration, known urgent commitments and hazards require GM review; do not use when deprived. "
            "Existing costs and native recovery apply. Inspect actual executed steps, time and stop; "
            "do not narrate unexecuted steps. No new service, nutrition effect or horizon authority."
        )
    if "story_horizon" in rules:
        packet["referee"]["story_horizon"] = {
            **rules["story_horizon"],
            "guidance": "Advisory end is an experiment reference, not an in-world deadline. "
            "Execution end is a hard trial cap, not a dramatic objective. "
            "Preserve actual dated events, windows, obligations, early closure and death. "
            "Use existing new_scene for a genuine later occurrence in the same frame; "
            "do not close the game session or reset resources merely because days passed."
        }
    if hooks.occurrence_enabled(rules) and not state["ending"]:
        packet["referee"]["reviewed_ad_hoc_hooks"] = {
            key: {"fact": rules["character_hooks"][key]["fact"],
                  "adjtn": -rules["character_hooks"][key]["dm"],
                  "scope": copy.deepcopy(scope),
                  "emphasis_available": not hooks.already_awarded(state, rules, key)}
            for key, scope in rules["ad_hoc_character_hooks"].items()
        }
        packet["referee"]["reviewed_ad_hoc_hook_authority"] = (
            "During an active Spotlight consider relevant recorded character facts, not only authored actions. "
            "For an uncertain native_adjudication Test with a reviewed scope, explain a favorable Cue +1 DM "
            "or materially adverse Character Emphasis (listed adjTN, 5/10/20 XP) as appropriate. "
            "Obtain actual player choice; submit ad_hoc_hook with id, mode cue/emphasis, accepted true, "
            "basis (actual PC-known relevance and choice). Do not stack both expressions or duplicate a "
            "controlling modifier. No invented Hook ID, automatic consent or XP without a resolved Test. "
            "Awards use actual Scene occurrence, not frame label; do not create Scenes to farm XP. "
            "Review Drama candidates before closing the Spotlight. Other free-form character facts remain "
            "GM guidance, not executable reviewed Hook scopes."
        )
    from age_runtime.mythos import npc_morale
    if npc_morale.enabled(rules) and not state["ending"]:
        packet["referee"]["npc_morale_review"] = npc_morale.projection(state, rules)
        packet["referee"]["npc_morale_authority"] = (
            "For local significant NPCs with native pools, identify actual Bravery, Fear or Shock "
            "trigger before resolving the intended Action. Establish actor-known local fact, then "
            "establish npc_morale with npc, fact, kind, trigger, context combat/safety/peril, "
            "intended_action and basis. NPC rolls own POW with applicable native Hindrances; "
            "no Favor in this Fear! pilot, no friend/leader support or unsupported modifiers. "
            "Inspect actual Stress, Fear, lost Actions and interrupted work. On failed Bravery in combat "
            "forfeit one Action and hand off to the next actual Initiative participant; on failed Shock "
            "forfeit the reported Actions or idle Combat Turns in Safety. Adjudicate exact order and "
            "duration externally; do not invent an Initiative queue, arbitrary time advance or safe route. "
            "Same-boundary new work is blocked after combat lost Actions; this is not full enforcement. "
            "Observe compulsory Fear behavior and actual safe retreat when applicable. Preserve independent "
            "NPC goals and actual perception; private receipts do not constitute PC knowledge."
        )
    from age_runtime.mythos import confirmed_damage
    if confirmed_damage.enabled(rules) and not state["ending"]:
        packet["referee"]["confirmed_damage_authority"] = (
            "Reviewed diagnostic source only: ordinary unarmored incoming impact 1D+2, "
            "not a general weapon or attack. After an actual separately resolved Hit and elapsed exchange, "
            "establish a current local PC-known Hit fact and use confirmed_damage with fact, "
            "source reviewed_impact, confirmation 'confirmed hit; ordinary unarmored impact'. "
            "Do not convert failed Narrative defense into a Hit. No arbitrary ratings, time advance, "
            "or secondary Damage declaration. Inspect actual loss and resolve pending Fear with "
            "the existing explicit dice choice before further play. Injury takes precedence over "
            "Mortified when both apply. Other sources, protection, tactical modifiers, actor damage "
            "and actual ten-second Turn accounting are not qualified."
        )
    if rules.get("narrative_establishment") and state["dxd"].get("activity") and not state["ending"]:
        packet["referee"]["native_adjudication_authority"] = (
            "Trusted GM narrative-request native_adjudication: current local PC-known fact, "
            "basis, stakes, seconds 1–3600, resolution test/morale/certain. "
            "Test: owned attribute/skill/traits, tn (contextual input 1–46), significance, decision, optional narrative; "
            "Resolve applicable Damage and Injury through DXD; commit resolved Injury and Concern exposure in the actual outcome branch. "
            "Morale: native kind/trigger; certain: exposure only. "
            "Declare perceivable stakes and obtain actual player intent/allocation before execution; "
            "explicit dice including zero when eligible. One adjudication per fact. "
            "Default to Narrative Combat: meaningful objective, actual opposing actors who can reach it, "
            "one shared approximate Beat duration and the PC's applicable Test. When an NPC initiates an Action, "
            "the PC remains Active for the Narrative Test as Defender/Target; NPC opposition adjusts TN=7 "
            "using applicable signed DMs and dice conversion (extra Base/Bonus +3, Penalty -3). "
            "For unopposed tasks use Core difficulty: Easy 4, Average 7, Hard 10, Very Hard 13, Extremely Hard 16, Difficult 19, Very Difficult 22, Extremely Difficult 25, Formidable 28, Unlikely 37, Improbable 46. Set task difficulty before character competence. Create intrinsically difficult Adventure tasks from creative stimuli; do not default every meaningful Test to 7. Set the TN before resolution and apply DMs and chosen resources normally. Use narrative=true where applicable; PC penalties are converted natively. "
            "Do not charge those NPC or PC modifiers twice or roll an additional NPC Test. "
            "Zoom to Hybrid only for pivotal precise strikes, Damage, Reacts or movement, then resume Beats. "
            "A failed defense is not automatically an exact Hit or Damage. Commit supported resolved consequences; "
            "identify missing native authority explicitly; the ordinary Damage arithmetic helper is not a gameplay operation. "
            "Inspect actual result and interruptions; see GM protocol."
        )
    if rules.get("player_inspiration"):
        packet["referee"]["player_inspiration_authority"] = (
            "Opt-in single-session generic unopposed Test pilot. On pending_test kind inspiration, "
            "show the initial failure; ask Player to decline or provide a relevant flashback. "
            "Submit resolve_inspiration with accepted=false, or accepted=true, memory and basis "
            "after GM review. No other action, awards, time or narration of final consequences until resolved. "
            "For a later genuinely similar Test, use inspiration_cues [{id,basis}] with recorded memory ID; "
            "GM reviews relevance and actual Player use. No automatic new Flashback.")
    if rules.get("narrative_establishment") and not state["ending"]:
        if rules.get("npc_travel"):
            packet["referee"]["reviewed_npc_route_authority"] = (
                "npc_travel may additionally supply route_fact and route_nodes together: a current "
                "actor-known fact at the origin establishing actual access knowledge and exact authored "
                "ordered path. Actual gates/time and later closure are checked; no automatic PC knowledge.")
        if rules.get("epistemic_dialogue"):
            packet["referee"]["reviewed_contact_authority"] = (
                "For spontaneous co-located available Major NPC contact, establish a current mutual local "
                "fact and include contact_fact in dialogue; same-turn replies can use it. No automatic "
                "proposition, relationship effect or XP. Later turns review contact anew if needed.")
    if rules.get("epistemic_shock") and not state["ending"]:
        from age_runtime.mythos import epistemic_shock
        packet["referee"]["epistemic_shock_authority"] = epistemic_shock.GUIDANCE
        packet["referee"]["epistemic_shock_ledger"] = copy.deepcopy(state["dxd"].get("epistemic_shock", []))
    if (rules.get("injury_accounting") == "cumulative_v1" and
            "native_adjudication_authority" in packet["referee"]):
        packet["referee"]["native_adjudication_authority"] += (
            " Reviewed D2a unarmored hard-ground falls may use fall instead of injury in an exposure/branch: "
            "height_index (-9 to 13, net after actual mitigation), attentive (bool), "
            "unarmored_hard_ground (true), stun_alert_v1 (true for new reviewed falls). Runtime rolls and applies HP/Bodypoint loss. "
            "With stun_alert_v1, resolve zero-effective-HP Alert and minute rechecks until HP recovery or incapacity; "
            "inspect actual Alert and unconsciousness. Legacy falls may report stun_alert_unresolved. "
            "Tactical Delay duration, temporary Pain/Fazed/Injured modifiers, armor and other collisions remain incomplete. "
            "Do not imply full Stun resolution or add duplicate Injury. "
            "Use appropriate Morale triggers and stop for unresolved material consequences. "
            "For a homogeneous accepted active interval use strain: exertion=true for 1D Fatigue per completed 10 seconds, "
            "stress_interval_seconds=60/600/3600 for +1 Stress per completed interval of hostile exposure; either or both. "
            "For one already authorized additional AP, use strain: additional_ap=rushing or hasty, "
            "in a single action window of at most 10 seconds. Runtime charges a separate 1D Fatigue at onset, "
            "even for nonphysical actions and interrupted attempts; no automatic Stress. "
            "This records the Exertion cost only, not permission to acquire AP or a tactical Initiative. "
            "GM must establish actual eligibility, Rushing Delay/Distracted, Hasty REF/associated DM reductions, "
            "and no Hasty Move+; do not claim unsupported tactical state is natively resolved. "
            "Do not use this field merely because an ordinary action is hurried. "
            "Actual elapsed strain applies even on interrupted or successful work before the completion Test. "
            "Use short consequential response windows, no duplicate raw points for the same Concern, and review actual receipt. "
            "Select rates from actual conditions. Apply separate Bravery, Fear and Shock triggers and every applicable consequence."
        )
    if rules.get("compulsory_fear", {}).get("nervous_all_tests") and "native_adjudication_authority" in packet["referee"]:
        packet["referee"]["native_adjudication_authority"] += (
            " Immediate Fear is distinct from Stress. Use Bravery before genuine Harm/Risk/Rectitude, "
            "Fear for actual Injury/Mortified/Brutality/Steadfast, Shock for Horrifying/Surprise/Amazement. "
            "Observe the ten-second Morale limit for each type; do not repeat an unchanged stimulus. "
            "Nervous penalizes ordinary Tests; Disordered or worse requires withdrawal toward actual Safety. "
            "Reviewed Safety nodes assume no immediate peril there; do not use this profile for an improvised hazard "
            "invalidating those assumptions without further source review. Tactical hesitation remains unqualified. "
            "Grit already contributes to Resilience and Morale Tests; honor applicable combat exemption, not a blanket immunity."
        )
    from age_runtime.mythos import crucible_drive, pivoton_experience
    if crucible_drive.enabled(rules) and not state["ending"]:
        packet["referee"]["crucible_drive"] = {
            "guidance": ("Use dramatic_direction_review.procedure as the creative mandate; commit and reassess actual intentions."
                         if pivoton_experience.enabled(rules) else crucible_drive.GM_GUIDANCE),
            "actors": {a: crucible_drive.project(state, rules, a) for a in rules["crucible_drives"]},
            "award_authority": "Establish crucible_xp with npc, assignments (own IDs), significance minor/significant/exceptional, fact (committed actor-known GM fact ID), accomplishment. GM reviews actual meaningful resolution; one award for overlapping assignments/accomplishment. No native NPC advancement or Milestone awards in this pilot."
        }
    if rules.get("npc_crisis_responses") and not state["ending"]:
        packet["referee"]["crucible_drive"]["reviewed_responses"] = copy.deepcopy(rules["npc_crisis_responses"])
        packet["referee"]["crucible_drive"]["response_authority"] = "Establish npc_crisis_response with id, response, fact, basis, optional own active objective. Confirm actor-known local evidence and actual decision; scheduled work uses shared time. Award crucible_xp with npc, event, award only after a successful completed response. No automatic Lure resolution or advancement."
    from age_runtime.mythos import dramatic_direction
    review = dramatic_direction.projection(state, rules, packet)
    if review is not None:
        packet["referee"]["dramatic_direction_review"] = review
    return packet


def inspect_gm(path, *, compact=False):
    from age_runtime.mythos import admission
    state = read(path)
    with admission.bind(state["scenario"]):
        verify(state)
        return gm_context(state, compact=compact)

def start(sid, path, seed, opportunity_latitude=None):
    if path.exists():
        raise ValueError("session already exists")
    from age_runtime.mythos import admission
    with admission.bind(sid):
        state = initial(sid, seed, opportunity_latitude)
        public = view(state)
        save(path, state)
        return public

def inspect(path, *, full_history=False):
    from age_runtime.mythos import admission
    state = read(path)
    with admission.bind(state["scenario"]):
        verify(state)
        return view(state, full_history=full_history)

def act(path, action, revision, proposal=None, commitment=None):
    return _commit(path, revision, step, action, proposal, commitment)

def enrich_memory(path, event, memory, revision):
    def edit(state, event, memory):
        apply_memory(state, event, memory)
        return state
    return _commit(path, revision, edit, event, memory)


def _verified_read(path):
    state = read(path)
    verify(state)
    return state


def _commit(path, revision, transition, *args):
    """One mutation boundary for every narrative session operation.

    Verify before accepting input; verify and project the new state before
    atomically replacing the checkpoint. A failed transition or projection
    never writes a partial result. Concurrent writers remain unsupported.
    """
    from age_runtime.mythos import admission
    state = read(path)
    with admission.bind(state["scenario"]):
        verify(state)
        if digest(state) != revision:
            raise ValueError("stale session revision")
        result = transition(state, *args)
        verify(result)
        public = view(result)
        save(path, result)
        return public


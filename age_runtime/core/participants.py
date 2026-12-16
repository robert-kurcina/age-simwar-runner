"""Compile dated participant profiles; no decision policy or gameplay effects."""
import copy
import re
from age_runtime.core.persistence import digest
from age_runtime.core.source_compiler import checked_date, resolve_reference, resolve_evidence

ID = re.compile(r"[a-z0-9][a-z0-9_.-]*")
KINDS = {"individual", "organization"}
GROUPS = {"identity", "capabilities", "resources", "motivations", "commitments",
          "relationships", "knowledge", "conditions", "behavior"}

def nonblank(v):
    return isinstance(v, str) and bool(v.strip())

def identifier(v):
    return isinstance(v, str) and ID.fullmatch(v) is not None

def compile_profile(spec, owners):
    fields = {"version", "world", "id", "kind", "effective_date", "label",
              "rules_namespace", "properties"}
    if not isinstance(spec, dict) or set(spec) != fields:
        raise ValueError("invalid participant profile fields")
    if type(spec["version"]) is not int or spec["version"] != 1:
        raise ValueError("unsupported participant profile version")
    if not all(identifier(spec[k]) for k in ("world", "id", "rules_namespace")):
        raise ValueError("invalid participant namespace or ID")
    if spec["kind"] not in KINDS or not nonblank(spec["label"]):
        raise ValueError("invalid participant identity")
    effective = checked_date(spec["effective_date"])
    properties = spec["properties"]
    if not isinstance(properties, dict) or not properties:
        raise ValueError("missing participant properties")
    out = copy.deepcopy(spec)
    for key, record in sorted(properties.items()):
        if not identifier(key) or "." not in key or key.split(".")[0] not in GROUPS:
            raise ValueError("invalid property namespace")
        if not isinstance(record, dict) or not nonblank(record.get("unit")):
            raise ValueError("property requires explicit unit or scale")
        if set(record) == {"unit", "reference"}:
            value, provenance = resolve_reference(record["reference"], owners, effective)
            out["properties"][key] = {"value": value, "unit": record["unit"],
                "classification": provenance["classification"], "provenance": provenance}
        elif set(record) in ({"unit", "value", "classification", "reason"},
                             {"unit", "value", "classification", "reason", "evidence"}):
            classification = record["classification"]
            value = record["value"]
            if classification not in {"hypothetical", "unresolved"} or not nonblank(record["reason"]):
                raise ValueError("literal requires hypothetical or unresolved classification and reason")
            if classification == "unresolved":
                if value is not None:
                    raise ValueError("unresolved value must be null")
            elif not (type(value) in (int, bool) or nonblank(value)):
                raise ValueError("hypothetical value must be integer, boolean or nonempty text")
            if "evidence" in record:
                if not isinstance(record["evidence"], dict) or record["evidence"].get("reviewed_for") != spec["effective_date"]:
                    raise ValueError("evidence review date differs from profile")
                out["properties"][key]["evidence"] = resolve_evidence(record["evidence"], owners)
        else:
            raise ValueError("invalid property record")
    return {"version": 1, "spec_digest": digest(spec),
            "profile_digest": digest(out), "profile": out}


def bind_factions(scenario, profiles, owners, effective_date):
    """Freeze optional organization context in existing actor records.

    No individual agents, new ratings, or duplicate mutable resource stocks.
    Profile properties are opening context only; current values remain in
    the existing state/ledger. Context is visible to its own actor only.
    """
    if not isinstance(profiles, dict) or not profiles:
        raise ValueError("faction_profiles must be a nonempty object")
    for actor_id, spec in sorted(profiles.items()):
        if actor_id not in scenario.get("actors", {}):
            raise ValueError("unknown faction actor")
        if not isinstance(spec, dict) or spec.get("kind") != "organization":
            raise ValueError("strategic factions must be organizations")
        if spec.get("id") != actor_id or spec.get("effective_date") != effective_date:
            raise ValueError("faction identity or date mismatch")
        actor = scenario["actors"][actor_id]
        if "faction_context" in actor or spec.get("label") != actor["label"]:
            raise ValueError("faction label or context conflict")
        compiled = compile_profile(spec, owners)
        # Quantified resources/conditions used by rules belong in initial
        # values, not in a parallel faction profile. Qualitative context
        # and native comparison metrics are allowed in the opening record.
        actor["faction_context"] = compiled


def compile_narrative_institutions(profiles, affiliations, owners, *, world, effective_date):
    """Prepare optional opening context using the existing organization compiler.

    Trusted preparation only; no strategic simulation or permission grant.
    Affiliations are reviewed scenario assumptions, not canonical assertions.
    """
    if not isinstance(profiles, dict) or not profiles:
        raise ValueError("institution profiles must be a nonempty object")
    result = {}
    for ident, spec in sorted(profiles.items()):
        if (not isinstance(spec, dict) or spec.get("id") != ident
                or spec.get("kind") != "organization"
                or spec.get("world") != world or spec.get("effective_date") != effective_date):
            raise ValueError("institution identity, world or date mismatch")
        result[ident] = compile_profile(spec, owners)
    context = {"world": world, "effective_date": effective_date,
               "organizations": result, "affiliations": copy.deepcopy(affiliations)}
    validate_narrative_institutions(context, effective_date)
    return context


def validate_narrative_institutions(context, effective_date, actors=None):
    """Check a frozen compiled context offline; digest is not an approval signature."""
    checked_date(effective_date)
    if (not isinstance(context, dict) or set(context) != {
            "world", "effective_date", "organizations", "affiliations"}
            or not identifier(context["world"]) or context["effective_date"] != effective_date):
        raise ValueError("invalid narrative institution context or opening date")
    organizations = context["organizations"]
    if not isinstance(organizations, dict) or not organizations:
        raise ValueError("missing narrative institutions")
    for ident, compiled in organizations.items():
        if (not identifier(ident) or not isinstance(compiled, dict)
                or set(compiled) != {"version", "spec_digest", "profile_digest", "profile"}
                or type(compiled["version"]) is not int or compiled["version"] != 1
                or any(not isinstance(compiled[k], str) or not re.fullmatch("[0-9a-f]{64}", compiled[k])
                       for k in ("spec_digest", "profile_digest"))):
            raise ValueError("invalid compiled institution")
        profile = compiled["profile"]
        if (not isinstance(profile, dict) or profile.get("id") != ident
                or profile.get("kind") != "organization" or profile.get("world") != context["world"]
                or profile.get("effective_date") != effective_date
                or profile.get("rules_namespace") != "dxd"
                or not nonblank(profile.get("label"))
                or not isinstance(profile.get("properties"), dict) or not profile["properties"]
                or digest(profile) != compiled["profile_digest"]):
            raise ValueError("institution profile binding mismatch")
    affiliations = context["affiliations"]
    if not isinstance(affiliations, dict) or not affiliations:
        raise ValueError("missing institution affiliations")
    for actor, links in affiliations.items():
        if (not isinstance(actor, str) or not actor.strip()
                or (actors is not None and actor not in actors)
                or not isinstance(links, list) or not links):
            raise ValueError("invalid affiliation actor")
        seen = set()
        for link in links:
            if (not isinstance(link, dict) or set(link) != {"organization", "role", "basis", "known_properties"}
                    or not isinstance(link["organization"], str)
                    or link["organization"] not in organizations
                    or link["organization"] in seen
                    or not nonblank(link["role"]) or not nonblank(link["basis"])):
                raise ValueError("invalid institution affiliation")
            ident = link["organization"]
            seen.add(ident)
            known = link["known_properties"]
            if (not isinstance(known, list) or any(not isinstance(k, str) for k in known)
                    or len(set(known)) != len(known)
                    or not set(known) <= set(organizations[ident]["profile"]["properties"])):
                raise ValueError("invalid affiliation knowledge scope")


def narrative_institution_projection(context, relevant):
    """Only relevant affiliations and explicitly known opening properties.

    Do not conflate an organization profile with an actor's knowledge,
    decision, available resources, legal permission or current world state.
    """
    organizations = context["organizations"]
    affiliations = {}
    for actor in sorted(set(relevant) | {"pc"}):
        if actor not in context["affiliations"]:
            continue
        affiliations[actor] = []
        for link in context["affiliations"][actor]:
            compiled = organizations[link["organization"]]
            profile = compiled["profile"]
            affiliations[actor].append({
                "organization": profile["id"], "label": profile["label"],
                "role": link["role"], "basis": link["basis"],
                "profile_digest": compiled["profile_digest"],
                "known_properties": {k: copy.deepcopy(profile["properties"][k])
                                     for k in sorted(link["known_properties"])}})
    return {"world": context["world"], "effective_date": context["effective_date"],
            "affiliations": affiliations,
            "authority": "Reviewed opening context only. Known properties may be uncertain or hypothetical. No automatic policy adherence, resource access, permission, current intelligence or mechanical effect; individual motives remain independent."}

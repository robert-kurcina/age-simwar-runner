"""Private, read-only evidence review for generated narrative configuration.

This binds declared review targets to actual configuration values and pinned
source sections. It does not infer semantic entailment, approve a scenario,
or supply missing native mechanics. The trusted referee defines the review
targets; a generator cannot grant itself approval by declaring fewer targets.
"""
import argparse
import copy
import json
from pathlib import Path
import re

from age_runtime.core.persistence import digest
from age_runtime.core.source_compiler import checked_date, parse_json, resolve_evidence
from age_runtime.core.setting_intelligence import _read_document

DOMAINS = frozenset({"history", "geography", "culture", "technology",
                     "institution", "character", "mechanics", "referee-guidance"})
CLASSES = frozenset({"canonical", "historical", "inference", "authored", "unresolved"})


def _nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def _pointer(config, path):
    """Strict JSON Pointer to an actual configuration member (not the root)."""
    if not isinstance(path, str) or not path.startswith("/") or re.search(r"~(?![01])", path):
        raise ValueError("invalid configuration pointer")
    value = config
    for token in path[1:].split("/"):
        token = token.replace("~1", "/").replace("~0", "~")
        if isinstance(value, dict) and token in value:
            value = value[token]
        elif isinstance(value, list) and re.fullmatch(r"0|[1-9][0-9]*", token) and len(token) <= 10 and int(token) < len(value):
            value = value[int(token)]
        else:
            raise ValueError("configuration pointer not found: " + path)
    return value


def review_configuration(config, requirements, claims, owners):
    """Check coverage of explicit trusted targets; never register or mutate.

    Requirements are separate from model claims. Every target has an exact
    allowed classification and domain; unsupported material is reported as
    blocked. Malformed input or invalid evidence fails closed.
    """
    if not isinstance(config, dict) or not isinstance(owners, dict):
        raise ValueError("configuration and owners must be objects")
    if not isinstance(requirements, dict) or set(requirements) != {
            "version", "configuration_digest", "effective_date", "targets"}:
        raise ValueError("invalid trusted requirements")
    if type(requirements["version"]) is not int or requirements["version"] != 1:
        raise ValueError("unsupported requirements version")
    if requirements["configuration_digest"] != digest(config):
        raise ValueError("configuration digest mismatch")
    date = requirements["effective_date"]
    checked_date(date)
    targets = requirements["targets"]
    if not isinstance(targets, list) or not targets:
        raise ValueError("explicit nonempty trusted targets required")
    required = {}
    for target in targets:
        if not isinstance(target, dict) or set(target) != {"path", "domain", "classification"}:
            raise ValueError("invalid review target")
        path = target["path"]
        _pointer(config, path)
        domain, classification = target["domain"], target["classification"]
        if not isinstance(domain, str) or domain not in DOMAINS or not isinstance(classification, str) or classification not in CLASSES:
            raise ValueError("invalid target domain or classification")
        key = (path, domain)
        if key in required:
            raise ValueError("duplicate review target")
        required[key] = classification

    if not isinstance(claims, dict) or set(claims) != {"version", "requirements_digest", "claims"}:
        raise ValueError("invalid configuration claims")
    if type(claims["version"]) is not int or claims["version"] != 1:
        raise ValueError("unsupported claims version")
    if claims["requirements_digest"] != digest(requirements):
        raise ValueError("requirements digest mismatch")
    if not isinstance(claims["claims"], list):
        raise ValueError("claims must be a list")
    supplied = {}
    evidence_cache = {}
    for claim in claims["claims"]:
        if not isinstance(claim, dict) or set(claim) != {
                "path", "domain", "classification", "rationale", "evidence"}:
            raise ValueError("invalid configuration claim")
        path, domain = claim["path"], claim["domain"]
        if not isinstance(path, str) or not isinstance(domain, str):
            raise ValueError("invalid claim identity")
        key = (path, domain)
        if key not in required or key in supplied:
            raise ValueError("unrequested or duplicate configuration claim")
        classification = claim["classification"]
        if not isinstance(classification, str) or classification not in CLASSES:
            raise ValueError("invalid claim classification")
        # An unresolved claim may honestly report a blocker instead of
        # manufacturing the expected classification.
        if classification not in (required[key], "unresolved"):
            raise ValueError("claim classification conflicts with trusted target")
        if not _nonblank(claim["rationale"]) or not isinstance(claim["evidence"], list):
            raise ValueError("claim rationale and evidence list required")
        refs = claim["evidence"]
        if classification in {"canonical", "historical", "inference"} and not refs:
            raise ValueError("source-dependent claim requires evidence")
        if classification == "unresolved" and refs:
            raise ValueError("unresolved claims must not assert reviewed evidence")
        resolved = []
        used = set()
        for ref in refs:
            if not isinstance(ref, dict) or ref.get("reviewed_for") != date:
                raise ValueError("evidence review date differs from configuration")
            if classification in {"canonical", "historical"} and ref.get("classification") != classification:
                raise ValueError("source classification conflicts with claim")
            ref_digest = digest(ref)
            if ref_digest in used:
                raise ValueError("duplicate claim evidence")
            used.add(ref_digest)
            if ref_digest not in evidence_cache:
                # Check actual regular Markdown blob (local) or verified
                # exported bytes, then use the shared exact-section contract.
                if not all(isinstance(ref.get(k), str) for k in ("owner", "revision", "path")):
                    raise ValueError("invalid evidence source")
                _read_document(owners, {k: ref[k] for k in ("owner", "revision", "path")}
                               | {"title_hint": ""})
                evidence_cache[ref_digest] = resolve_evidence(ref, owners)
            resolved.append(copy.deepcopy(evidence_cache[ref_digest]))
        supplied[key] = {"path": path, "domain": domain, "classification": classification,
                         "value_digest": digest(_pointer(config, path)),
                         "rationale": claim["rationale"], "evidence": resolved}

    missing = [{"path": path, "domain": domain}
               for path, domain in sorted(set(required) - set(supplied))]
    unresolved = [{"path": path, "domain": domain}
                  for (path, domain), row in sorted(supplied.items())
                  if row["classification"] == "unresolved"]
    return {"version": 1, "configuration_digest": digest(config),
            "requirements_digest": digest(requirements), "claims_digest": digest(claims),
            "effective_date": date, "status": "blocked" if missing or unresolved else "evidence-bound-unreviewed",
            "missing": missing, "unresolved": unresolved,
            "bindings": [row for _, row in sorted(supplied.items())],
            "semantic_review": "pending", "native_validation": "not-performed",
            "registered": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("configuration", "requirements", "claims", "owners"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args(argv)
    try:
        report = review_configuration(*(parse_json(getattr(args, name).read_bytes())
                     for name in ("configuration", "requirements", "claims", "owners")))
    except (ValueError, TypeError, KeyError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))
    return 1 if report["status"] == "blocked" else 0


if __name__ == "__main__":
    raise SystemExit(main())

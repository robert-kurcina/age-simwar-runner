"""Local explicit admission of a bounded candidate; no new runtime rules.

The admission directory is a trusted operator-controlled store, not an
authentication mechanism. Never point it at unreviewed model output.
"""
import argparse
from contextlib import contextmanager
from contextvars import ContextVar
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

PREFIX = "admitted:"
IDENTITY = re.compile(r"admitted:[0-9a-f]{64}")
MAX_CANDIDATE = 16384
MAX_PACKAGE = 4 * 1024 * 1024
NATIVE_CONTRACT = "native-narrative-v1"
_BOUND = ContextVar("admitted_source", default=None)


def is_admitted(sid):
    return isinstance(sid, str) and sid.startswith(PREFIX)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def identity(package):
    return PREFIX + hashlib.sha256(canonical(package)).hexdigest()


def directory():
    configured = os.environ.get("AGE_ADMITTED_SCENARIOS")
    if not configured:
        raise ValueError("trusted admission store not configured")
    return Path(configured)


def path_for(sid):
    if not isinstance(sid, str) or not IDENTITY.fullmatch(sid):
        raise ValueError("invalid admitted scenario identity")
    return directory() / (sid[len(PREFIX):] + ".json")


def read_bounded(path, limit):
    with Path(path).open("rb") as f:
        data = f.read(limit + 1)
    if len(data) > limit:
        raise ValueError("scenario document exceeds size bound")
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate JSON field")
            result[key] = value
        return result
    def reject_constant(value):
        raise ValueError("non-finite JSON value")
    try:
        return json.loads(data, object_pairs_hook=unique,
                          parse_constant=reject_constant)
    except (UnicodeError, RecursionError) as exc:
        raise ValueError("invalid scenario document") from exc


def _read_package(sid):
    path = path_for(sid)
    try:
        package = read_bounded(path, MAX_PACKAGE)
    except FileNotFoundError as exc:
        raise ValueError("scenario not admitted in trusted store") from exc
    if not isinstance(package, dict) or type(package.get("version")) is not int:
        raise ValueError("admitted source identity mismatch")
    fields = {"version", "base", "base_source", "story", "rules"}
    version = package["version"]
    if version == 2:
        fields.add("capability_contract")
    if (version not in (1, 2)
            or set(package) not in (fields, fields | {"generation"},
                                    fields | {"generation", "engine_source"})
            or (version == 2 and (package["capability_contract"] != NATIVE_CONTRACT
                                  or ("generation" in package and "engine_source" not in package)))
            or identity(package) != sid):
        raise ValueError("admitted source identity mismatch")
    if (not isinstance(package["story"], dict)
            or not isinstance(package["rules"], dict)
            or package["rules"].get("resolution") != "dxd"
            or package["rules"].get("setting") not in ("Fear!", "Sarna Len")):
        raise ValueError("unsupported admitted source")
    return package


def load(sid):
    bound = _BOUND.get()
    package = bound[1] if bound and bound[0] == sid else _read_package(sid)
    # Runtime helpers may mutate authored structures. Never expose the pin.
    return copy.deepcopy(package["story"]), copy.deepcopy(package["rules"])


@contextmanager
def bind(sid):
    """Use one resolved source throughout a file-backed operation."""
    if not is_admitted(sid):
        yield
        return
    bound = _BOUND.get()
    package = bound[1] if bound and bound[0] == sid else _read_package(sid)
    token = _BOUND.set((sid, package))
    try:
        yield
    finally:
        _BOUND.reset(token)


def engine_source():
    """Fingerprint installed AGE Python sources, not the enclosing bundle."""
    root = Path(__file__).resolve().parents[2]
    # Include canonical relocated sources and the installed compatibility layer.
    # Keep existing age_runtime-relative manifest keys; new paths are explicit.
    shared = root / "age_runtime"
    runtimes = (root / "narrative" / "runtime", root / "strategic" / "runtime")
    manifest = {path.relative_to(shared).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in sorted(shared.rglob("*.py")) if path.is_file()}
    manifest.update({path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                     for runtime in runtimes for path in sorted(runtime.rglob("*.py")) if path.is_file()})
    return hashlib.sha256(canonical(manifest)).hexdigest()


def validate_native_baseline(rules):
    """Prospective v2 readiness, not a default injector or legacy replay gate."""
    missing = []
    if rules.get("resolution") != "dxd":
        missing.append("DXD resolution")
    if not rules.get("activity"):
        missing.append("chronological activity")
    for key in ("narrative_establishment", "native_hitpoints", "native_injury",
                "native_injury_lifecycle"):
        if rules.get(key) is not True:
            missing.append(key)
    if rules.get("injury_accounting") != "cumulative_v1":
        missing.append("cumulative_v1 Bodypoint accounting")
    body = rules.get("dxd", {}).get("body_profiles", {}).get("pc")
    if not isinstance(body, dict) or type(body.get("bodypoint_adjustment")) is not int:
        missing.append("explicit reviewed PC bodypoint_adjustment")
    if missing:
        raise ValueError("native Narrative baseline not ready: " + "; ".join(missing)
                         + ". Select or prepare a reviewed current base; no defaults injected.")


def ready_bases():
    """Read-only readiness report for non-retired Narrative catalog entries."""
    from narrative.runtime import game, mythos
    result = []
    for campaign in game.catalog():
        if campaign["framework"] != "mythos":
            continue
        for entry in campaign["scenarios"]:
            base = entry["id"]
            try:
                story, rules = mythos._load_catalog(base)
                validate_native_baseline(rules)
                mythos._initial(base, 0, story, rules)
            except (ValueError, KeyError, TypeError) as exc:
                result.append({"base": base, "ready": False, "reason": str(exc)})
            else:
                result.append({"base": base, "ready": True, "setting": rules["setting"],
                               "bounded_generation": rules["setting"] == "Fear!"})
    return result


def admit(candidate):
    """Trusted operator call, never an in-play establishment operation.

    Version 1 retains legacy semantics. Version 2 requires the native Narrative
    baseline; both use existing initialization and bounded generation.
    """
    from narrative.runtime import mythos
    if (not isinstance(candidate, dict)
            or not {"version", "base", "opening"} <= set(candidate)
            or set(candidate) - {"version", "base", "opening", "generation",
                                 "timed_clock_observation_policy", "player_inspiration",
                                 "recovery_scope_policy", "weariness_recovery"}
            or type(candidate["version"]) is not int or candidate["version"] not in (1, 2)
            or len(canonical(candidate)) > MAX_CANDIDATE):
        raise ValueError("invalid bounded admission candidate")
    base, opening = candidate["base"], candidate["opening"]
    if (not isinstance(base, str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,79}", base)
            or not isinstance(opening, str) or not opening.strip()
            or len(opening) > 2000 or any(ord(c) < 32 and c != "\n" for c in opening)):
        raise ValueError("invalid candidate base or opening")
    story, rules = mythos._load_catalog(base)
    if rules.get("resolution") != "dxd" or rules.get("setting") not in ("Fear!", "Sarna Len"):
        raise ValueError("unsupported candidate rules family")
    version = candidate["version"]
    if version == 2:
        validate_native_baseline(rules)
    base_source = mythos.digest([story, rules])
    rules["opening"] = opening
    if "timed_clock_observation_policy" in candidate:
        if (version != 2 or candidate["timed_clock_observation_policy"] != "anchored_v1"
                or "timed_clock_observation_policy" in rules):
            raise ValueError("invalid reviewed timed clock observation activation")
        rules["timed_clock_observation_policy"] = candidate["timed_clock_observation_policy"]
    if "player_inspiration" in candidate:
        if version != 2 or "player_inspiration" in rules:
            raise ValueError("invalid Inspiration admission")
        rules["player_inspiration"] = copy.deepcopy(candidate["player_inspiration"])
    if "recovery_scope_policy" in candidate:
        if (version != 2 or candidate["recovery_scope_policy"] != "independent_encounters_v1"
                or "recovery_scope_policy" in rules):
            raise ValueError("invalid reviewed recovery scope activation")
        rules["recovery_scope_policy"] = candidate["recovery_scope_policy"]
    if "weariness_recovery" in candidate:
        from age_runtime.core.dxd_conditions import BLOCK_RECOVERY
        if (version != 2 or candidate["weariness_recovery"] != BLOCK_RECOVERY
                or "weariness_recovery" in rules):
            raise ValueError("invalid reviewed Weariness recovery activation")
        rules["weariness_recovery"] = BLOCK_RECOVERY
    package = {"version": version, "base": base, "base_source": base_source,
               "story": story, "rules": rules}
    if version == 2:
        package["capability_contract"] = NATIVE_CONTRACT
    if "generation" in candidate:
        from narrative.runtime import pattern_admission
        rules = pattern_admission.compile_generation(rules, candidate["generation"])
        package["rules"] = rules
        package["generation"] = copy.deepcopy(candidate["generation"])
        package["engine_source"] = engine_source()
    if version == 2:
        validate_native_baseline(rules)
    sid = identity(package)
    # Existing native initialization validates resolved source; no catalog write.
    mythos._initial(sid, 0, copy.deepcopy(story), copy.deepcopy(rules))
    data = canonical(package)
    if len(data) > MAX_PACKAGE:
        raise ValueError("admitted source exceeds size bound")
    path = path_for(sid)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        try:
            # Atomic create-if-absent, never overwrite an admitted identity.
            os.link(temporary, path)
        except FileExistsError:
            if _read_package(sid) != package:
                raise ValueError("admitted source already exists with different content")
    finally:
        os.unlink(temporary)
    return sid


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path, nargs="?")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--admit", action="store_true", help="Explicit trusted operator approval")
    mode.add_argument("--ready-bases", action="store_true", help="List prospective v2 readiness")
    args = parser.parse_args()
    if args.ready_bases:
        if args.candidate is not None:
            parser.error("--ready-bases takes no candidate")
        print(json.dumps(ready_bases(), indent=2))
    else:
        if args.candidate is None:
            parser.error("--admit requires a candidate")
        print(admit(read_bounded(args.candidate, MAX_CANDIDATE)))


if __name__ == "__main__":
    main()

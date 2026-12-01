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
    if (not isinstance(package, dict)
            or set(package) not in ({"version", "base", "base_source", "story", "rules"},
                                    {"version", "base", "base_source", "story", "rules", "generation"},
                                    {"version", "base", "base_source", "story", "rules", "generation", "engine_source"})
            or type(package["version"]) is not int or package["version"] != 1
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
    root = Path(__file__).resolve().parents[1]
    manifest = {path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in sorted(root.rglob("*.py")) if path.is_file()}
    return hashlib.sha256(canonical(manifest)).hexdigest()


def admit(candidate):
    """Trusted operator call, never an in-play establishment operation.

    Opening-only variants remain supported. Generated variants use the bounded
    typed composition validator; arbitrary rules overlays remain prohibited.
    """
    from age_runtime.mythos import mythos
    if (not isinstance(candidate, dict)
            or set(candidate) not in ({"version", "base", "opening"},
                                      {"version", "base", "opening", "generation"})
            or type(candidate["version"]) is not int or candidate["version"] != 1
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
    base_source = mythos.digest([story, rules])
    rules["opening"] = opening
    package = {"version": 1, "base": base, "base_source": base_source,
               "story": story, "rules": rules}
    if "generation" in candidate:
        from age_runtime.mythos import pattern_admission
        rules = pattern_admission.compile_generation(rules, candidate["generation"])
        package["rules"] = rules
        package["generation"] = copy.deepcopy(candidate["generation"])
        package["engine_source"] = engine_source()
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
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--admit", action="store_true", required=True,
                        help="Explicit trusted operator approval")
    args = parser.parse_args()
    print(admit(read_bounded(args.candidate, MAX_CANDIDATE)))


if __name__ == "__main__":
    main()

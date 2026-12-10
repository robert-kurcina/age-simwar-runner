"""Read-only vA2 native boundary diagnostic; requires private annex archive.

Usage: python verify-va2-annex-affordances.py RUNTIME EXTRACTED_ANNEX
Use the historical source pins in the archive, not a modified checkpoint.
"""
import copy
import hashlib
import json
import os
from pathlib import Path
import sys

runtime = Path(sys.argv[1]).resolve()
p = Path(sys.argv[2]).resolve()
sys.path.insert(0, str(runtime))
os.environ["AGE_ADMITTED_SCENARIOS"] = str(p / "admissions")

from age_runtime.mythos import mythos as m, native_adjudication as na, dice_allocation as da
from age_runtime.core import dxd_inspiration

def read(name):
    return json.loads((p / name).read_text())

for name, expected in read("SHA256SUMS.json").items():
    assert hashlib.sha256((p / name).read_bytes()).hexdigest() == expected, name
for name, expected in read("source-blobs.json").items():
    data = (runtime / name).read_bytes()
    assert hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == expected, name

s = read("opening.json")
ops = read("ops.json")
terms = read("contain-terms.json")
for row in ops[:9]:
    assert m.digest(s) == row["before"]
    r, k = row["request"], row["kind"]
    s = (m.step(s, r["action"], r.get("proposal")) if k == "act"
         else {"establish": m.establish_step, "narrative": m.narrative_step}[k](s, r))
    assert m.digest(s) == row["after"]
assert m.digest(s) == terms["revision"]
assert m.view(s) == read("terms-view.json")
m.verify(s)
_, rules = m.effective_source(s)
r = terms["request"]
spec, choice = na.validate(s, rules, r)
before = m.digest(s)
pc = s["dxd"]
assert da.limits(s, rules, spec) == {"favor": 1, "drama": 0}
assert pc["favor"] == 2 and pc["drama"]["available"] == 0
assert pc["drama"]["session"] == 0 and not pc["inspirations"]
assert not rules.get("character_hooks") and not rules.get("ad_hoc_character_hooks")
assert not dxd_inspiration.eligible(
    dxd_inspiration.probability(tn=16, dm=4, favor=1),
    turn=s["turn"] + 1, last_turn=None, consequence="irreversible",
    maximum=1, extra_base=1)
checks = [
    ("second Favor", {"dice": {"favor": 2, "drama": 0}}, "dice allocation exceeds applicable resources"),
    ("Drama", {"dice": {"favor": 1, "drama": 1}}, "dice allocation exceeds applicable resources"),
    ("Cue", {"ad_hoc_hook": {"id": "railway_electrician", "mode": "cue", "accepted": True,
                             "basis": "Use experience of bent tracks."}}, "invalid reviewed ad hoc Character Hook choice"),
    ("Inspiration", {"inspiration": {"memory": "Workshop lesson"}}, "invalid native adjudication request"),
]
for name, change, expected in checks:
    q = copy.deepcopy(r)
    q.update(change)
    try:
        na.validate(s, rules, q)
    except ValueError as exc:
        assert str(exc) == expected, (name, str(exc))
        print(name, "REJECTED", str(exc))
    else:
        raise AssertionError(name + " unexpectedly accepted")
    assert m.digest(s) == before
assert m.digest(s) == before
print("Original accepted; exact revision unchanged:", before)
print("Actual session index 0; creation-session provenance not established.")

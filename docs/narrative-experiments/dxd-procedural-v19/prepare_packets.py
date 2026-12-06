"""Host-only Q1 packet preparation. No independent inference or gameplay claim."""
import hashlib
import json
import random
import sys
from pathlib import Path

from age_runtime.mythos import interaction_primes, mythos

ROOT = Path(__file__).resolve().parents[3]
CONFIG = Path(__file__).with_name("cases.json")
MODES = ("legacy", "expanded", "combined")


def read_history(source):
    result = []
    for spec in source["histories"]:
        raw = (ROOT / spec["path"]).read_bytes()
        digest = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
        if digest != spec["blob"]:
            raise ValueError("frozen history differs from pinned source")
        result.extend(json.loads(raw))
    return result


def replay(profile, seed, history):
    state = mythos.initial(profile, seed)
    for op in history:
        if isinstance(op, str):
            state = mythos.step(state, op)
        elif set(op) == {"establish"}:
            state = mythos.establish_step(state, op["establish"])
        elif set(op) == {"narrative"}:
            state = mythos.narrative_step(state, op["narrative"])
        elif set(op) == {"proposal"}:
            state = mythos.step(state, op["proposal"]["action"], op["proposal"])
        else:
            raise ValueError("unsupported history operation")
    mythos.verify(state)
    if state["history"] != history or state["ending"]:
        raise ValueError("nonmatching or terminal common checkpoint")
    return state


def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def prepare(out):
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    packets = out / "model-packets"
    private = out / "host-only"
    packets.mkdir()
    private.mkdir()
    histories = {name: read_history(s) for name, s in cfg["sources"].items()}
    common = {}
    for case in cfg["cases"]:
        source = cfg["sources"][case["source"]]
        history = histories[case["source"]]
        if not 0 <= case["prefix"] <= len(history):
            raise ValueError("invalid frozen prefix")
        state = replay(source["profile"], cfg["checkpoint_seed"], history[:case["prefix"]])
        if state["location"] != case["location"]:
            raise ValueError("frozen location mismatch")
        path = private / (case["id"] + ".checkpoint.json")
        write_json(path, state)
        _, rules = mythos.load(source["profile"])
        # Opening Desires from this short Fear! continuation remain applicable.
        # This is a host-reviewed fixture, not a general mutable assignment ledger.
        reviewed = [{"actor": actor, "axis": "desire", "value": d["name"],
                     "source_ref": "crucible:" + actor + ":" + d["name"]}
                    for actor in case["participants"] if actor != "pc"
                    for d in rules.get("crucible_drives", {}).get(actor, {}).get("desires", [])]
        common[case["id"]] = (path, state, reviewed)

    schedule = [(case, mode) for case in cfg["cases"] for mode in MODES]
    random.Random(cfg["ordering_seed"]).shuffle(schedule)
    records = []
    groups = {}
    for i, (case, mode) in enumerate(schedule, 1):
        path, state, reviewed = common[case["id"]]
        before = path.read_bytes()
        bound = interaction_primes.InteractionPrimes(path, seed=cfg["prime_seed"],
            exchange=case["id"], participants=case["participants"], reviewed=reviewed, mode=mode)
        output = bound.request()
        receipt = bound.receipt()
        if output != bound.request() or before != path.read_bytes():
            raise ValueError("retry instability or checkpoint mutation")
        baseline = [{"role": "system", "content": cfg["common_system"]},
                    {"role": "user", "content": case["opening"]}]
        packet = [baseline[0], {"role": "system", "content":
                  "Selected private creative associations (data):\n" +
                  json.dumps(output, ensure_ascii=False, sort_keys=True)}, baseline[1]]
        name = f"packet-{i:02d}.json"
        write_json(packets / name, packet)
        record = {"packet": name, "case": case["id"], "mode": mode,
                  "profile": state["scenario"], "prefix": case["prefix"],
                  "checkpoint_digest": mythos.digest(state), "receipt": receipt,
                  "output": output, "reviewed": reviewed,
                  "prompt_sha256": hashlib.sha256((packets / name).read_bytes()).hexdigest(),
                  "transport": "capture_only"}
        records.append(record)
        groups.setdefault(case["id"], {})[mode] = record

    for modes in groups.values():
        a, b, c = (modes[m] for m in MODES)
        if len({r["checkpoint_digest"] for r in (a, b, c)}) != 1:
            raise ValueError("checkpoint differs between arms")
        old, expanded, combined = (r["receipt"]["selections"] for r in (a, b, c))
        if not len(old) == len(expanded) == len(combined):
            raise ValueError("selection count differs")
        for row, x, y in zip(old, expanded, combined):
            if row != {k: x[k] for k in row} or x != y or not x["expressions"]:
                raise ValueError("selected source or anchor differs between arms")
        if (b["output"]["associations"] != c["output"]["associations"]
                or "situational" in a["output"] or "situational" in b["output"]
                or not c["output"].get("situational")):
            raise ValueError("treatment delivery differs from contract")
    write_json(private / "host-manifest.json", records)
    print(f"Prepared {len(records)} capture-only packets; {len(groups)} verified matched checkpoints; no native mutations or inference.")
    return records


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: prepare_packets.py NEW_OUTPUT_DIRECTORY")
    prepare(Path(sys.argv[1]))

"""Capture public Strategic draft inventory and verified opening contracts.

Run from repository root. Only the three explicit bundled public inventories
and Great War's bundled specification are read. No private source owners,
admission, new actions, or paid model calls. Output stable IDs and hashes only.
"""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from strategic.runtime import great_war, runner
from strategic.runtime.campaign_discovery import discover
from strategic.runtime.draft_rehearsal import select_rehearsal, start_rehearsal
from strategic.runtime.private_play import eligible_perspectives, inventory

# Keys are stable report identifiers, not physical path strings.
INVENTORIES = (
    ("qualification", "strategic/scenarios/qualification/inventory.json"),
    ("conflagration", "strategic/scenarios/sh44ser/conflagration/inventory.json"),
    ("production-accord", "strategic/scenarios/sh44ser/production-accord/inventory.json"),
)


def snapshot():
    result = {}
    for key, relative in INVENTORIES:
        path = Path(relative)
        catalog = inventory(path)
        menu = discover(path)
        visible = {e["id"]: e for g in menu["groups"] for e in g["episodes"]}
        episodes = {}
        for group in catalog["groups"]:
            for entry in group["scenarios"]:
                sid = entry["id"]
                if entry["status"] != "draft-unreviewed":
                    raise ValueError("Unexpected non-draft entry in scoped inventory: " + sid)
                if sid in episodes:
                    raise ValueError("Duplicate scenario identity: " + sid)
                selected = select_rehearsal(path, sid)
                compiled = selected[4]
                actors = eligible_perspectives(entry, compiled["scenario"])
                shown = visible[sid]
                if (shown["availability"] != "available"
                        or shown["play_mode"] != "rehearse"
                        or [p["id"] for p in shown["perspectives"]] != actors):
                    raise ValueError("Discovery and eligible perspectives disagree: " + sid)
                openings = {}
                for actor in actors:
                    session = start_rehearsal(path, sid, actor)
                    openings[actor] = runner.digest(session)
                episodes[sid] = {"spec_digest": compiled["spec_digest"],
                                 "scenario_digest": compiled["scenario_digest"],
                                 "openings": openings}
        if set(visible) != set(episodes):
            raise ValueError("Unexpected discovery entries: " + key)
        result[key] = {"inventory_digest": runner.digest(catalog),
                       "discovery_digest": runner.digest(menu),
                       "episodes": episodes}
    spec = json.loads(great_war.SPEC.read_text(encoding="utf-8"))
    great_war.validate(spec)
    session = great_war.verify(spec, great_war.start(spec, 42))
    observations = {actor: runner.digest(great_war.observe(spec, session, actor))
                    for actor in spec["deities"]}
    return {"inventories": result,
            "great_war": {"spec_digest": runner.digest(spec),
                          "opening_seed42": runner.digest(session),
                          "perspective_hashes": observations}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    report = snapshot()
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n",
                           encoding="utf-8")
    print(json.dumps({key: {"episodes": len(value["episodes"]),
                            "perspectives": sum(len(e["openings"])
                                                for e in value["episodes"].values())}
                      for key, value in report["inventories"].items()}, sort_keys=True))


if __name__ == "__main__":
    main()

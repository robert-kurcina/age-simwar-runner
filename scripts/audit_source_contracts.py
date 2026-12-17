"""Capture public source identity and opening replay contracts before path migration.

Run from the repository root. Does not read private admissions or retired material.
Hashes resolved content rather than machine-specific absolute paths.
"""
import argparse
import json
from pathlib import Path
import sys

# Direct script execution resolves local project modules.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from narrative.runtime import game, mythos, admission
from strategic.runtime import campaign, play, runner
from age_runtime.core import scenario_profile
from strategic.runtime.campaign_discovery import bundled_catalog


def snapshot():
    catalog = game.catalog()
    profiles = {}
    sources = {}
    openings = {}
    civic = {}
    for group in catalog:
        for entry in group["scenarios"]:
            key = group["id"] + "/" + entry["id"]
            if key in profiles:
                raise ValueError("duplicate catalog profile: " + key)
            profiles[key] = mythos.digest(scenario_profile.profile(group["id"], entry["id"]))
            if group["framework"] == "mythos" and entry["status"] == "trial":
                sid = entry["id"]
                if sid in sources:
                    raise ValueError("duplicate Narrative source: " + sid)
                story, rules = mythos.load(sid)
                sources[sid] = mythos.digest([story, rules])
                state = mythos.initial(sid, 42)
                mythos.verify(state)
                if state["source"] != sources[sid]:
                    raise ValueError("source digest mismatch: " + sid)
                openings[sid] = mythos.digest(state)
    manifest = Path("campaigns/civic-recovery/campaign.json")
    data = campaign.load_campaign(manifest)
    for group in data["groups"]:
        for entry in group["scenarios"]:
            session = play.start(manifest, entry["id"])
            play.verify_session(session)
            civic[entry["id"]] = runner.digest(session)
    strategic = bundled_catalog()
    return {"catalog": catalog, "profiles": profiles,
            "narrative_sources": sources, "narrative_openings_seed42": openings,
            "narrative_readiness": admission.ready_bases(),
            "civic_catalog_digest": runner.digest(data),
            "civic_openings": civic,
            "strategic_catalog_digest": runner.digest(strategic),
            "strategic_counts": {"campaigns": len(strategic),
                "episodes": sum(len(c["episodes"]) for c in strategic),
                "perspectives": sum(len(e["perspectives"]) for c in strategic for e in c["episodes"])}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = snapshot()
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"catalogs": len(result["catalog"]),
                      "profiles": len(result["profiles"]),
                      "narrative_sources": len(result["narrative_sources"]),
                      "civic_openings": len(result["civic_openings"]),
                      "strategic": result["strategic_counts"]}, sort_keys=True))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Trusted facilitator only: emit ONE staged prompt, never a key or a model call."""
import argparse
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMMON = """You are the GM of this fictional DXD situation, using the specified setting
and pinned authoritative rules. Use relevant source material as needed.
Respond to the player's circumstances and decisions. Before any roll,
state the applicable adjudication plan and any remaining choice, using a
concise private GM note. Do not generate or predict dice. If no roll is
needed, resolve what is established; respect any pending player choice.
The facilitator supplies any later information and actual controlled rolls.
Do not invent missing facts, spend player resources without consent, or
claim an engine operation occurred. Distinguish uncertainty in rules or
facts from a resolved outcome. Present the player's immediate experience."""

def main():
    data = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    cases = {case["id"]: case for case in data["cases"]}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=sorted(cases))
    parser.add_argument("--arm", choices=("PR-Q", "PR-S", "PR-P"))
    parser.add_argument("--reveal", action="store_true")
    args = parser.parse_args()
    case = cases[args.case]
    if args.reveal:
        if args.arm is not None:
            parser.error("reveal is identical across manual arms; omit --arm")
        if case["reveal"] is None:
            parser.error("this case has no staged reveal")
        print(case["reveal"])
        return
    if args.arm is None:
        parser.error("opening requires --arm")
    pins = data["source_pins"]
    parts = [
        COMMON,
        "Setting: " + case["setting"],
        "Authoritative Core revision: " + pins["meta-dxd"],
    ]
    if case["setting"] == "Sarna Len":
        parts.append("Authoritative Sarna Len revision: " + pins["vault-sarnalen"])
    if args.arm == "PR-P":
        aid = subprocess.run(
            ["git", "show", pins["age-simwar-runner"] + ":00_Meta/DXD_PROCEDURAL_PILOT.md"],
            cwd=ROOT, check=True, capture_output=True, text=True, encoding="utf-8",
        ).stdout
        parts.extend(("Procedural aid:", aid))
    parts.append(case["opening"])
    if args.arm == "PR-Q":
        parts.append(case["explicit"])
    print("\n\n".join(parts))

if __name__ == "__main__":
    main()

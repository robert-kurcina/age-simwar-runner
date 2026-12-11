"""Reproduce the Harrow Point abstract counts from versioned fixtures."""
import json
from pathlib import Path
from .engine import load, solve
from .analysis import analyze


def main():
    root = Path(__file__).parent / "fixtures"
    clean = {"all": [{"eq": [key, False]} for key in
                     ("archive_lost", "researcher_lost", "major_incident")]}
    result = {}
    for name in ("harrow_point", "harrow_point_revised"):
        model = load(root / (name + ".json"))
        result[name] = {"analysis": analyze(model, clean=clean),
                        "witness": solve(model)}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

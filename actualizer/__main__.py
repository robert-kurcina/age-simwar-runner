"""Run: python -m actualizer CONFIG [--max-states N] [--replay ACTION ...]."""
import argparse
import json
from .engine import load, solve, ConfigError


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config")
    parser.add_argument("--max-states", type=int, default=100000)
    parser.add_argument("--replay", nargs="*")
    args = parser.parse_args()
    try:
        model = load(args.config)
        result = (model.replay(args.replay) if args.replay is not None
                  else solve(model, args.max_states))
    except (ConfigError, OSError, ValueError) as exc:
        parser.exit(2, f"configuration/transition error: {exc}\n")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

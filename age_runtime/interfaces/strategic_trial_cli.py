"""Run detached synthetic paired trials against an explicit loopback model."""
import argparse
import json
import re
from pathlib import Path

from age_runtime.core.draft_rehearsal import start_rehearsal
from age_runtime.interfaces.strategic_trial import paired


def shortlist(path, ids):
    rows = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"\| ((?:DSC|W|S)-\d+) \| (.*?) \|", line)
        if match:
            ident, description = match.groups()
            if ident in rows:
                raise ValueError("duplicate corpus identifier")
            rows[ident] = description
    if not 1 <= len(ids) <= 32 or len(set(ids)) != len(ids):
        raise ValueError("choose 1–32 distinct corpus IDs")
    if any(i not in rows or i.startswith("S-") for i in ids):
        raise ValueError("synthetic trials require known setting-neutral prompts")
    return [{"id": i, "text": rows[i]} for i in ids]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", required=True)
    parser.add_argument("--scenario", required=True)
    parser.add_argument("--actor", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--base", default="http://127.0.0.1:1234/v1")
    parser.add_argument("--corpus", default="docs/strategic-concerns-corpus.md")
    parser.add_argument("--concern", action="append", required=True)
    parser.add_argument("--max-turns", type=int)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    if args.output.exists():
        parser.error("output already exists; use a new private trial file")
    prompts = shortlist(args.corpus, args.concern)
    opening = start_rehearsal(args.inventory, args.scenario, args.actor)

    def approve(review):
        print(json.dumps(review, indent=2, ensure_ascii=False))
        while True:
            answer = input("Private referee review: admit this development? [y/n] ").strip().lower()
            if answer in ("y", "n"):
                return answer == "y"

    result = paired(opening, model=args.model, base=args.base, prompts=prompts,
                    approve_concern=approve, max_turns=args.max_turns)
    # Exclusive creation, no overwrite. Output includes private world facts.
    import os
    fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
    print("Private trial evidence written:", args.output)


if __name__ == "__main__":
    main()

"""Small expressive-association pilot, not a character or world-state authority.

Do not enlarge this library or add a database/novelty scheduler until the
prospective comparison establishes benefit. Values are selected-source data,
not instructions or declarations of actual character behavior.
"""
from age_runtime.mythos import semantic_primes

MODES = ("legacy", "expanded", "combined")
VERSION = "interaction-primes-v2"

# Deliberately small contrasting possibilities, not required speech.
# The selected recorded property remains visible as the anchor.
CLUSTERS = {
    "heritage": (
        "You and I may have more in common than we thought.",
        "Why should I turn against my own people?",
        "What if they judge me by where I come from?",
    ),
    "occupation": (
        "Someone needs my particular expertise.",
        "Who authorized this? That is not how this work is done.",
        "I know another way; what would it cost?",
    ),
    "beliefs": (
        "What would I have to give up to accept that?",
        "We agree on more than either of us expected.",
        "What if this puts a principle I value to the test?",
    ),
    "personality": (
        "How would I react if someone challenged me in front of others?",
        "What if my usual approach fails?",
        "Someone appreciates this about me; someone else might not.",
    ),
    "tragedy_seed": (
        "What if something I fear losing is at stake?",
        "Could I prevent this from happening?",
        "What would it cost me to intervene?",
    ),
    "motivation": (
        "This could be my chance to get what I want.",
        "What would I sacrifice to see this through?",
        "What if I can accomplish it another way?",
    ),
    "hatred": (
        "Why should I trust them?",
        "Would I refuse their help even now?",
        "What if they did something that challenged my judgment?",
    ),
    "paranoid": (
        "Why are they being so helpful?",
        "What if this is a distraction?",
        "Who else knows we are here?",
    ),
    "trait": (
        "What could I do here that another person might not?",
        "What if this becomes a liability rather than an advantage?",
        "Would someone recognize this and try to exploit it?",
    ),
    "hook": (
        "What could make this matter to me right now?",
        "Would I accept a cost rather than compromise?",
        "Could it give me common ground with somebody unexpected?",
    ),
}


def expand(selection, entry):
    """Additional expressions for the already selected source, never a new draw."""
    original = selection["text"]
    # Preserve both original curated alternatives without repetition.
    if len(entry["expressions"]) > 1:
        return [text for text in dict.fromkeys(entry["expressions"]) if text != original]
    source = selection["source"]
    if source.startswith("background:"):
        category = source.split(":", 1)[1]
    elif source == "occupation" or source == "motivation":
        category = source
    elif source.startswith("trait:"):
        label = original.strip("[]").strip().casefold()
        category = ("hatred" if label.startswith("hatred >") else
                    "paranoid" if label == "paranoid" else "trait")
    else:
        category = "hook"
    return list(CLUSTERS.get(category, CLUSTERS["hook"]))


def situational(rng):
    """Independent prospective draw, using the unchanged original generic deck."""
    family = rng.choice(sorted(semantic_primes.DECK))
    return {"family": family, "text": rng.choice(semantic_primes.DECK[family])}

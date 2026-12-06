"""Host-only terse Dramatic Prime pilot; no automatic fictional/native effects.

Broad Second Whistle admission, not a scene relevance filter. Bind the
circumstance creatively, including at another location or to incidental
people. The library never establishes a new ability of the existing colony.
"""
VERSION = "fear-terse-v1"
PROFILES = frozenset(("second-whistle-dxd-trial", "second-whistle-dxd-epistemic",
                      "second-whistle-dxd-private-pacing"))

# Stable order is part of v1 provenance. Categories are host metadata only.
GROUPS = {
    "catastrophe": (
        "The building blew up.",
        "Earthquake!",
        "Wall collapses from something which crashed into it.",
        "The floor gives way.",
        "A fire erupts.",
        "A train derails.",
        "The river bursts its banks.",
        "A shower of debris falls from above.",
        "The road vanishes into a sinkhole.",
        "The roof lifts off.",
    ),
    "anomaly": (
        "The water churns and glows brightly. Then nothing.",
        "The sky turns brilliant green.",
        "Something enormous moves beneath the river.",
        "Everybody hears screaming beneath their feet.",
        "Something answers in perfect English.",
        "A shadow moves against the light.",
        "Every clock stops.",
        "The ground pulses.",
        "The entire crowd falls silent.",
        "The stars are gone.",
    ),
    "horror": (
        "Bridge is covered in alien growth.",
        "The dead man's mouth moves.",
        "The building begins to breathe.",
        "Something crawls out of the wreckage.",
        "There are two of them.",
        "Something moves beneath the skin.",
        "The reflection smiles.",
        "A body falls from above.",
        "Something knocks from inside the coffin.",
        "The footprints end abruptly.",
    ),
    "human": (
        "Bullet strikes them dead.",
        "A gunshot interrupts the conversation.",
        "Someone has sold them out.",
        "A person vanishes in plain sight.",
        "Someone publicly confesses.",
        "A friend turns on them.",
        "A crowd breaks into a stampede.",
        "A stranger begs for protection.",
        "Someone destroys the evidence.",
        "A familiar voice cries for help.",
    ),
    "opportunity": (
        "Someone offers an immense fortune.",
        "An impossible rescue becomes possible.",
        "A missing person returns.",
        "A stranger gives everything away.",
        "A long-lost object is found.",
        "An unexpected invention works.",
        "Someone offers a magnificent gift.",
        "The enemy begs for an alliance.",
        "The crowd erupts in celebration.",
        "Something precious survives the catastrophe.",
    ),
    "wonder": (
        "Something enormous emerges from the clouds.",
        "The night bursts into color.",
        "An unexpected declaration of love.",
        "A stranger knows their favorite song.",
        "Everyone bursts into laughter.",
        "The impossible becomes visible.",
        "A beautiful melody rises from the darkness.",
        "A miraculous reunion.",
        "Someone performs an astonishing feat.",
        "An extraordinary chance. Right now!",
    ),
}


def rows():
    return [(f"DP{i:02d}", "Fear!; broad prospective compatibility", category, text)
            for i, (category, text) in enumerate(
                ((category, text) for category, entries in GROUPS.items() for text in entries), 1)]

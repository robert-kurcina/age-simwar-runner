"""Small source-reviewed contextual expression pilot, not mechanical authority.

All utterances are newly authored creative stimuli. Native owned Trait and
recorded species/lineage are inputs; no trait or response is inferred from
ancestry. Do not import the complete catalog before behavioral qualification.
"""
import re

VERSION = "interaction-primes-v4"
MODES = ("contextual", "contextual-combined")
DIRECTION = (
    "Use these as emotionally charged creative associations, not a script. "
    "Owner denotes the selected character; observer denotes another character's "
    "possible reaction; circumstance denotes a possible development. "
    "Imagine an extreme Adventure encounter first, then fit it to established reality and player choice."
)

# Preserve semantic identity and intensity; these are stimuli, not a prescription
# that the character actually says or does anything. No compensatory moral lesson.
PSYCHOLOGY = {
    "coward": ("No! I'm not going in there!", "Leave me out of this!", "We're all going to die!"),
    "doubt": ("I've ruined everything!", "Don't ask me. I don't know!", "What if I've been wrong all along?"),
    "paranoid": ("Who else have you told?!", "You set me up!", "Why are they all staring at me?"),
    "solitary": ("Get away from me!", "I don't need any of you!", "I'd rather die alone than owe you anything."),
    "stubborn": ("I said NO!", "You can leave. I'm staying.", "Over my dead body!"),
    "reckless": ("NOW! Before it's too late!", "To hell with the consequences!", "What are we waiting for?"),
    "treacherous": ("They'll never know.", "Make me a better offer.", "Our agreement? That was yesterday."),
    "violent": ("I'm finished talking.", "Say that again!", "Somebody's going to regret this."),
    "vitriol": ("Look at you. Pathetic.", "Spare me your whining!", "I'm surrounded by idiots!"),
    "braggart": ("You call THAT impressive?", "Nobody here can do what I can!", "I'll show you how it's done!"),
    "hatred": ("You want me to help {target}?!", "Get {target} away from me!", "I'd lose everything before siding with {target}."),
    "drama": ("After everything between me and {target}!", "I can't bear the thought of losing {target}!", "Don't make me choose between you and {target}!"),
    "emotional": ("Don't you DARE speak about {target}!", "You know nothing about {target}!", "I can't believe you brought up {target}!"),
    "bond": ("I'm not leaving {target} behind!", "You'll have to go through me to get to {target}.", "Nothing matters more than {target}!"),
    "phobia": ("NO! Not {target}!", "Get {target} away from me!", "I can't breathe. I can't face {target}!"),
    "addict": ("I need {target}. NOW!", "I'll give you anything for {target}!", "Don't you dare take {target} away from me!"),
    "selfless": ("Take me instead of {target}!", "Everything I have is yours, {target}.", "I won't abandon {target}, whatever it costs!"),
    "reliance": ("Without {target}, I'm finished!", "Give me back {target}!", "Don't expect me to do this without {target}!"),
    "cautious": ("STOP! Something's wrong!", "I'm not risking everything on your hunch!", "You go first!"),
    "belligerent": ("You got a problem with me?!", "Who do you think you're talking to?", "Come on, then!"),
    "talkative": ("Wait! I know who really did it!", "Oh! I wasn't supposed to tell you that.", "You won't BELIEVE what I heard!"),
    "discipline": ("ENOUGH! Pull yourselves together!", "Look at me. Breathe. Hold!", "Not one step back!"),
    "banter": ("That's the worst joke I've ever heard. Tell me another!", "If we survive this, you're buying!", "I haven't laughed like that in years!"),
}
# Select only the recorded specialization; neither the utterance nor ancestry
# assigns a mechanical effect or a new trait.
STRANGE = {
    "unsettling": (("observer", "Get away from me!"),
                   ("observer", "What the hell is wrong with you?!"),
                   ("owner", "Why are you looking at me like that?!")),
    "disarming": (("observer", "Oh, aren't you precious!"),
                  ("observer", "Wait. YOU did that?!"),
                  ("owner", "You think I'm harmless?")),
    "distrust": (("observer", "Don't turn your back on that one."),
                 ("observer", "I don't believe a word you're saying."),
                 ("owner", "Call me a liar one more time!")),
    "aesthetic": (("observer", "I can't stop staring at you."),
                  ("observer", "Don't touch me!"),
                  ("owner", "Have you never seen anyone like me before?!")),
    "odor": (("observer", "What IS that smell?!"),
             ("observer", "Open a window!"),
             ("owner", "If you have something to say, SAY IT!")),
}
SPECIES = {
    ("klenari", "disarming"): (
        ("owner", "I'm not child!"),
        ("owner", "You think that is cute! I'll show you cute!"),
        ("observer", "You're just a kid!")),
    ("klenari", "unsettling"): (
        ("observer", "Get away from me!"),
        ("observer", "You freak!"),
        ("observer", "I can't deal with this right now, midget.")),
    ("alef", "disarming"): (
        ("observer", "You're breathtaking. I can't look away."),
        ("observer", "Wait! Were you laughing at me?!"),
        ("owner", "Stop staring!")),
    ("alef", "unsettling"): (
        ("observer", "Are you smiling or baring your teeth at me?!"),
        ("observer", "Those eyes! What ARE you?!"),
        ("owner", "Wipe that grin off your face!")),
}
LINEAGE = {
    ("alef", "huaczwyk", "unsettling"): (
        ("observer", "That color! Get it away from me!"),
        ("observer", "Do you have ANY idea what finding one of you means?!"),
        ("owner", "I'm not your prize!")),
}
# Lineage traditions are contextual material, not compulsory beliefs.
HERITAGE = {
    ("klenari", "jarmaran"): (
        ("owner", "My grandmother told me what we do to people like you."),
        ("owner", "A debt like that doesn't die with the debtor!"),
        ("circumstance", "A quilt's cheerful colors depict a terrible act of revenge.")),
    ("klenari", "farleen"): (
        ("owner", "Farl forbid! Don't tell me another word!"),
        ("circumstance", "Unearthly music erupts from a moonlit gathering."),
        ("owner", "What have you done? We were NEVER meant to know that!")),
    ("klenari", "stepmir"): (
        ("observer", "Stepmir! Gods help us!"),
        ("owner", "Look at me when you threaten me!"),
        ("circumstance", "Someone recognizes the tattoos and abruptly backs away.")),
    ("alef", "huaczwyk"): (
        ("observer", "A Huaczwyk! Here?!"),
        ("owner", "I won't go back behind those walls!"),
        ("circumstance", "A stranger offers a fortune for the rare lineage's protection.")),
}


def identity(label):
    """Accept native names and both manuscript bracket/rating placements."""
    if not isinstance(label, str):
        return "", ""
    # Preserve the referent verbatim (apart from surrounding whitespace).
    value = label.replace("[", "").replace("]", "").strip()
    base, _, target = value.partition(">")
    base = re.sub(r"\s+\d+$", "", base.strip()).casefold()
    target = target.strip()
    return base, target


def _context(profile):
    fields = profile.get("intrinsics", {})
    species = str(fields.get("species", "")).strip().casefold()
    lineage = str(fields.get("lineage", "")).strip().casefold()
    if species == "alefs":
        species = "alef"
    return species, lineage


def expand(selection, profile):
    """Return selected contextual rows, or None to retain the v2 fallback."""
    species, lineage = _context(profile)
    source = selection["source"]
    if source == "background:heritage":
        # Do not reinterpret an unrelated cultural heritage as biological lineage.
        # Require the selected heritage itself to name that lineage.
        if lineage and re.search(r"(?<!\w)" + re.escape(lineage) + r"(?!\w)",
                                  selection["text"].casefold()):
            return HERITAGE.get((species, lineage))
        return None
    if not source.startswith("trait:"):
        return None
    label = selection["text"]
    kind, target = identity(label)
    if kind == "strange":
        specialization = target.casefold()
        if specialization == "aesthetics":
            specialization = "aesthetic"
        return (LINEAGE.get((species, lineage, specialization)) or
                SPECIES.get((species, specialization)) or STRANGE.get(specialization))
    cluster = PSYCHOLOGY.get(kind)
    if cluster is None:
        return None
    if any("{target}" in text for text in cluster) and not target:
        return None  # no invented referent
    return tuple(("owner", text.replace("{target}", target)) for text in cluster)

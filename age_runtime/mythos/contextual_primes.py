"""Small source-reviewed contextual expression pilot, not mechanical authority.

All utterances are newly authored creative stimuli. Native owned Trait and
recorded species/lineage are inputs; no trait or response is inferred from
ancestry. Do not import the complete catalog before behavioral qualification.
"""
import re

VERSION = "interaction-primes-v3"
MODES = ("contextual", "contextual-combined")
DIRECTION = (
    "Expression roles are possibilities, not assigned dialogue: owner is the selected "
    "character, observer is another character who can actually perceive the relevant "
    "feature, circumstance is a possible situation to introduce. Do not presume hostility, "
    "belief, Disability, observer knowledge or a mechanical penalty from lineage alone. "
    "Offer consequential opportunities, including restraint and unexpected acceptance."
)

# Three expressions per selected source. Direction is explicit; the GM chooses
# the actual realization, not the stimulus library.
PSYCHOLOGY = {
    "coward": ("Why must it be me?", "There must be another way out.", "What if I am the only one who can help?"),
    "doubt": ("What if everything I have done is wrong?", "How can I be sure this time?", "What if somebody believes in me when I cannot?"),
    "paranoid": ("Who else have you told?", "Why did they let us leave?", "What would finally convince me I can trust you?"),
    "solitary": ("I never asked you to accompany me.", "I can do this without the others.", "What if I cannot accomplish it alone?"),
    "stubborn": ("You can leave. I am staying.", "I will not change my mind merely because you insist.", "What would it take for me to admit I was wrong?"),
    "reckless": ("We'll worry about that afterward.", "We might never have another chance.", "What if someone I value asks me to stop?"),
    "treacherous": ("They need not know about our arrangement.", "What would you offer me to change sides?", "What would I lose by honoring my promise?"),
    "violent": ("I am finished talking.", "Must I settle this by force?", "What if I spare someone who expects no mercy?"),
    "vitriol": ("Why should I listen to you?", "I have had enough of your excuses.", "What if my own allies are tired of my contempt?"),
    "braggart": ("Stand aside. Watch how this is done.", "Have I told you what I accomplished?", "What if somebody asks me to prove it?"),
    "hatred": ("You would have me help {target}?", "I would rather turn down help from {target}.", "What if someone from {target} challenges everything I believed?"),
    "drama": ("After everything between me and {target}!", "What would {target} think if I did this?", "What if my commitment to {target} costs me something?"),
    "emotional": ("Do not speak lightly of {target}.", "You have no idea what {target} means to me.", "What would it take to discuss {target} calmly?"),
    "bond": ("What happens to {target} if I leave?", "I cannot disregard what {target} needs.", "What if loyalty to {target} conflicts with another obligation?"),
    "phobia": ("Please, not {target}.", "There must be a way around {target}.", "What would make me willingly confront {target}?"),
    "addict": ("I need {target} before anything else.", "What could I trade for {target}?", "What if I must choose between {target} and something I value?"),
    "selfless": ("Let me bear the cost for {target}.", "What does {target} need from me?", "What if helping {target} means neglecting another duty?"),
    "reliance": ("What if I cannot depend on {target}?", "I know how to succeed when I have {target}.", "Could I manage without {target} just this once?"),
    "cautious": ("What have we overlooked?", "I would rather miss an opportunity than walk into a trap.", "What if waiting costs us the only chance?"),
    "belligerent": ("Is that supposed to intimidate me?", "I will not be spoken to like that.", "What if refusing to quarrel is the harder choice?"),
    "talkative": ("Wait, there is something else you should know.", "I cannot keep quiet about this.", "What if somebody is listening who should not be?"),
    "discipline": ("I can master my reaction.", "This is not the time to lose control.", "What if my example steadies someone else?"),
    "banter": ("Surely we can find something to laugh about.", "You look as though you need a friend.", "Could a joke restore trust rather than wound it?"),
}
# Strange is an observer-facing social complication. Specific variants are
# selected only for the actual owned specialization, never inferred from lineage.
STRANGE = {
    "unsettling": (("observer", "I cannot tell what you intend."),
                   ("observer", "Something about that behavior makes me uneasy."),
                   ("owner", "What have I done to make you afraid of me?")),
    "disarming": (("observer", "I underestimated you."),
                  ("observer", "You are not what I expected."),
                  ("owner", "Do not mistake my appearance for weakness.")),
    "distrust": (("observer", "Why should I believe your intentions?"),
                 ("observer", "I may have judged you unfairly."),
                 ("owner", "What would persuade you to trust me?")),
    "aesthetic": (("observer", "I find your appearance unfamiliar."),
                  ("observer", "I cannot decide whether I am fascinated or uncomfortable."),
                  ("owner", "I am more than what you see.")),
    "odor": (("observer", "What is that scent?"),
             ("observer", "I recognize that smell."),
             ("owner", "Is my scent troubling you?")),
}
SPECIES = {
    ("klenari", "disarming"): (
        ("observer", "That is not a child. Look at how they carry themselves."),
        ("owner", "You address me as though I cannot understand you."),
        ("observer", "How could I have mistaken such capability for helplessness?")),
    ("klenari", "unsettling"): (
        ("observer", "That childlike face makes it impossible to read your intent."),
        ("observer", "Why does such a small person make me so uneasy?"),
        ("owner", "Is it my appearance or something I actually did that frightens you?")),
    ("alef", "disarming"): (
        ("observer", "I cannot stop looking at you, but I cannot read you either."),
        ("observer", "Was that expression an invitation or a warning?"),
        ("owner", "Do not mistake fascination for understanding.")),
    ("alef", "unsettling"): (
        ("observer", "Was that a smile or a threat?"),
        ("observer", "Why are your eyes shining like that?"),
        ("owner", "Do not mistake my expression for agreement.")),
}
LINEAGE = {
    ("alef", "huaczwyk", "unsettling"): (
        ("observer", "Your vivid complexion is unlike anything I have seen."),
        ("observer", "I cannot tell whether your expression is amusement or anger."),
        ("owner", "Will you hear me as a person, rather than as an extraordinary rarity?")),
}
# Context only conditions an already drawn source. Jarmaran revenge and other
# lineage traditions are not assigned as Hatred, Vow or other new Traits.
HERITAGE = {
    ("klenari", "jarmaran"): (
        ("owner", "My grandmother told me a story about a debt like this."),
        ("owner", "Forgiveness does not mean forgetting."),
        ("circumstance", "A patterned quilt recalls a family account of revenge.")),
    ("klenari", "farleen"): (
        ("owner", "What would those who honor Farl say about this?"),
        ("circumstance", "A distant gathering's strange moonlit music recalls home."),
        ("owner", "How much do I really need to know?")),
    ("klenari", "stepmir"): (
        ("observer", "Those tattoos remind me of stories about Stepmir warriors."),
        ("owner", "My reputation precedes me, but you have not met me before."),
        ("circumstance", "An unexpected recognition of Stepmir heritage changes the reception.")),
    ("alef", "huaczwyk"): (
        ("observer", "I have heard of your lineage, but never met anyone like you."),
        ("owner", "Will you speak to me without treating me as a prize?"),
        ("circumstance", "Someone recognizes the rare lineage and offers unexpected protection.")),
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

"""Runtime-owned, setting-scoped creative profiles, never mechanical authority."""

FEAR_ESCALATION = (
    "Fear! Science Horror: visceral, epistemic, psychological and interpersonal. Understanding one phenomenon opens a new horror, not closure. Foil newfound security "
    "after discovery, rescue, victory or quiet transition during continuing play. Introduce bold independent "
    "calamities now, unforeshadowed or unrelated if appropriate: mass panic and hysteria, co-opted minds, "
    "grotesque transformations, a giant alien insect bursting through a wall, breaches of familiar reality. "
    "Escalate scale, intimacy, bodily danger or existential stakes; do not drift into interviews and paperwork. "
    "Make Major and Minor NPCs act, panic, fight and suffer. Invest in affection and conflicting private stakes; let deceit, manipulation and betrayal emerge from independent choices. Recontextualize earlier encounters through earned discoveries. GM Fiat may establish new causes and unmodeled history; "
    "scientific naturalism constrains explanations, not spectacle. Apply Epistemic Shock, separate Fear and "
    "native consequences as warranted. Commit supported effects; identify exact gaps without suppressing "
    "the entire development. Examples are not a script. Preserve prior success and actual terminal closure."
)

FEAR_RENDERING = (
    " In Fear!, portray committed spectacular calamities, collective panic, alien intrusion, "
    "and uncanny changes in trusted people directly as lived events, not as clues to investigate. Render compromised trust, guilt and involuntary psychological experience from established circumstances. "
    "Let discoveries lead to startling new experiences rather than tidy explanatory closure."
)

# Existing reviewed setting identity is sufficient for this single profile.
# No arbitrary authored instructions or fallback to Fear! for unknown settings.
def direction(rules):
    return " " + FEAR_ESCALATION if rules.get("setting") == "Fear!" else ""


def rendering(rules):
    return FEAR_RENDERING if rules.get("setting") == "Fear!" else ""

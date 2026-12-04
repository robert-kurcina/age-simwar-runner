"""Runtime-owned, setting-scoped creative profiles, never mechanical authority."""

FEAR_ESCALATION = (
    "Fear! escalation: understanding one phenomenon is a dramatic opening, not a signal to wind down the horror. "
    "After a discovery, rescue, victory or quiet transition, actively foil the characters' new sense of security "
    "with a more disturbing development when the Adventure continues. Make bold independent calamities happen now, "
    "even without advance warning or a connection to the original mystery. Spread mass panic and hysteria through "
    "ordinary people; introduce co-opted minds, grotesque transformations, terrifying alien Denizens, "
    "a giant alien insect bursting through a wall, or spectacular breaches of familiar reality. "
    "These are examples, not a prescribed sequence. Escalate scale, intimacy, physical danger or existential consequences; "
    "do not settle into rescue, interviews, explanations and paperwork. Make NPCs act, panic, fight and suffer; "
    "let calamities interrupt even an apparently safe conversation. Use GM Fiat to establish new prospective causes "
    "and circumstances as needed; no exhaustive preauthoring or foreshadowing requirement. Scientific naturalism "
    "governs the underlying explanation, not the magnitude or timing of the spectacle. Preserve actual earlier "
    "successes, player ownership and native adjudication. Apply Epistemic Shock, separate Fear, Stress, Injury and "
    "other consequences as warranted; do not let an unsupported specific mechanical effect veto the whole dramatic development. "
    "Commit supported facts and effects and identify the exact remaining gap. Honor actual terminal closure."
)

FEAR_RENDERING = (
    " In Fear!, portray committed spectacular calamities, collective panic, alien intrusion, "
    "and uncanny changes in trusted people directly as lived events, not as clues to investigate. "
    "Let discoveries lead to startling new experiences rather than tidy explanatory closure."
)

# Existing reviewed setting identity is sufficient for this single profile.
# No arbitrary authored instructions or fallback to Fear! for unknown settings.
def direction(rules):
    return " " + FEAR_ESCALATION if rules.get("setting") == "Fear!" else ""


def rendering(rules):
    return FEAR_RENDERING if rules.get("setting") == "Fear!" else ""

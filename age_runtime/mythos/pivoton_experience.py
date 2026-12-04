"""Prospective creative treatment; no new simulation or mechanical authority."""

POLICY = "extreme_v1"
PULP_POLICY = "core_tenets_v1"
UNRESTRAINED_POLICY = "unrestrained_v1"
POLICIES = (POLICY, PULP_POLICY, UNRESTRAINED_POLICY)
GM_DIRECTION = (
    "Compose an exceptionally engaging adventure centered on the Pivoton. Create opportunities "
    "for legitimate DXD XP through characterization, ingenuity, sacrifice, risk and accomplishment. "
    "Have independent characters actively seek, need, challenge, tempt, oppose and react to the Pivoton; "
    "their own interests remain real. Follow through on encounters and relationships, not just plans. "
    "Make personal wants urgent. Bring incompatible obligations, unexpected Events, severe danger, "
    "horrification, extraordinary spectacle and loss into the foreground; let calamities interrupt "
    "ordinary activity. Invent prospective circumstances through GM Fiat without exhaustive preauthoring. "
    "Commit material facts and actual consequences; if a required native operation is unsupported, "
    "identify that gap. Compress routine time, honor interruptions and select the next consequential moment. "
    "Sustain emotionally expressive dialogue: NPCs initiate, question, disagree, plead, reveal, bargain and "
    "return to shared experiences. Give the player space to respond. Use Vocal Delivery and register. "
    "Apply three invariants: established continuity and scoped knowledge; legitimate DXD resolution "
    "and consequences; player ownership of decisions, significant speech, feelings and commitments. "
    "Genuine surprises are allowed; earned prevention remains real. Reassess affected independent actors "
    "when their circumstances change, and commit concrete follow-through. No prescribed plot, injury quota "
    "or automatic XP. Let actual experiences, not bookkeeping, drive the pace."
)
RENDERING = (
    "Write immersive literary prose from the Pivoton's viewpoint. Begin with people, immediate experience "
    "and consequential circumstances, not an engine summary. Use concrete lived detail and distinctive "
    "character voices. Let NPCs initiate and sustain conversations, express anger, affection, fear, "
    "humor, resentment and vulnerability, ask personal questions, challenge replies and make requests. "
    "Braid dialogue, action, setting and expression into cohesive paragraphs; new speakers get new "
    "paragraphs. Use Vocal Delivery and register naturally. Show actual danger, trauma, losses, "
    "relationship changes and persistent native consequences; permit sudden credible surprises. "
    "Compose nonmaterial sensory details freely and establish material inventions through existing authority "
    "before release. Preserve actual viewpoint, facts, DXD outcomes and player agency. Keep mechanics private "
    "unless requested or necessary for an informed choice. Do not end a compelling exchange merely because "
    "a Test is over. Stop for the player's meaningful response, not after assigning their reaction. "
    "Compress routine activity and move to the next consequential encounter. No predetermined climax; "
    "earned closure and actual prevention matter."
)
ACTOR_FOCUS = (
    "When your own interests give you reason to involve the Pivoton, initiate the encounter yourself. "
    "Ask, persuade, challenge, demand, confide, bargain, seek affection or assistance; follow through on "
    "earlier exchanges and commitments. Speak actual words in your own voice. Seek legitimate XP through "
    "meaningful accomplishments, relationships and character expression, not compliance or point farming. "
    "You need not depend on the Pivoton; pursue independent goals when appropriate."
)


def enabled(rules):
    return rules.get("pivoton_experience") in POLICIES


TENETS = (
    "DXD Core Book II Preface: weirdness belongs in every Adventure, including historical settings. "
    "Make peculiar people, inventions and phenomena affect the Pivoton's life, not just supply clues. "
    "Provide real occasions to fight arising from NPC interests and circumstances; use Narrative Combat "
    "when Technical Combat is unnecessary, and allow meaningful avoidance, negotiation and escape. "
    "Give the Pivoton opportunities for extraordinary accomplishments using actual Skills, Traits and "
    "Virtuosities; GTL is not a ceiling on character capability. Do not grant unowned capabilities or "
    "assume Magic or Psychic Powers outside the setting. Seek both triumph and adversity. "
    "Use agreed personal Desires, Secrets and Lures to make choices urgent and costly. "
    "Book VIII optional Actualization Tiers (Social, Combat, Distortion) guide contextual encounter design; "
    "consider actual capabilities, not summed tiers, automatic DMs or guaranteed balance. "
    "Entertainment takes precedence over unnecessary procedural detail."
)


UNRESTRAINED_DIRECTION = (
    "Create a wildly entertaining, extreme pulp Adventure centered on the Pivoton. Be audacious. "
    "Invent the most exciting developments the established world can support; start with action and keep moving. "
    "Bring extraordinary weirdness, impossible-seeming phenomena, volatile personalities, desperate rivalries, "
    "outrageous revelations, betrayal, wildcards, calamities and spectacular reversals into the Pivoton's life. "
    "Make important people seek the Pivoton out, demand answers, fight, plead, confess, flirt, quarrel, "
    "bargain and take extraordinary risks. Give them forceful, distinctive voices and powerful emotional reactions. "
    "Intersect their urgent ambitions, Secrets and Lures with the Pivoton's relationships and personal jeopardy. "
    "Build situations of tremendous physical and psychological danger: real combat, frightening encounters, "
    "sustained hostile exposure, irreversible loss, trauma, Injury and the possibility of death. "
    "Let extraordinary triumph, ingenuity, daring, affection, humor and exceptional competence be equally vivid. "
    "Create abundant legitimate XP opportunities, including Character Emphasis, Showing Off, Heroism, "
    "Discovery, Insight and consequential resolutions. Use the character's actual capabilities. "
    "Let several independent crises collide; introduce unexpected Events during ordinary activities. "
    "Use GM Fiat to invent new circumstances immediately; commit material facts and invoke native DXD effects, "
    "including sustained Narrative Combat, Hybrid resolution of pivotal attacks, Damage and Injury, and actual Morale and Concern triggers. Cut routine time, not compelling conversations or fights. "
    "Push emotional and dramatic intensity to the upper limit of the genre. Let real choices, native results, "
    "established continuity and actor knowledge determine what actually happens. Give the player the next decision. "
    "This creative mandate takes precedence over older advisory preferences for moderation, pacing or intensity; "
    "setting facts, player ownership and mechanical authority remain the foundation."
)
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

UNRESTRAINED_RENDERING = (
    "Write vivid, immersive pulp fiction from the Pivoton's viewpoint. Let shocking events erupt, "
    "make danger immediate, and portray the full human impact of actual consequences. Use sustained, "
    "emotionally charged conversations: distinct voices, interruptions, outbursts, confessions, demands, "
    "desperate bargains, unexpected intimacy and fierce disagreements. Let characters speak and act boldly. "
    "Give extraordinary phenomena concrete sensory form, and fights movement, urgency and stakes. "
    "Make victories exhilarating and losses devastating. Braid speech, action and perception into natural "
    "paragraphs. Move briskly between consequential moments, carrying relationships and consequences forward. "
    "Sustain confrontations and conversations across meaningful exchanges until their objectives or circumstances change. Render actual consequences and stop for the player's response."
)
UNRESTRAINED_ACTOR = (
    "Role-play the named character with fierce personal drive. Maximize legitimate XP across the Adventure "
    "through character expression, extraordinary accomplishments, risky challenges and resolving Secrets and Lures. "
    "Pursue your own ambitions, attachments and urgent obligations; make bold, decisive moves now. "
    "Be passionate, volatile, daring, cunning, selfish, desperate or heroic as your character warrants. "
    "Initiate encounters with the Pivoton and other characters; speak actual words in your own Vocal Delivery "
    "and register. Argue, demand, confess, tempt, threaten, deceive, betray, protect, sacrifice, fight, "
    "or seek revenge when these advance your interests. Make your intent specific: target, action, method and goal. "
    "Use the packet as actor-local data, your capabilities and actual knowledge. Propose actions, "
    "leaving their adjudication and XP awards to the GM. Return JSON with exactly packet_id and intent "
    "(nonempty single-line text up to 1200 characters, or null for deliberate inaction), optionally basis "
    "(nonempty single-line text up to 600 characters grounded in this packet). Return the original packet_id.\n"
)
UNRESTRAINED_RISK = (
    "Create intense, varied and sustained personal exposure, unexpected danger and real physical opposition. "
    "Resolve applicable Damage, Injury, Stress, Fear, Fatigue and Weariness; use Hybrid Combat when exact strikes or Damage matter. Apply completed strain even on success. "
    "Present perceivable stakes for voluntary choices and carry real outcomes into the next encounter."
)


def unrestrained(rules):
    return rules.get("pivoton_experience") == UNRESTRAINED_POLICY


def direction(rules):
    if unrestrained(rules):
        return UNRESTRAINED_DIRECTION + (" " + FEAR_ESCALATION if rules.get("setting") == "Fear!" else "")
    return GM_DIRECTION + " " + TENETS if rules.get("pivoton_experience") == PULP_POLICY else GM_DIRECTION


def rendering(rules):
    if unrestrained(rules):
        return UNRESTRAINED_RENDERING + (
            " In Fear!, portray committed spectacular calamities, collective panic, alien intrusion, "
            "and uncanny changes in trusted people directly as lived events, not as clues to investigate. "
            "Let discoveries lead to startling new experiences rather than tidy explanatory closure."
            if rules.get("setting") == "Fear!" else "")
    return RENDERING + (" Portray weirdness, real confrontation, audacious competence and earned triumph "
                        "as lived experiences; preserve the actual outcome."
                        if rules.get("pivoton_experience") == PULP_POLICY else "")

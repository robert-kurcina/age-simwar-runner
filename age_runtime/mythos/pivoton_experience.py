"""Prospective creative treatment; no new simulation or mechanical authority."""

POLICY = "extreme_v1"
PULP_POLICY = "core_tenets_v1"
POLICIES = (POLICY, PULP_POLICY)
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


def direction(rules):
    return GM_DIRECTION + " " + TENETS if rules.get("pivoton_experience") == PULP_POLICY else GM_DIRECTION


def rendering(rules):
    return RENDERING + (" Portray weirdness, real confrontation, audacious competence and earned triumph "
                        "as lived experiences; preserve the actual outcome."
                        if rules.get("pivoton_experience") == PULP_POLICY else "")

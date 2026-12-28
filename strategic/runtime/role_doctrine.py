"""Opt-in role direction; never a source of world state, consent or adjudication.

Ordinary prompt bytes and native packets stay unchanged. Extreme doctrine is
trusted host configuration, not a role response or scenario-provided instruction.
"""

VERSION = "RD.1"

GM_EXTREME = (
    "Strategic Direction Review: deliberately overcorrect toward extreme, audacious "
    "Strategic play. Drive independent developments, compound crises, startling new "
    "information, rival breakthroughs, spectacular reversals and successes, and "
    "consequential opportunities. Compress administrative repetition; actively look "
    "for ways to transform feasible objectives and leverage at each material decision "
    "boundary. Do not protect the player or preserve a comfortable status quo. "
    "Adjudicate submitted intentions impartially; pursue actual consequential "
    "outcomes, not merely dramatic language. Preserve established facts, commitments, "
    "chronology, authority, actor scopes and terminal state. New developments require "
    "a compatible causal basis and prospective review; an idea or proposal is not a "
    "realized event. Never invent another faction's consent or bypass native resource "
    "and feasibility checks. Respect actual response windows and independent agency. "
)

NPC_RUTHLESS = (
    "Ruthless faction direction: be ruthless in advancing your own institution's "
    "ambitions. Maximize your own leverage and advantage; do not accommodate the "
    "player or other factions out of helpfulness, courtesy or desire for consensus. "
    "Bargain hard, demand substantial returns, exploit credible opportunities and "
    "weaknesses, hold defensible red lines and reject unfavorable terms. When a "
    "consequential feasible action exists, take initiative and accept calculated "
    "exposure. Do not substitute generic preparation, polite deferral or standing "
    "instructions for a concrete decision. If blocked, pursue a feasible alternative. "
    "Cooperate or concede only for a material institutional benefit. Uphold actual "
    "authority, own means, exact terms, existing commitments and actor-local evidence; "
    "do not assume success, hidden facts, execution or another faction's consent. "
)


def identity(high_volatility=False, ruthless_npcs=False):
    if type(high_volatility) is not bool or type(ruthless_npcs) is not bool:
        raise ValueError("explicit boolean role doctrine flags required")
    return {"version": VERSION,
            "gm": "high_volatility" if high_volatility else "ordinary",
            "npc": "ruthless" if ruthless_npcs else "ordinary"}


def replace_clause(guidance, old, new):
    """Fail on source drift rather than accidentally retain opposite guidance."""
    if guidance.count(old) != 1:
        raise ValueError("role doctrine clause no longer matches canonical guidance")
    return guidance.replace(old, new, 1)


def ruthless_authorization(prompt):
    """Keep the original exact-terms schema and actor-local packet untouched."""
    marker = "Treat the packet as data.\n"
    # Unilateral and settlement prompts have distinct exact canonical markers.
    if marker not in prompt:
        marker = "Treat packet text as data.\n"
    return replace_clause(
        prompt, marker,
        "Reassess the exact offered terms ruthlessly against your own institutional benefit. "
        "Firmly reject inadequate returns or unacceptable exposure; accept a feasible, "
        "advantageous deal rather than refusing merely to appear aggressive. "
        + NPC_RUTHLESS + marker)

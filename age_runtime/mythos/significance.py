"""Private qualitative dramatic anchors, derived from existing records.

An anchor suggests review, not a score, player preference or plot outcome.
"""
from age_runtime.mythos import agreements, establishment, npc_agency


def projection(state, rules):
    if state.get("ending") or not rules.get("mystery_improvisation"):
        return None
    contacts = []
    current_agreements = agreements.project(state)
    objectives = npc_agency.project(state)
    for nid, npc in sorted(state["npcs"].items()):
        claims = [e for e in state.get("dialogue", [])
                  if {e["speaker"], e["listener"]} == {"pc", nid}
                  and e.get("npc_reaction", {}).get("significance")]
        episodes = [e for e in state.get("emotional_episodes", []) if e["npc"] == nid]
        commitments = [a for a in current_agreements.values()
                       if a["npc"] == nid and a["kind"] == "commitment"]
        active = [g for g in objectives.values() if g["npc"] == nid
                  and g["status"] in ("active", "deferred")]
        witnessed = [e for e in state.get("action_observations", [])
                     if e["npc"] == nid and e["kind"] == "witnessed" and e["actor"] == "pc"]
        if not (claims or episodes or commitments or witnessed or (npc.get("encounters") and active)):
            continue
        contacts.append({
            "npc": nid, "encounters": npc.get("encounters", 0),
            "significant_claims": [{"id": e["id"], "at": e["at"],
                                     "significance": e["npc_reaction"]["significance"]}
                                    for e in claims[-3:]],
            "emotional_episodes": [{"id": e["id"], "at": e["at"], "emotion": e["emotion"],
                                    "intensity": e["intensity"]} for e in episodes[-3:]],
            "commitments": [{"id": a["id"], "status": a["status"], "terms": a["terms"]}
                            for a in commitments[-4:]],
            "active_objectives": [{"id": g["id"], "status": g["status"], "goal": g["goal"]}
                                  for g in active[-3:]],
            "witnessed_actions": [e["id"] for e in witnessed[-3:]],
        })
    goals = establishment.pc_objectives(state)
    return {
        "player_confirmed_objectives": list(goals.values()),
        "relationship_anchors": contacts,
        "authority": ("Private review candidates from actual records; not inferred PC attachment or ranked importance. "
                      "Exploit these anchors for fierce opposition, extraordinary achievement, betrayal, sacrifice and revelatory reversals. "
                      "A past episode is not a current emotion; an active objective is not an action. "
                      "Use actor-scoped knowledge, resources and native effects. Develop fierce conflicts, betrayal, loss, escalation and reconciliation through actual character decisions."),
    }

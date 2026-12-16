"""Opt-in, read-only experimental Direction cue; never native authority.

Run from the repository root: python -m tools.masked_direction CHECKPOINT
--seed INTEGER. The default output contains ONLY the selected cue (or null).
--private-record is for the trusted facilitator, never the GM/player packet.
Freeze the seed/version and reuse the recorded selection at the same revision.
"""
import argparse
import hashlib
import json
from pathlib import Path

VERSION = "md1-v1"
CUES = {
    "cooperative": (
        "Ingenuity. Solidarity. Opportunity. Let an existing ability, achievement or relationship make a remarkable opportunity conceivable.",
        "Relief. Gratitude. Achievement. Explore a credible opportunity for accomplishment or catharsis without erasing its costs.",
    ),
    "adversarial": (
        "Collision. Temptation. Dilemma. Consider an independent development that challenges existing assumptions or commitments.",
        "Calamity. Reversal. Resolve. Imagine a daring circumstance that tests the Pivoton's ambitions without negating earned success.",
    ),
    "revelatory": (
        "Comprehension. Recognition. Wonder. Explore a credible discovery that changes what the Pivoton understands.",
        "Convergence. Revelation. Recontextualization. Consider whether experienced circumstances could acquire an extraordinary new significance.",
    ),
}


def _count(value):
    return len(value) if value is not None else None


def evidence(checkpoint):
    """One verified native snapshot; collect bounded evidence, not a story score."""
    from age_runtime.mythos import admission, agreements, mythos, npc_agency
    state = mythos.read(Path(checkpoint))
    with admission.bind(state["scenario"]):
        mythos.verify(state)
        revision = mythos.digest(state)
        result = {"revision": revision, "source": state["source"],
                  "terminal": bool(state["ending"]),
                  "pending_morale": bool(state.get("pending_morale"))}
        if result["terminal"] or result["pending_morale"]:
            return result
        packet = mythos.gm_context(state)
        if packet["player_surface"]["revision"] != revision:
            raise ValueError("projection revision mismatch")
        ref, public = packet["referee"], packet["player_surface"]
        direction = ref.get("dramatic_direction_review")
        d = direction or {}
        graph = ref.get("mystery_graph")
        threads = None if graph is None else sorted({t["id"] for t in graph.get("threads", []) if t["status"] == "encountered"})
        commitments = (sorted(a["id"] for a in agreements.project(state).values()
                              if a["kind"] == "commitment" and a["status"] == "active")
                       if "agreement_history" in state else None)
        objectives = (sorted(g["id"] for g in npc_agency.project(state).values()
                             if g["status"] in ("active", "deferred"))
                      if "npc_objectives" in state else None)
        pc = state.get("dxd", {})
        tests = pc.get("tests")
        recent = (None if tests is None else [
            {"turn": t["turn"], "action": t["action"], "passed": t["result"]["passed"]}
            for t in tests[-3:]])
        review = ref.get("adventure_xp_review")
        observed = d.get("recent_player_evidence")
        # Bounded by the latest actual Spotlight, not fictional-time quotas.
        focus = next((s for s in reversed(state.get("pacing", {}).get("spotlights", []))
                      if s["status"] in ("active", "completed")), None)
        recent_awards = None
        if focus and "experience" in public:
            recent_awards = [
                {"category": a.get("category", "Emphasis"), "xp": a["xp"], "turn": a["turn"]}
                for a in pc.get("adventure_awards", []) + pc.get("emphasis_awards", [])
                if a["turn"] >= focus["opened_turn"]]
        result.update(
            condition=d.get("consequential_risk", {}).get("pivoton"),
            min_stress=pc.get("concerns", {}).get("min_stress", 0) if "concerns" in pc else None,
            encountered_threads=threads, active_commitments=commitments,
            active_npc_objectives=objectives,
            player_objectives=_count(d.get("player_confirmed_objectives")),
            recent_evidence_count=None if observed is None else len(set(observed)),
            active_pressures=None if direction is None else [p["clock"] for p in d["active_pressures"]],
            recent_tests=recent, xp_total=public.get("experience", {}).get("total"),
            recent_awards=recent_awards,
            recent_events=None if "events_seen" not in state else state["events_seen"][-3:],
            uncredited_fact_ids=None if review is None else [f["id"] for f in review["recent_pc_known_uncredited_facts"]],
            resources={k: pc.get(k) for k in ("favor", "drama", "inspirations")},
        )
        return result


def select(e, seed):
    """Private qualitative weights. Never consume native or Prime randomness."""
    if type(seed) is not int:
        raise ValueError("integer private seed required")
    record = {"version": VERSION, "seed": seed, "evidence": e, "cue": None,
              "direction": None, "weights": {}, "reasons": []}
    if e.get("terminal") or e.get("pending_morale"):
        record["reasons"].append("native closure or pending resolution")
        return record
    keys = ("condition", "encountered_threads", "active_commitments", "active_npc_objectives",
            "player_objectives", "recent_evidence_count", "active_pressures", "recent_tests", "xp_total", "recent_awards")
    if all(e.get(k) is None for k in keys):
        record["reasons"].append("no usable evidence")
        return record
    w = {k: 2 for k in CUES}
    def add(k, n, reason):
        w[k] += n
        record["reasons"].append(reason)
    condition = e.get("condition") or {}
    concerns = condition.get("concerns", {})
    degrees = condition.get("degrees", {})
    injury = condition.get("physical_injury", {})
    if any(degrees.values()) or injury.get("injury", 0) > 0:
        add("cooperative", 2, "native Concern degree or Injury: consider contrasting opportunity")
    elif (concerns.get("fatigue", 0) or concerns.get("weariness", 0)
          or (e.get("min_stress") is not None and concerns.get("stress", 0) > e["min_stress"])):
        add("cooperative", 1, "native strain above intrinsic floor")
    if e.get("active_pressures") or e.get("active_npc_objectives") or e.get("active_commitments"):
        add("adversarial", 2, "recorded independent pressure or unresolved actor obligation")
    if e.get("player_objectives"):
        add("cooperative", 1, "confirmed player objective")
    if e.get("recent_awards"):
        add("cooperative", 1, "recorded recent XP award: consider an earned consequence")
    elif any(t["passed"] for t in e.get("recent_tests") or []):
        add("cooperative", 1, "recent passed Test: possible opportunity, not proof of accomplishment")
    if any(not t["passed"] for t in e.get("recent_tests") or []):
        add("cooperative", 1, "recent failed Test: alternative approach may be valuable")
    if e.get("encountered_threads") or (e.get("recent_evidence_count") or 0) >= 2:
        add("revelatory", 2, "encountered thread or several observations: consider comprehension")
    record["weights"] = w
    # Fixed domain, independent of native RNG. Same revision/seed/version => same draw.
    address = f'{VERSION}:{seed}:{e["revision"]}'.encode()
    draw = int.from_bytes(hashlib.sha256(address + b":direction").digest(), "big") % sum(w.values())
    for direction, weight in w.items():
        if draw < weight:
            record["direction"] = direction
            break
        draw -= weight
    variants = CUES[record["direction"]]
    index = int.from_bytes(hashlib.sha256(address + b":premise").digest(), "big") % len(variants)
    # Without encountered evidence, do not suggest a connection between prior observations.
    if record["direction"] == "revelatory" and not (e.get("encountered_threads") or (e.get("recent_evidence_count") or 0) >= 2):
        index = 0
    record["cue"] = variants[index]
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--private-record", action="store_true")
    args = parser.parse_args()
    record = select(evidence(args.checkpoint), args.seed)
    print(json.dumps(record if args.private_record else record["cue"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

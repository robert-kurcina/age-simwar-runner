"""Book VII Epistemic Shock, opt-in Narrative trial (Core #242).

Stress is native; XP is awarded from committed new exposure, never a requested
XP value. Temporary effects use a bounded chronological proxy for the ordinary
two-AP Initiative; no tactical AP loop, Stun Damage, or invented Injury.
"""
from datetime import datetime, timedelta
from age_runtime.mythos import gm_facts


def enabled(rules):
    return rules.get("epistemic_shock") is True


def validate(state, rules, request):
    if "epistemic_shock" not in request:
        return
    spec = request["epistemic_shock"]
    if (not enabled(rules) or not isinstance(spec, dict)
            or set(spec) != {"revelation", "acute"}
            or not isinstance(spec["revelation"], str) or type(spec["acute"]) is not bool
            or "strain" in request):
        raise ValueError("invalid reviewed Epistemic Shock")
    mode = request["resolution"]
    if mode == "certain":
        exposure = request.get("exposure", {})
        if (not isinstance(exposure, dict) or set(exposure) != {"concerns"}
                or not isinstance(exposure["concerns"], dict)
                or set(exposure["concerns"]) != {"stress"}
                or type(exposure["concerns"]["stress"]) is not int
                or not 1 <= exposure["concerns"]["stress"] <= 100):
            raise ValueError("Epistemic Shock directly assigns only Stress")
    elif mode != "morale" or request.get("morale") != {"kind": "shock", "trigger": "amazement"}:
        raise ValueError("Epistemic Shock uses only direct Stress or Shock/Amazement")
    root = spec["revelation"]
    facts = gm_facts.projection(state, actor="pc")
    if not any(f["id"] == root for f in facts):
        raise ValueError("Revelation must be PC-known")
    prior = state["dxd"].get("epistemic_shock", [])
    if root != request["fact"] and not any(e["revelation"] == root for e in prior):
        raise ValueError("follow-up must refer to an already resolved Revelation")
    if any(e["fact"] == request["fact"] for e in prior):
        raise ValueError("Revelation exposure already resolved")


def tier(stress):
    return 50 if stress >= 30 else 20 if stress >= 20 else 10 if stress >= 10 else 0


def status(state):
    pc = state["dxd"]
    stored = pc.get("epistemic_status", {})
    if not stored:
        return {}
    seconds = max(0, int((datetime.fromisoformat(stored["until"])
                          - datetime.fromisoformat(state["time"])).total_seconds()))
    if not seconds:
        return {}
    delay = min(2, (seconds + 4) // 5) if stored["delay"] else 0
    label = ("Stunned" if delay >= 2 else "Distracted" if delay else "Fazed")
    hp = pc.get("hitpoints", {})
    effective = (0 if delay >= 2 else max(0, hp.get("current", 0) - (hp.get("capacity", 0) + 1)//2)
                 if delay else hp.get("current", 0))
    return {"status": label, "delay": delay, "seconds": seconds, "effective_hitpoints": effective}


def set_effect(state, stress):
    pc = state["dxd"]
    prior = status(state)
    if stress < 10:
        return None
    delay = 2 if stress >= 30 else 1 if stress >= 20 else 0
    # Do not stack ordinary Delay or downgrade an extant stronger effect.
    if prior.get("delay", 0) > delay:
        return prior["status"]
    seconds = max(5 * delay if delay else 10, prior.get("seconds", 0) if prior.get("delay", 0) == delay else 0)
    pc["epistemic_status"] = {"delay": delay, "until": (datetime.fromisoformat(state["time"])
                                + timedelta(seconds=seconds)).isoformat()}
    return status(state)["status"]


def clear_fazed_on_recovery(state):
    if status(state).get("status") == "Fazed":
        state["dxd"].pop("epistemic_status", None)


def record(state, request, stress, test_index=None):
    pc = state["dxd"]
    spec = request["epistemic_shock"]
    root = spec["revelation"]
    ledger = pc.setdefault("epistemic_shock", [])
    prior = [e for e in ledger if e["revelation"] == root]
    total = sum(e["stress"] for e in prior) + stress
    paid = sum(e["xp"] for e in prior)
    challenge = (test_index is not None and
                 pc["tests"][test_index - 1]["result"].get("dof", 0) >= 1 and
                 not pc["tests"][test_index - 1]["result"]["passed"])
    # A qualifying Challenge from the same Revelation is an alternative
    # minimum, not a second award. Subsequent increments credit the difference.
    award = max(0, max(tier(total), 10 if challenge else 0) - paid)
    effect = set_effect(state, stress) if spec["acute"] else None
    receipt = {"revelation": root, "fact": request["fact"], "stress": stress,
               "total_stress": total, "xp": award, "acute": spec["acute"],
               "effect": effect, "at": state["time"],
               **({"test": test_index} if test_index is not None else {})}
    ledger.append(receipt)
    if award:
        pc["xp"] = pc.get("xp", 0) + award
        pc.setdefault("adventure_awards", []).append({
            "actor": "pc", "category": "Epistemic Shock",
            "accomplishment": "Experienced a consequential Revelation.",
            "fact": request["fact"], "xp": award, "at": state["time"],
            "turn": state["turn"], "session": pc.get("drama", {}).get("session", 0),
            **({"test": test_index} if test_index is not None else {})})
    return receipt


GUIDANCE = (
    "Core #242: Epistemic Shock is Stress only. Establish compelling PC-known facts and "
    "judge actual comprehension and implications, not merely seeing a strange thing. "
    "Use native_adjudication with epistemic_shock {revelation: root fact ID, acute: bool}; "
    "first exposure uses its own fact as root; further implications use a new local "
    "PC-known fact and the original root. Choose certain exposure {concerns: {stress: N}} "
    "or morale {kind: shock, trigger: amazement}, not both. No strain or other exposure "
    "in that operation. Separate Fear/Bravery when independently warranted. XP is "
    "automatic from committed Stress, 10/20/50 at cumulative 10/20/30; no duplicate "
    "Challenge award. Acute 10/20/30 gives Fazed/Distracted/Stunned; continuing exposure "
    "can set acute false. No Stun Damage or forced Disability. In Narrative play a "
    "10-second Initiative proxy and five seconds per ordinary Delay are used. "
    "Resolve immediate danger while temporarily impaired; regain_composure advances "
    "only the required interval, not Safety or automatic Stress recovery. Full technical "
    "AP, physical attack coupling and separate NPC Epistemic Shock authority remain outside this trial."
)

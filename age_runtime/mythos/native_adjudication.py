"""Bounded trusted GM adjudication of a novel, established local situation.

The GM supplies semantic authority, not a state patch. Native functions own
rolls, Concern thresholds, Injury lifecycle and Morale effects. No new combat
or general effects language.
"""
import copy
import re
from random import Random
from datetime import datetime, timedelta

from age_runtime.core import dxd, dxd_conditions, dxd_fall, dxd_hitpoints, dxd_injury, dxd_morale, dxd_modifiers
from age_runtime.mythos import dice_allocation, fear_behavior, pacing, gm_facts, epistemic_shock, hooks


class Strain:
    """One accepted exposure and optional committed additional AP; native dice, not GM points."""
    def __init__(self, spec, seed):
        self.exertion = spec.get("exertion", False)
        self.interval = spec.get("stress_interval_seconds")
        self.elapsed = 0
        self.rolls = []
        self.stress = 0
        self.rng = Random(seed)
        self.additional_ap = spec.get("additional_ap")
        self.ap_rng = Random(f"{seed}:additional-ap")
        self.ap_roll = None

    def start(self, pc):
        """Charge one explicitly committed additional AP at action onset."""
        if self.additional_ap is not None and self.ap_roll is None:
            self.ap_roll = self.ap_rng.randint(1, 6)
            dxd_conditions.add(pc["concerns"], fatigue=self.ap_roll)
            dxd_conditions.refresh_sleep_limit(pc["concerns"], pc["activity"], pc["attributes"])

    def boundary(self):
        units = ([10] if self.exertion else []) + ([self.interval] if self.interval else [])
        return min((unit - self.elapsed % unit for unit in units), default=None)

    def advance(self, pc, seconds):
        before = self.elapsed
        self.elapsed += seconds
        count = self.elapsed // 10 - before // 10 if self.exertion else 0
        rolls = [self.rng.randint(1, 6) for _ in range(count)]
        stress = self.elapsed // self.interval - before // self.interval if self.interval else 0
        self.rolls.extend(rolls)
        self.stress += stress
        dxd_conditions.add(pc["concerns"], fatigue=sum(rolls), stress=stress)
        dxd_conditions.refresh_sleep_limit(pc["concerns"], pc["activity"], pc["attributes"])

    def receipt(self):
        receipt = {"elapsed_seconds": self.elapsed, "fatigue_dice": list(self.rolls),
                   "fatigue": sum(self.rolls), "stress": self.stress}
        if self.ap_roll is not None:
            receipt.update(additional_ap=self.additional_ap,
                           additional_ap_fatigue_die=self.ap_roll,
                           fatigue=receipt["fatigue"] + self.ap_roll)
        return receipt


def _validate_strain(rules, request):
    if "strain" not in request:
        return
    spec = request["strain"]
    if (rules.get("injury_accounting") != "cumulative_v1" or not isinstance(spec, dict)
            or not spec or set(spec) - {"exertion", "stress_interval_seconds", "additional_ap"}
            or ("exertion" in spec and spec["exertion"] is not True)
            or ("stress_interval_seconds" in spec and (type(spec["stress_interval_seconds"]) is not int
                or spec["stress_interval_seconds"] not in (60, 600, 3600)))
            or ("additional_ap" in spec and (spec["additional_ap"] not in ("rushing", "hasty")
                or request["seconds"] > 10))
            or request["resolution"] not in ("test", "certain")):
        raise ValueError("invalid reviewed sustained strain")
    for key in ("exposure", "on_success", "on_failure"):
        value = request.get(key, {})
        concerns = value.get("concerns", {}) if isinstance(value, dict) else {}
        if isinstance(concerns, dict) and (((spec.get("exertion") or "additional_ap" in spec) and concerns.get("fatigue"))
                or ("stress_interval_seconds" in spec and concerns.get("stress"))):
            raise ValueError("do not duplicate strain with resolved Concern points")


def _text(value):
    return (isinstance(value, str) and 1 <= len(value.strip()) <= 240
            and len(value) <= 240 and not any(ord(c) < 32 or ord(c) == 127 for c in value))


def _effects(state, rules, value):
    if not isinstance(value, dict) or set(value) - {"injury", "concerns", "fall"}:
        raise ValueError("invalid native consequence")
    injury = value.get("injury", 0)
    pool = state["dxd"].get("injury")
    if (type(injury) is not int or injury < 0
            or injury and (not rules.get("native_injury_lifecycle") or not pool
                           or injury > pool["capacity"] + 2 * pool["size"])):
        raise ValueError("invalid resolved Injury")
    if "fall" in value:
        if "injury" in value or rules.get("injury_accounting") != "cumulative_v1":
            raise ValueError("fall must not duplicate resolved Injury and requires reviewed accounting")
        dxd_fall.validate(state["dxd"], value["fall"])
    concerns = value.get("concerns", {})
    if (not isinstance(concerns, dict) or set(concerns) - {"fatigue", "stress", "weariness"}
            or any(type(n) is not int or not 0 <= n <= 100 for n in concerns.values())):
        raise ValueError("invalid Concern exposure")


def _apply_effects(state, value, action_id):
    pc = state["dxd"]
    if value.get("injury"):
        dxd_injury.apply(pc["injury"], value["injury"])
    fall = dxd_fall.apply(pc, value["fall"], f"{state['seed']}:{state['turn']}:{action_id}:fall") if "fall" in value else None
    dxd_conditions.add(pc["concerns"], **value.get("concerns", {}))
    return fall


def validate(state, rules, request):
    required = {"kind", "fact", "basis", "seconds", "resolution", "stakes"}
    if (not isinstance(request, dict) or not required <= set(request)
            or set(request) - required - {"test", "morale", "dice", "on_success", "on_failure", "exposure", "strain", "epistemic_shock", "ad_hoc_hook", "activity_receipt", "inspiration_cues"}
            or request["kind"] != "native_adjudication"
            or ("activity_receipt" in request and request["activity_receipt"] != "v1")
            or not _text(request["basis"]) or not _text(request["stakes"])
            or type(request["seconds"]) is not int or not 1 <= request["seconds"] <= 3600
            or not isinstance(request["fact"], str)
            or not re.fullmatch(r"fact:[a-z][a-z0-9_-]{0,63}", request["fact"])):
        raise ValueError("invalid native adjudication request")
    epistemic_shock.validate(state, rules, request)
    pc = state["dxd"]
    if epistemic_shock.status(state).get("delay") and request["resolution"] == "test":
        raise ValueError("ordinary Delay prevents significant action until composure returns")
    if (not rules.get("narrative_establishment") or not pc.get("activity")
            or state["ending"] or state.get("pending_morale")
            or pc["activity"]["status"] != "awake" or dxd_hitpoints.incapacitated(pc)
            or (fear_behavior.constrained(state, rules) and not
                (epistemic_shock.enabled(rules) and request["resolution"] in ("certain", "morale")))):
        raise ValueError("native adjudication unavailable")
    if datetime.fromisoformat(state["time"]) + timedelta(seconds=request["seconds"]) > datetime.fromisoformat(rules["end"]):
        raise ValueError("native adjudication exceeds horizon")
    facts = gm_facts.projection(state, actor="pc")
    # Require a current, locally perceived established situation. GM-private
    # facts, superseded facts and remote facts cannot authorize exposure.
    all_facts = gm_facts.projection(state)
    fact = next((f for f in facts if f["id"] == request["fact"]), None)
    actual = next((f for f in all_facts if f["id"] == request["fact"]), None)
    if (fact is None or actual is None or "superseded_by" in actual
            or fact["location"] != state["location"]):
        raise ValueError("native adjudication requires current local PC-known GM fact")
    if any(isinstance(h, dict) and h.get("narrative", {}).get("kind") == "native_adjudication"
           and h["narrative"]["fact"] == request["fact"] for h in state["history"]):
        raise ValueError("fact already adjudicated; establish materially changed circumstances")
    _validate_strain(rules, request)
    from age_runtime.mythos import continuing_pressure
    if (request.get("strain", {}).get("stress_interval_seconds")
            and continuing_pressure.active(state, "active")):
        raise ValueError("continuing pressure already accounts for timed Stress")
    mode = request["resolution"]
    extra = set(request) - required - {"strain", "epistemic_shock", "activity_receipt"}
    if mode == "test":
        if "test" not in extra or extra - {"test", "dice", "on_success", "on_failure", "ad_hoc_hook", "inspiration_cues"}:
            raise ValueError("invalid native Test fields")
        spec = request["test"]
        if (not isinstance(spec, dict)
                or not {"attribute", "tn", "significance", "decision"} <= set(spec)
                or set(spec) - {"attribute", "tn", "significance", "decision", "skill", "traits", "narrative"}
                or not isinstance(spec["attribute"], str) or spec["attribute"] not in pc["attributes"]
                or type(spec["tn"]) is not int or not 1 <= spec["tn"] <= max(dxd.STANDARD_TNS)
                or spec["significance"] not in ("routine", "minor", "important", "critical")
                or type(spec["decision"]) is not bool
                or ("narrative" in spec and type(spec["narrative"]) is not bool)
                or ("skill" in spec and (not isinstance(spec["skill"], str) or spec["skill"] not in pc["skills"]))
                or ("traits" in spec and (not isinstance(spec["traits"], list)
                    or any(not isinstance(t, str) or t not in pc["traits"] for t in spec["traits"])))):
            raise ValueError("invalid native Test specification")
        from age_runtime.mythos import player_inspiration
        player_inspiration.tags(state, rules, spec, request)
        dxd_modifiers.gather(pc["attributes"], pc["skills"], pc["traits"], spec)
        if "ad_hoc_hook" in request:
            hooks.reviewed_ad_hoc(state, rules, spec, request["ad_hoc_hook"])
        for key in ("on_success", "on_failure"):
            _effects(state, rules, request.get(key, {}))
    elif mode == "morale":
        if "morale" not in extra or extra - {"morale", "dice"}:
            raise ValueError("invalid Morale fields")
        hazard = request["morale"]
        if (not isinstance(hazard, dict) or set(hazard) != {"kind", "trigger"}
                or not all(isinstance(v, str) for v in hazard.values())):
            raise ValueError("invalid Morale specification")
        spec = dxd_morale.specification(hazard["kind"], hazard["trigger"])
    elif mode == "certain":
        if extra != {"exposure"}:
            raise ValueError("certain resolution requires explicit exposure")
        _effects(state, rules, request["exposure"])
        return None, None
    else:
        raise ValueError("invalid resolution mode")
    # A consequential eligible player resource decision must be supplied
    # before execution. No silent automatic Favor/Drama expenditure.
    choice = None
    if "dice" in request:
        _, choice = dice_allocation.split({"action": "native_adjudication", "dice": request["dice"]}, rules)
        dice_allocation.validate(state, rules, spec, choice)
    elif rules.get("player_dice_allocation") and any(dice_allocation.limits(state, rules, spec).values()):
        raise ValueError("explicit player dice allocation required, including zero")
    return spec, choice


def execute(state, rules, request, activity_segment, resolve, ending_projection):
    spec, choice = validate(state, rules, request)
    pc = state["dxd"]
    hook_scene = pacing.scene_instance(state) if "ad_hoc_hook" in request else None
    state["turn"] += 1
    if rules.get("routine_observations"):
        state["routine_source"] = None
    started = datetime.fromisoformat(state["time"])
    strain = Strain(request["strain"], f"{state['seed']}:{state['turn']}:{request['fact']}:strain") if "strain" in request else None
    if strain is not None:
        strain.start(pc)
    reason = activity_segment(state, rules, request["seconds"], "active",
                              interruptible=True, abstract=not (epistemic_shock.enabled(rules) and
                              request["resolution"] in ("certain", "morale")), strain=strain)
    elapsed = int((datetime.fromisoformat(state["time"]) - started).total_seconds())
    selected_hook = None
    if not reason and hook_scene is not None:
        pacing.reconcile_scene(state, rules)
        try:
            if pacing.scene_instance(state) != hook_scene:
                raise ValueError("Scene changed")
            selected_hook = hooks.reviewed_ad_hoc(state, rules, spec, request["ad_hoc_hook"])
        except ValueError:
            reason = "hook_expired"
    action_id = "native:" + request["fact"]
    passed = False
    fall = None
    revelation = None
    if not reason:
        stress_before = pc["concerns"]["stress"]
        mode = request["resolution"]
        if mode == "certain":
            fall = _apply_effects(state, request["exposure"], action_id)
            passed = True
        else:
            action = {"id": action_id, "test": copy.deepcopy(spec)}
            if choice is not None:
                action["dice_choice"] = choice
            if selected_hook is not None:
                action["character_hook"] = selected_hook
            if mode == "morale":
                action["test"]["morale_event"] = action_id
            # Resource eligibility may change during the action. Reject the
            # transition rather than silently reduce an accepted allocation.
            from age_runtime.mythos import player_inspiration
            if mode == "test":
                action["inspiration_tags"] = player_inspiration.tags(state, rules, spec, request)
                action["offer_inspiration"] = player_inspiration.eligible(state, rules, spec)
            passed = resolve(state, rules, action)
            result = pc["tests"][-1]["result"]
            if action.get("offer_inspiration") and not passed:
                player_inspiration.defer(state, request, action, elapsed, strain)
                return
            if selected_hook is not None:
                hooks.record_voluntary(state, action, rules)
            if mode == "morale":
                dxd_morale.apply(pc["morale"], pc["concerns"],
                                 **request["morale"], result=result, event=action_id,
                                 turn=state["turn"], grit=pc["skills"].get("Grit", 0))
            else:
                fall = _apply_effects(state, request.get("on_success" if passed else "on_failure", {}), action_id)
        if "epistemic_shock" in request:
            revelation = epistemic_shock.record(state, request, pc["concerns"]["stress"] - stress_before,
                                                 len(pc["tests"]) if mode == "morale" else None)
    dxd_conditions.refresh_sleep_limit(pc["concerns"], pc["activity"], pc["attributes"])
    state["last_result"] = {"action": action_id, "success": passed, "elapsed_seconds": elapsed,
                            **({"adjudication": {k: result[k] for k in ("passed", "dos", "dof", "margin")}}
                               if not reason and request["resolution"] != "certain" else {}),
                            **({"interrupted": reason} if reason else {}),
                            **({"fall": fall} if fall is not None else {}),
                            **({"strain": strain.receipt()} if strain is not None else {}),
                            **({"epistemic_shock": {k: revelation[k] for k in ("stress", "total_stress", "xp", "effect")}}
                               if revelation is not None else {})}
    if pc.get("injury") and dxd_injury.projection(pc["injury"])["status"] == "dead":
        state["ending"] = ending_projection(state, rules, "character_death", action_id)
    elif state["time"] >= rules["end"]:
        state["ending"] = ending_projection(state, rules, "limit", action_id)
    else:
        pacing.reconcile_scene(state, rules)
    if request.get("activity_receipt") == "v1":
        pacing.record_activity(state, action_id)

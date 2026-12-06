"""DXD Book III bounded humanoid character derivation.

Height & Weight table: vault-sarnalen a6e0058e340a63c9cf4f9c6fd26a75c340569782.
Rows are (height inches, weight pounds, SIZ); table takes precedence over approximation.
"""
from age_runtime.core import dxd, dxd_progression

ROLLED = ("CCA", "RCA", "REF", "INT", "KNO", "PRE", "POW", "STR", "FOR")
HEIGHT_WEIGHT = (
    (18, 3, -6),  # 0
    (19, 3, -5),  # 1
    (20, 4, -4),  # 2
    (22, 5, -3),  # 3
    (23, 6, -3),  # 4
    (24, 7, -2),  # 5
    (25, 8, -1),  # 6
    (26, 8, -1),  # 7
    (27, 9, 0),  # 8
    (27, 10, 0),  # 9
    (28, 10, 0),  # 10
    (29, 11, 0),  # 11
    (29, 12, 1),  # 12
    (30, 13, 1),  # 13
    (31, 14, 1),  # 14
    (31, 15, 2),  # 15
    (32, 16, 2),  # 16
    (33, 17, 2),  # 17
    (34, 18, 3),  # 18
    (34, 19, 3),  # 19
    (35, 21, 3),  # 20
    (36, 22, 3),  # 21
    (37, 24, 4),  # 22
    (38, 26, 4),  # 23
    (39, 27, 4),  # 24
    (40, 29, 5),  # 25
    (41, 32, 5),  # 26
    (42, 34, 5),  # 27
    (43, 36, 6),  # 28
    (44, 39, 6),  # 29
    (45, 42, 6),  # 30
    (46, 45, 6),  # 31
    (47, 48, 7),  # 32
    (48, 51, 7),  # 33
    (49, 55, 7),  # 34
    (50, 59, 8),  # 35
    (51, 63, 8),  # 36
    (52, 68, 8),  # 37
    (54, 72, 9),  # 38
    (55, 78, 9),  # 39
    (56, 83, 9),  # 40
    (58, 89, 9),  # 41
    (59, 96, 10),  # 42
    (60, 102, 10),  # 43
    (62, 110, 10),  # 44
    (63, 118, 11),  # 45
    (65, 126, 11),  # 46
    (66, 135, 11),  # 47
    (68, 145, 12),  # 48
    (69, 155, 12),  # 49
    (71, 166, 12),  # 50
    (73, 178, 12),  # 51
    (74, 191, 13),  # 52
    (76, 205, 13),  # 53
    (78, 220, 13),  # 54
    (80, 235, 14),  # 55
    (82, 252, 14),  # 56
    (84, 270, 14),  # 57
    (85, 290, 15),  # 58
    (87, 311, 15),  # 59
    (90, 333, 15),  # 60
    (92, 357, 15),  # 61
    (94, 382, 16),  # 62
    (96, 410, 16),  # 63
    (98, 439, 16),  # 64
    (101, 471, 17),  # 65
    (103, 505, 17),  # 66
    (105, 541, 17),  # 67
    (108, 580, 18),  # 68
    (110, 621, 18),  # 69
    (113, 666, 18),  # 70
    (115, 714, 18),  # 71
    (118, 765, 19),  # 72
    (121, 820, 19),  # 73
    (123, 879, 19),  # 74
    (126, 942, 20),  # 75
    (129, 1009, 20),  # 76
    (133, 1082, 20),  # 77
    (137, 1159, 21),  # 78
    (140, 1242, 21),  # 79
    (143, 1332, 21),  # 80
    (147, 1427, 21),  # 81
    (150, 1530, 22),  # 82
    (154, 1639, 22),  # 83
    (157, 1757, 22),  # 84
    (161, 1883, 23),  # 85
    (165, 2018, 23),  # 86
    (169, 2163, 23),  # 87
    (173, 2318, 24),  # 88
    (177, 2485, 24),  # 89
    (181, 2663, 24),  # 90
    (185, 2854, 24),  # 91
    (190, 3059, 25),  # 92
    (194, 3279, 25),  # 93
    (199, 3514, 25),  # 94
    (203, 3766, 26),  # 95
    (208, 4037, 26),  # 96
    (213, 4326, 26),  # 97
    (218, 4637, 27),  # 98
    (223, 4970, 27),  # 99
)
CRITICAL = {
    "Academic": ("INT", "KNO", "POW"),
    "Artisan": ("INT", "KNO", "POW"),
    "Bureaucrat": ("INT", "KNO", "POW"),
    "Politician": ("INT", "KNO", "POW"),
    "Cleric": ("INT", "KNO", "PRE", "POW"),
    "Entertainer": ("REF", "INT", "PRE"),
    "Knight": ("PRE", "POW", "STR", "FOR"),
    "Mariner": ("PRE", "POW", "STR", "FOR"),
    "Merchant": ("INT", "KNO", "PRE", "POW"),
    "Rabble": ("REF", "STR", "FOR"),
    "Ranger": ("PRE", "POW", "STR", "FOR"),
    "Rogue": ("CCA", "RCA", "REF", "INT"),
    "Service": ("INT", "KNO", "POW"),
    "Warrior": ("PRE", "POW", "STR", "FOR"),
    "Wizard": ("INT", "KNO", "PRE", "POW"),
    "Default": ("REF", "STR", "FOR"),
}

CURRENT_HUMAN_RULES = "human-2026-12-02"
HUMAN_RULES = ("human-2026-11-30", CURRENT_HUMAN_RULES)
CURRENT_ZED_RULES = "zed-2026-12-05"
# Core Book III: SL_1505 and SL_1509. These replace, not accumulate,
# when a character moves to another Age Group.
ZED_AGE_MODIFIERS = {
    "Infant": -15, "Toddler": -12, "Child": -9, "Youth": -6,
    "Early Teen": -3, "Teenager": -2, "Young Adult": -1, "Adult": 0,
    "Mature": 0, "Middle Age": 0, "Elder": 1, "Aged": 2, "Venerable": 3,
}

def current_trait_level(proficiencies, name):
    """Read an already resolved Trait once, even when listed as both Skill and Trait."""
    levels = []
    for kind in ("skills", "traits"):
        for key, value in (proficiencies or {}).get(kind, {}).items():
            if key.split(" > ", 1)[0].removesuffix(" X").casefold() == name.casefold():
                level = dxd_progression.level(value)
                if level > 9:
                    raise ValueError("Trait Level exceeds 9")
                levels.append(level)
    return max(levels, default=0)

def movement_gaits(stature, adj, *, mov_adjustment=0, somaform_move=0, sprint=0):
    """Current Book III ordered gait Indexes; offsets are explicit authored inputs."""
    for v in (stature, adj, mov_adjustment, somaform_move, sprint):
        dxd._int(v, "movement input")
    if not 0 <= sprint <= 9:
        raise ValueError("invalid Sprint Level")
    walk = (stature + 100) // 20
    jog = walk + 3
    numerator = 2 * (jog + 3) + adj
    run = max(jog + 1, (1 if numerator >= 0 else -1) * (abs(numerator) // 2))
    run += mov_adjustment + somaform_move + sprint
    jog = min(jog + somaform_move, run - 1)
    walk = min(walk + somaform_move, jog - 1)
    return walk, jog, run

def _derive_current_zed(rolls, body):
    """Derive current ZED from recorded rolls and independent adjustments."""
    trade = body["trade"]
    critical_trade = "Default" if trade is None else trade
    if not isinstance(critical_trade, str) or critical_trade not in CRITICAL:
        raise ValueError("unknown Affinity Trade")
    critical = CRITICAL[critical_trade]
    highest = max(rolls[k] for k in critical)
    candidates = tuple(k for k in critical if rolls[k] == highest)
    affinity = body.get("affinity")
    if affinity is None and len(candidates) == 1:
        affinity = candidates[0]
    if affinity not in candidates:
        raise ValueError("Affinity requires a choice among highest original critical Attributes")
    group = body.get("age_group")
    if not isinstance(group, str) or group not in ZED_AGE_MODIFIERS:
        raise ValueError("current ZED requires an established Age Group")
    if "zed_adjustment" in body:
        raise ValueError("legacy aggregate ZED adjustment cannot be combined with current ZED provenance")
    purchased = dxd._int(body.get("zed_purchased_increase", 0), "purchased ZED increase", 0)
    other = dxd._int(body.get("zed_other_adjustment", 0), "other ZED adjustment")
    age = ZED_AGE_MODIFIERS[group]
    provenance = {"critical_trade": critical_trade, "attribute_roll": highest,
                  "age_group": group, "age_modifier": age,
                  "purchased_increase": purchased, "other_adjustment": other}
    return affinity, highest + age + purchased + other, provenance


def derive(attributes, body, *, affinity_optional=False, property_rules="legacy", proficiencies=None):
    """Freeze a curated nine-Attribute array and explicit creation inputs.

    Stature and Build are final authored indices, not rolled here. The
    stored original rolls are distinct from adjusted values. Trade is an
    explicit adaptation used for Affinity; no setting magic is granted.
    Unversioned Fear! may omit Affinity; neutral ZED is compatibility only.
    Opt-in current ZED rules require a real Affinity and separate offsets.
    """
    if set(attributes) != set(ROLLED):
        raise ValueError("nine non-derived DXD attributes required")
    rolls = body["attribute_rolls"]
    if set(rolls) != set(ROLLED):
        raise ValueError("nine original attribute rolls required")
    for v in rolls.values():
        dxd._int(v, "original attribute roll", 1)
    for v in attributes.values():
        dxd._int(v, "attribute", None if property_rules == CURRENT_HUMAN_RULES else 1)
    stature, build = body["stature"], body["build"]
    for value in (stature, build):
        if type(value) is not int or not 0 <= value < len(HEIGHT_WEIGHT):
            raise ValueError("invalid body index")
    height = HEIGHT_WEIGHT[stature][0]
    _, weight, siz = HEIGHT_WEIGHT[build]
    zed_provenance = None
    if "zed_rules" in body:
        if body["zed_rules"] != CURRENT_ZED_RULES:
            raise ValueError("unsupported ZED rules")
        if property_rules != CURRENT_HUMAN_RULES:
            raise ValueError("current ZED requires current Human property rules")
        affinity, zed, zed_provenance = _derive_current_zed(rolls, body)
    else:
        if "zed_purchased_increase" in body or "zed_other_adjustment" in body:
            raise ValueError("separate ZED adjustments require current ZED rules")
        critical = CRITICAL[body["trade"]]
        affinity = body.get("affinity")
        if affinity is None and affinity_optional:
            zed = 7  # Neutral legacy schema placeholder; no Affinity selected.
        else:
            if affinity not in critical or rolls[affinity] != max(rolls[k] for k in critical):
                raise ValueError("Affinity must be highest original critical Attribute")
            zed = rolls[affinity]
        # Explicit source-reviewed legacy offsets. Do not reinterpret snapshots.
        if "zed_adjustment" in body:
            if affinity is None:
                raise ValueError("ZED adjustment requires actual Affinity")
            zed += dxd._int(body["zed_adjustment"], "ZED adjustment")
    # Exact signed arithmetic, truncate completed Walk and Run formulas.
    adj = dxd.attribute_dm(attributes["STR"]) + dxd.attribute_dm(attributes["REF"]) - dxd.attribute_dm(siz)
    def trunc_div(n, d):
        return (1 if n >= 0 else -1) * (abs(n) // d)
    if property_rules == CURRENT_HUMAN_RULES:
        for kind in ("skills", "traits"):
            for value in (proficiencies or {}).get(kind, {}).values():
                if dxd_progression.level(value) > 9:
                    raise ValueError("Trait Level exceeds 9")
        walk, jog, run = movement_gaits(
            stature, adj, mov_adjustment=body.get("mov_adjustment", 0),
            somaform_move=body.get("somaform_move", 0),
            sprint=current_trait_level(proficiencies, "Sprint"))
    else:
        walk = trunc_div(stature + 100 + 5 * adj, 20)
        jog = walk + 3
        run = trunc_div(2 * (jog + 3) + adj, 2)
    result = dict(attributes, MOV=run, SIZ=siz, ZED=zed)
    dxd.validate_attributes(result)
    # Preserve the historical profile admission domain for replay. Current
    # Human properties use signed final ratings, not signed creation rolls.
    if property_rules != CURRENT_HUMAN_RULES:
        for key, value in result.items():
            dxd._int(value, key, 1)
    physical = physical_properties(result, stature, body, property_rules=property_rules, proficiencies=proficiencies)
    return {"physical": physical, "attributes": result, "stature": stature, "build": build,
            "height_inches": height, "weight_pounds": weight,
            "profile": (stature + build) // 2, "walk": walk, "jog": jog,
            "run": run, "affinity": affinity, "trade": body["trade"],
            "attribute_rolls": dict(rolls),
            **({"zed_rules": CURRENT_ZED_RULES, "zed_provenance": zed_provenance}
               if zed_provenance is not None else {}),
            "physicality": max(result["STR"], siz),
            "resistance": 3 + 4 * siz // 3}

# Universal Table scalar values, indices 1 through 19.
SCALARS = (12, 15, 20, 25, 30, 40, 50, 60, 80, 100, 120, 150, 200, 250, 300, 400, 500, 600, 800)

def sleep_limit_hours(fortitude, weariness_degrees=0, stress_degrees=0):
    """DXD Book VII: Scalar(FOR minus Weariness and Stress Degrees, min Index 1) minus 5."""
    if type(fortitude) is not int or not 1 <= fortitude <= len(SCALARS):
        raise ValueError("FOR outside supported scalar range")
    if any(type(n) is not int or n < 0 for n in (weariness_degrees, stress_degrees)):
        raise ValueError("invalid Concern Degrees")
    return SCALARS[max(1, fortitude - weariness_degrees - stress_degrees) - 1] - 5

def human_sleep_limit_hours(fortitude, weariness_degrees=0, stress_degrees=0):
    """Human Book III sleep formula; signed FOR uses the ordinary DM."""
    dxd._int(fortitude, "FOR")
    for value in (weariness_degrees, stress_degrees):
        dxd._int(value, "Concern Degree", 0)
    return 16 + dxd.attribute_dm(fortitude) - weariness_degrees - stress_degrees


def human_gasp_limit_turns(fortitude):
    """Historical 2026-11-30 calculation, retained solely for replay."""
    dxd._int(fortitude, "FOR", 1)
    if fortitude > len(SCALARS):
        raise ValueError("FOR outside supported scalar range")
    return max(1, SCALARS[fortitude - 1] - 12)


def current_human_gasp_limit_turns(fortitude):
    """Scalar of FOR - 12, in whole Combat Turns; no inferred training."""
    dxd._int(fortitude, "FOR")
    decade, digit = divmod(fortitude - 12, 10)
    scalar = (10, 12, 15, 20, 25, 30, 40, 50, 60, 80)[digit]
    return max(1, scalar * 10 ** decade if decade >= 0 else scalar // 10 ** (-decade))

def current_human_sleep_limit_hours(fortitude, weariness_degrees=0, stress_degrees=0, *, infatigible=0):
    dxd._int(infatigible, "v-Infatigible Level", 0)
    if infatigible > 9:
        raise ValueError("Trait Level exceeds 9")
    scalar = (10, 12, 15, 20, 25, 30, 40, 50, 60, 80)[infatigible]
    return human_sleep_limit_hours(fortitude, weariness_degrees, stress_degrees) + scalar - 10

def manapool_index(zed, siz):
    """Native Sarna Len initial living mana; SIZ before Overweight adjustment."""
    dxd._int(zed, "ZED", 1)
    return zed + dxd.attribute_dm(siz)


def physical_properties(a, stature, body, *, property_rules="legacy", proficiencies=None):

    """Ordinary human baseline; no implicit PML, ancestry or injury modifiers."""
    dxd.validate_attributes(a)
    if property_rules != CURRENT_HUMAN_RULES:
        for key, value in a.items():
            dxd._int(value, key, 1)
    for_dm = dxd.attribute_dm(a["FOR"])
    if property_rules not in ("legacy", *HUMAN_RULES):
        raise ValueError("unsupported physical property rules")
    current_human = property_rules in HUMAN_RULES
    if property_rules == CURRENT_HUMAN_RULES:
        baseline_sleep_limit = current_human_sleep_limit_hours(
            a["FOR"], infatigible=current_trait_level(proficiencies, "v-Infatigible"))
        gasp_limit = current_human_gasp_limit_turns(a["FOR"])
    else:
        baseline_sleep_limit = (human_sleep_limit_hours if current_human else sleep_limit_hours)(a["FOR"])
        gasp_limit = human_gasp_limit_turns(a["FOR"]) if current_human else SCALARS[a["FOR"] - 1] - 10
    lift = a["SIZ"] + a["STR"] // 2 - 9
    shoulder = max(a["STR"], a["SIZ"]) - 9
    carry = min(a["STR"], shoulder) - 3
    basic = {"lift": lift, "shoulder": shoulder, "carry": carry}
    upward = max(a["STR"] - a["SIZ"] - 6, a["MOV"] - 24)
    # PML and Bodypoint adjustments are explicit setting inputs, not guessed.
    hp = max(1, 10 + sum(dxd.attribute_dm(a[k]) for k in ("REF", "POW", "PRE", "MOV")))
    pml = body.get("pml")
    if pml is not None:
        dxd._int(pml, "PML", 1)
        hp += 3 * pml
    bp_adjust = body.get("bodypoint_adjustment")
    if bp_adjust is not None:
        dxd._int(bp_adjust, "Bodypoint adjustment")
    return {"base_hitpoints": hp, "bodypoints": None if bp_adjust is None else max(1, a["SIZ"] + bp_adjust),
            "basic_burden": basic,
            "maximum_burden": {k: v + 5 + for_dm for k, v in basic.items()},
            "jump": {"upward": upward, "broad": upward + stature // 10,
                     "downward": max(a["MOV"] - 12, upward + 3)},
            "gasp_limit_turns": gasp_limit, "sleep_limit_hours": baseline_sleep_limit}


def validate_profile_bindings(cfg):
    """Validate existing curated Fear! sheets against their executable inputs.

    This is deliberately not full DXD character creation. Profiles without
    the five-stage record remain legacy authored trials, not validated sheets.
    No capability or mutable state is manufactured here.
    """
    if "character_profiles" not in cfg:
        return
    profiles = cfg["character_profiles"]
    bodies = cfg["body_profiles"]
    if not isinstance(profiles, dict) or set(profiles) != set(bodies):
        raise ValueError("character profile coverage mismatch")
    for ident, profile in profiles.items():
        if not isinstance(profile, dict) or not {
                "background", "intrinsics", "proficiencies", "properties", "utilities"
                } <= set(profile):
            raise ValueError("missing character design stage")
        intrinsic = profile["intrinsics"]
        properties = profile["properties"]
        prof = profile["proficiencies"]
        if (intrinsic["attribute_profile"] != ident or properties["body_profile"] != ident
                or properties["derived_attributes"] != "runtime"):
            raise ValueError("character definition identity mismatch")
        if intrinsic["trade"] != bodies[ident]["trade"]:
            raise ValueError("character trade/body mismatch")
        if (bodies[ident].get("zed_rules") == CURRENT_ZED_RULES
                and "age_group" in profile["background"]
                and profile["background"]["age_group"] != bodies[ident].get("age_group")):
            raise ValueError("character Age Group/body mismatch")
        if intrinsic.get("pml") != bodies[ident].get("pml"):
            raise ValueError("character PML/body mismatch")
        skills, traits = prof["skills"], prof["traits"]
        if not isinstance(skills, dict) or not isinstance(traits, dict):
            raise ValueError("invalid native proficiency map")
        for name, value in skills.items():
            if not isinstance(name, str) or not name.strip():
                raise ValueError("invalid Skill identity")
            dxd_progression.level(value)
        for name, value in traits.items():
            if not isinstance(name, str) or not name.strip():
                raise ValueError("invalid Trait identity")
            dxd_progression.level(value)
        if "skill_sources" in prof:
            sources = prof["skill_sources"]
            if (not isinstance(sources, dict) or set(sources) != set(skills)
                    or any(not isinstance(v, str) or not v.strip() for v in sources.values())):
                raise ValueError("character Skill source coverage mismatch")
        if ident == "pc" and (skills != cfg["skills"] or traits != cfg.get("traits", {})):
            raise ValueError("PC sheet and executable proficiencies differ")
        if "professional_progression" in cfg:
            progression = cfg["professional_progression"]
            qualification = dxd_progression.describe(profile, progression["careers"])
            if not qualification["qualified"] or any(
                    not prior["qualified"] for prior in qualification["prior_careers"]):
                raise ValueError("character professional qualification shortfall")
            if "skill_im" in progression:
                audit = dxd_progression.audit_skills(profile, progression["skill_im"])
                if audit["unallocated_budget"] < 0:
                    raise ValueError("character Skill-only budget exceeded")

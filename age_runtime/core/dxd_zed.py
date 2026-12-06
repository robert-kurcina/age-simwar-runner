"""Native DXD Luck and Affinity rules for explicitly current ZED profiles."""
from age_runtime.core import dxd, dxd_character, dxd_conditions

def enabled(pc):
    return pc.get("body", {}).get("zed_rules") == dxd_character.CURRENT_ZED_RULES

def test_attributes(pc, spec):
    names = [spec["attribute"], *spec.get("additional_attributes", [])]
    # Match the Interaction resolver's automatic secondary INT.
    if spec.get("interaction") and dxd.attribute_dm(pc["attributes"]["INT"]) >= 2:
        names = [spec["attribute"], "INT"]
    return names

def affinity_available(pc, spec):
    return (enabled(pc) and pc["body"].get("affinity") is not None
            and pc["body"]["affinity"] in test_attributes(pc, spec))

def validate_luck(pc, spec):
    if "luck_test" not in spec:
        return
    if (spec["luck_test"] is not True or not enabled(pc)
            or spec["attribute"] != "ZED" or spec.get("tn") != 7
            or spec.get("interaction") or spec.get("narrative")
            or "npc_attribute" in spec):
        raise ValueError("Luck requires a current PC unopposed ZED Test TN=7+")

def radiation_record(pc):
    # Preserve the existing Sarna Len magic ledger instead of charging two pools.
    return pc["magic"] if "magic" in pc else pc

def rads(pc):
    return dxd._int(radiation_record(pc).get("rads", 0), "Rads", 0)

def radiation_dm(pc, spec):
    if not enabled(pc) or not {"INT", "KNO", "PRE"}.intersection(test_attributes(pc, spec)):
        return 0
    resistance = max(1, pc["body"]["resistance"])
    return -(rads(pc) // resistance)

def commit_affinity(pc, spec):
    """Charge one completed, explicitly selected Test, including any retry."""
    if not affinity_available(pc, spec):
        raise ValueError("Test does not use the character's Affinity Attribute")
    total = rads(pc) + 1
    dxd_conditions.add(pc["concerns"], fatigue=1)
    radiation_record(pc)["rads"] = total
    return {"attribute": pc["body"]["affinity"], "dm": 1, "fatigue": 1, "rads": 1}

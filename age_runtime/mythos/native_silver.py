"""Prospective ordinary Sarna Len PC cash settlement.

Only actual mutually acknowledged completed transfers, using the existing
silver_pieces resource and custody authority. Not a price generator, NPC
wealth simulator, trade Test, or general ownership registry.
"""
import copy
import re
from age_runtime.core import dxd_hitpoints
from age_runtime.mythos import gm_facts, establishment


POLICY = "ordinary_local_silver_v1"


def enabled(rules):
    return rules.get("silver_settlement_policy") == POLICY


def validate_policy(rules):
    if (not enabled(rules) or rules.get("setting") != "Sarna Len"
            or rules.get("resolution") != "dxd"
            or not rules.get("narrative_establishment")
            or not rules.get("narrative_custody")
            or type(rules.get("resources", {}).get("silver_pieces")) is not int
            or rules["resources"]["silver_pieces"] < 0):
        raise ValueError("invalid reviewed silver settlement policy")


def settle(state, rules, request, npc_available):
    required = {"id", "fact", "npc", "kind", "silver", "pc_authorization",
                "npc_confirmation", "basis"}
    if (not enabled(rules) or not isinstance(request, dict)
            or not required <= set(request) or set(request) - required - {"object"}
            or request["kind"] not in ("receipt", "expense", "purchase")
            or ("object" in request) != (request["kind"] == "purchase")
            or not isinstance(request["id"], str)
            or not re.fullmatch(r"txn:[a-z][a-z0-9_-]{0,63}", request["id"])
            or not isinstance(request["fact"], str)
            or type(request["silver"]) is not int or request["silver"] <= 0):
        raise ValueError("invalid reviewed silver settlement")
    if (state["ending"] or state.get("pending_morale")
            or state["dxd"]["activity"]["status"] != "awake"
            or dxd_hitpoints.incapacitated(state["dxd"])):
        raise ValueError("PC cannot settle transaction")
    npc = request["npc"]
    if not establishment.present_npc(state, rules, npc, npc_available):
        raise ValueError("silver settlement requires available local counterparty")
    evidence = next((f for f in gm_facts.projection(state)
                     if f["id"] == request["fact"]
                     and f["location"] == state["location"]
                     and f["at"] == state["time"] and f["turn"] == state["turn"]
                     and {"pc", npc} <= set(f["known_by"])
                     and "superseded_by" not in f), None)
    if evidence is None:
        raise ValueError("settlement requires current mutually known payment fact")
    ledger = state.get("silver_transactions", [])
    if any(e["id"] == request["id"] or e["fact"] == request["fact"] for e in ledger):
        raise ValueError("silver settlement already recorded")
    auth = establishment.text(request["pc_authorization"], 240)
    consent = establishment.text(request["npc_confirmation"], 240)
    basis = establishment.text(request["basis"], 240)
    before = state["resources"]["silver_pieces"]
    change = request["silver"] if request["kind"] == "receipt" else -request["silver"]
    if before + change < 0:
        raise ValueError("insufficient Silver Pieces")
    receipt = {"id": request["id"], "fact": request["fact"], "npc": npc,
               "kind": request["kind"], "silver": request["silver"], "change": change,
               "before": before, "after": before + change, "at": state["time"],
               "turn": state["turn"], "location": state["location"],
               "pc_authorization": auth, "npc_confirmation": consent, "basis": basis}
    if request["kind"] == "purchase":
        oid = request["object"]
        entity = establishment.local_entities(state).get(oid) if isinstance(oid, str) else None
        if (not entity or entity["kind"] != "object" or entity.get("custodian") != npc
                or entity.get("lifecycle", "intact") != "intact"
                or oid in rules.get("native_items", {})
                or any(e.get("object") == oid for e in ledger)):
            raise ValueError("purchase requires reviewed ordinary seller-held object not previously purchased")
        # Seller title and authority are semantic facts attested by GM;
        # custody alone never proves title. Purchase includes both title
        # conveyance and physical delivery, not a loan or pledge.
        establishment.transfer(state, rules, [{
            "id": oid, "from": npc, "to": "pc", "pc_authorization": auth,
            "npc_consent": consent, "basis": basis}], npc_available)
        receipt.update(object=oid, title_transferred_to="pc",
                       custody_transfer=state["custody_transfers"][-1]["transfer_id"])
    state["resources"]["silver_pieces"] = before + change
    state.setdefault("silver_transactions", []).append(receipt)


def projection(state):
    """Recent actual settlements; one authoritative current purse."""
    return [{k: copy.deepcopy(v) for k, v in e.items()
             if k not in ("basis", "pc_authorization", "npc_confirmation")}
            for e in state.get("silver_transactions", [])[-6:]]

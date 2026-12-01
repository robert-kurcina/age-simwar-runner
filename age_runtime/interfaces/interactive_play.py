"""Interactive local terminal interface over the existing private session API."""
import json
from pathlib import Path
from age_runtime.core.private_play import inventory, perspectives, available_presets, select, switch_perspective, start, verify, read, briefing, update
from age_runtime.core.player_requests import packet, confirm
from age_runtime.interfaces.local_model import propose, propose_referee, resolve_matrix_local
from age_runtime.core.runner import save, digest


def choose(items, label, ask, emit):
    if not items:
        raise ValueError("no available " + label)
    for i, item in enumerate(items, 1):
        emit(f"{i}. {item['label']}")
    while True:
        value = ask(label + " (number, or q): ").strip()
        if value.lower() == "q":
            return None
        if value.isdecimal() and 1 <= int(value) <= len(items):
            return items[int(value) - 1]["id"]
        emit("Invalid selection.")


def render(session, emit):
    info = briefing(session)
    emit(f"\n{info['scenario']} | {info['perspective']} | {info['date']} | Turn {info['turn']}")
    emit(info["calibration"])
    emit("Configuration: " + info["preset"]["label"])
    if info["turn"] == 0:
        for item in info["context"]:
            emit(item["summary"])
    for key, report in info["reports"].items():
        value = report.get("value", "unknown")
        age = f"; age {report['age_minutes']} min" if "age_minutes" in report else ""
        emit(f"{key}: {value} ({report['status']}{age})")
    for obj in info["objectives"].values():
        emit(obj["description"] + ": " + json.dumps(obj["observed_result"]))
    matrix = "matrix" in info
    if matrix:
        emit(f"Remaining turns: {info['matrix']['remaining_turns']}")
        for key, change in info["matrix"]["reported_changes"].items():
            emit(f"Observed change: {key}: {change['before']} -> {change['value']}")
        for kind in ("reserve_accounts", "stock_accounts"):
            for account, record in info.get(kind, {}).items():
                emit(f"{account}: opening balance {record.get('available', record.get('balance'))}; "
                     f"pending expenditure {record.get('pending_gross_allocations', record.get('pending_gross_debits'))}")
        if info["complete"]:
            for objective, outcome in info["objective_outcomes"].items():
                emit(f"Final objective {objective}: {json.dumps(outcome)}")
            evidence = info["campaign_evidence"]
            emit("Campaign debrief — opening to final observed position")
            for key, change in evidence["observed_campaign_changes"].items():
                emit(f"{key}: {change['opening']} -> {change['final']} ({change['delta']:+d})")
            emit("Own order fulfillment: " + json.dumps(evidence["fulfillment_counts"]))
            for row in evidence["own_reviewed_orders"]:
                emit(f"Quarter {row['turn'] + 1}: {row.get('intent', row['action'])} — {row['fulfillment']}")
            emit("Own accounted contributions: " + json.dumps(evidence["own_accounted_contributions"]))
            emit("Resource accounting: " + json.dumps(evidence["resource_accounting"]))
            emit("Uncertain final reports: " + json.dumps(evidence["uncertain_final_reports"]))
            emit(evidence["basis"])
    if matrix:
        for message in info.get("communications", [])[-8:]:
            emit(f"Communication {message['id']} | {message['speaker']} → "
                 + ", ".join(message["recipients"]) + ": " + message["claim"])
        for detail in info.get("matrix", {}).get("recent_developments", []):
            if "description" in detail:
                emit(f"Development: {detail['description']} ({detail.get('status', 'reported')})")
    for request in info["own_requests"]:
        if matrix and request.get("turn", -1) < info["turn"] - 1 and request.get("status") != "validated_request":
            continue
        emit(f"Request {request['action']}: {request['status']} / {request.get('fulfillment', 'pending')}")
    return info


def run(path, manifest=None, owners=None, model=None,
        base="http://127.0.0.1:1234/v1", ask=input, emit=print, infer=propose,
        referee_infer=propose_referee, matrix_resolve=resolve_matrix_local):
    """A trusted single-writer local session. Each confirmed change is saved."""
    path = Path(path)
    try:
        if path.exists():
            if manifest is not None or owners is not None:
                raise ValueError("resume uses pinned session; omit inventory and owners")
            session = verify(read(path))
        else:
            if manifest is None or owners is None:
                raise ValueError("new session requires inventory and owners")
            catalog = inventory(manifest)
            items = []
            for group in catalog["groups"]:
                emit(f"{group.get('title', group['id'])}: {group['status']}")
                for entry in group["scenarios"]:
                    if (group["status"] == "supported-pilot" and
                            entry["status"] in {"verified-illustrative-pilot", "reviewed-illustrative"}):
                        items.append({"id": entry["id"], "label": entry["title"]})
            selected = choose(items, "Scenario", ask, emit)
            if selected is None:
                return
            actor = choose(perspectives(manifest, selected, owners), "Perspective", ask, emit)
            if actor is None:
                return
            choices = available_presets(manifest, selected, owners)
            preset = choose(choices, "Configuration", ask, emit) if len(choices) > 1 else "standard"
            if preset is None:
                return
            _, _, _, _, compiled = select(manifest, selected, owners)
            shared = bool(compiled["scenario"].get("civic_agreement"))
            if shared:
                emit("Shared local session: each human participant confirms their own requests; referee controls handoff.")
                if ask("Start shared session? [y/N] ").strip().lower() != "y":
                    return
            session = start(manifest, selected, actor, owners, preset, shared)
            if path.exists():
                raise ValueError("session path already exists")
            save(path, session)
        while True:
            info = render(session, emit)
            if info["complete"]:
                emit("Scenario complete. Session saved.")
                return
            matrix = "matrix" in info
            actions = info["available_requests"]
            scenario = session["header"]["compiled"]["scenario"]
            can_message = matrix and scenario.get("material_communications", False)
            for action, item in actions.items():
                emit(f"{action}: {item['description']}")
            emit("Commands: action ID | next | quit" + (" | recall <turn>" if matrix else "")
                 + ((" | free-form orders" if matrix else " | say <request> | narrative") if model else "")
                 + (" | message <faction ID> <text>" if can_message else "")
                 + (" | switch" if info["shared"] else ""))
            command = ask("> ").strip()
            if command == "quit":
                return
            before = digest(session)
            try:
                if matrix and command.startswith("recall "):
                    from age_runtime.core.inference_context import orders_at_turn
                    for row in orders_at_turn(info, int(command[7:].strip())):
                        emit(json.dumps(row, ensure_ascii=False))
                    continue
                if not matrix and command == "narrative" and model:
                    from age_runtime.interfaces.narrative import narrate
                    comment = narrate(session, model, base)
                    emit("Unverified model commentary:")
                    emit(comment["summary"])
                    continue
                if command == "switch" and info["shared"]:
                    actors = session["header"]["compiled"]["scenario"]["actors"]
                    selected = choose([{"id": a, "label": p["label"]} for a, p in actors.items()], "Participant", ask, emit)
                    if selected is None:
                        continue
                    candidate = switch_perspective(session, selected)
                elif can_message and command.startswith("message "):
                    from age_runtime.core.private_play import communicate
                    actor = session["header"]["actor"]
                    parts = command.split(maxsplit=2)
                    if len(parts) != 3 or parts[1] == actor or parts[1] not in scenario["actors"]:
                        raise ValueError("choose another faction: " + ", ".join(
                            a for a in scenario["actors"] if a != actor))
                    recipient, claim = parts[1:]
                    cid = "player-message-" + before[:24]
                    candidate = communicate(session, actor, before,
                        {"id": cid, "recipients": [recipient], "claim": claim})
                    if ask(f"Send to {recipient}: {claim}? [y/N] ").strip().lower() != "y":
                        continue
                elif command == "next":
                    candidate = matrix_resolve(session, model, base) if matrix else update(session, turns=1)
                elif command in actions:
                    if ask(f"Confirm {command}? [y/N] ").strip().lower() != "y":
                        continue
                    candidate = update(session, request=command)
                elif matrix and model:
                    from age_runtime.core.referee_exchange import confirm as confirm_ruling
                    instruction = command[4:].strip() if command.startswith("say ") else command
                    result = referee_infer(session, instruction, model, base)
                    reviewed = result["review"]
                    emit(reviewed["assessment"])
                    for risk in reviewed["risks"]:
                        emit("Risk: " + risk)
                    if reviewed["status"] != "requires_confirmation":
                        emit("No orders committed. Clarify the intention or retrieve earlier evidence.")
                        continue
                    for order in reviewed["orders"]:
                        if isinstance(order, str):
                            emit(f"Proposed: {order} — {actions[order]['description']}")
                        else:
                            spec = order["intervention"]
                            emit("Proposed: " + spec["intent"] + " | " + spec["rationale"])
                            emit("Funding: " + json.dumps(spec["funding"]) +
                                 "; intended effects: " + json.dumps(spec["effects"]) +
                                 "; prerequisites: " + json.dumps(spec["requirements"]))
                    for account, cost in reviewed["costs"].items():
                        emit(f"{account}: additional {cost['additional_pending']}; "
                             f"total pending {cost['total_pending']}; opening {cost['opening_balance']}"
                             + ("; OVERALLOCATED" if cost["overallocated"] else ""))
                    if ask("Confirm reviewed orders? [y/N] ").strip().lower() != "y":
                        continue
                    candidate = confirm_ruling(session, result["exchange"], result["response"],
                                               reviewed["approval_digest"])
                elif command.startswith("say ") and model:
                    instruction = command[4:].strip()
                    result = infer(session, instruction, model, base)
                    action = result["proposal"]["action"]
                    if action is None:
                        emit("No clear supported action. Choose an action ID manually.")
                        continue
                    emit(f"Proposed: {action} — {actions[action]['description']}")
                    if ask("Confirm proposal? [y/N] ").strip().lower() != "y":
                        continue
                    candidate = confirm(session, packet(session, instruction), result["response"], action)
                else:
                    emit("Unknown command. Choose a listed action or next.")
                    continue
            except (ValueError, KeyError, TypeError, OSError) as exc:
                emit(f"Request not applied: {exc}. Manual actions remain available.")
                continue
            if digest(verify(read(path))) != before:
                raise ValueError("session changed on disk; reopen before continuing")
            save(path, candidate)
            session = candidate
    except (EOFError, KeyboardInterrupt):
        emit("\nExited. Previously confirmed changes remain saved.")

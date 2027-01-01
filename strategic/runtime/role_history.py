"""Private durable journal for the approved V4 state-only decision cycle.

One trusted host serializes checkpoint and SQLite operations. Workers receive
only the prompt, never this database, delivery handle, or raw checkpoint.
A validated reply is not authority: native reviewed round/advance APIs still
decide admission. Interrupted delivery is uncertain, not implicit restraint.
"""
from contextlib import closing, contextmanager
from copy import deepcopy
import json
import os
from pathlib import Path
import sqlite3

from strategic.runtime import (
    runner, faction_deliberation as fd, strategic_interaction as gm,
    strategic_cycle as cycle, strategic_settlement as settlement, pilot_support as support,
)
from strategic.runtime.communications import text_field
from strategic.runtime import ferry_process, ferry_undertakings, faction_dynamics as afd, role_doctrine as doctrine
from strategic.runtime import strategic_occurrence as occurrence, simulation_first as sf, exact_transactions as tx
from strategic.runtime.observations import observe
from age_runtime.interfaces.model_transport import InvalidModelContent


def _encode(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False)


def _decode(value):
    return json.loads(value)


def _create_private(path):
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)


class RoleHistory:
    """Host-only, one scenario/source/session/checkpoint and player identity."""

    def __init__(self, scenario, checkpoint, database, *, source_revision,
                 session_id, player_actor, pilot_support=False, faction_dynamics=False,
                 high_volatility=False, ruthless_npcs=False, nonterminal_refusal=False,
                 compact_context=False, simulation_first=False, exact_transactions=False):
        if type(pilot_support) is not bool:
            raise ValueError("explicit pilot support flag required")
        if type(faction_dynamics) is not bool or (faction_dynamics and not pilot_support):
            raise ValueError("AFD requires journaled pilot support")
        if faction_dynamics:
            afd.require_configuration(scenario, player_actor)
        treatment = doctrine.identity(high_volatility, ruthless_npcs)
        if (high_volatility or ruthless_npcs) and (
                not pilot_support or scenario.get("ferry_process", {}).get("arm") != "H5-E"):
            raise ValueError("extreme role doctrine requires journaled H5-E")
        if ruthless_npcs and not faction_dynamics:
            raise ValueError("ruthless NPC doctrine requires AFD.1")
        if type(nonterminal_refusal) is not bool or (nonterminal_refusal and
                (not pilot_support or not ferry_process.enabled(scenario))):
            raise ValueError("NR.1 requires explicit journaled H5 configuration")
        if type(compact_context) is not bool or (compact_context and not pilot_support):
            raise ValueError("CP.2b requires journaled pilot support")
        if type(simulation_first) is not bool or (simulation_first and
                (not pilot_support or not faction_dynamics or not nonterminal_refusal)):
            raise ValueError("Treatment C requires journaled AFD.2/TP.3a and NR.1")
        if simulation_first:
            sf.require_configuration(scenario, player_actor)
        if type(exact_transactions) is not bool or (exact_transactions and
                (not pilot_support or not ferry_undertakings.enabled(scenario) or not nonterminal_refusal)):
            raise ValueError("TP.1e.2 requires journaled native undertakings and NR.1")
        self.exact_transactions = exact_transactions
        self.simulation_first = simulation_first
        self.compact_context = compact_context
        self.nonterminal_refusal = nonterminal_refusal
        self.high_volatility = high_volatility
        self.ruthless_npcs = ruthless_npcs
        self.faction_dynamics = faction_dynamics
        self.pilot_support = pilot_support
        self.scenario = deepcopy(scenario)
        self.checkpoint = Path(checkpoint).resolve()
        self.database = Path(database).resolve()
        if self.checkpoint == self.database or (
                self.checkpoint.exists() and self.database.exists()
                and self.checkpoint.samefile(self.database)):
            raise ValueError("distinct private checkpoint and journal paths required")
        if player_actor not in self.scenario.get("actors", {}):
            raise ValueError("unknown player faction")
        self.identity = {
            "scenario": runner.digest(self.scenario),
            "source_revision": text_field(source_revision, 120),
            "session": text_field(session_id, 128),
            "checkpoint": str(self.checkpoint), "player": player_actor,
            "temporal_intent_policy": fd.TEMPORAL_INTENT_POLICY,
        }
        if pilot_support:
            self.identity["pilot_support"] = "CP.2a"
        if compact_context:
            self.identity["context_policy"] = gm.COMPACT_POLICY
        if faction_dynamics:
            self.identity["faction_dynamics"] = afd.identity()
        if high_volatility or ruthless_npcs:
            self.identity["role_doctrine"] = treatment
        if nonterminal_refusal:
            self.identity["refusal_policy"] = cycle.REFUSAL_POLICY
        if ferry_process.occurrence_enabled(scenario):
            if not pilot_support:
                raise ValueError("IC.1 requires journaled pilot support")
            self.identity["occurrence_policy"] = ferry_process.OCCURRENCE_POLICY
        if exact_transactions:
            self.identity["exact_transactions"] = tx.POLICY
        if simulation_first:
            self.identity["simulation_first"] = sf.identity()
        if ferry_undertakings.enabled(scenario):
            if not pilot_support or not faction_dynamics or not nonterminal_refusal:
                raise ValueError("AFD.2/TP.3a requires journaled AFD.1 and NR.1")
            self.identity["undertaking_policy"] = ferry_undertakings.POLICY

    @contextmanager
    def _tx(self):
        with closing(sqlite3.connect(self.database.as_uri() + "?mode=rw", uri=True)) as db:
            db.row_factory = sqlite3.Row
            with db:
                db.execute("BEGIN IMMEDIATE")
                yield db

    def _state(self, path=None):
        state = _decode((path or self.checkpoint).read_text(encoding="utf-8"))
        runner.verify_checkpoint(self.scenario, state)
        return state

    def create(self):
        state = self._state()
        fd._check(self.scenario, state)
        _create_private(self.database)
        try:
            with self._tx() as db:
                db.execute("CREATE TABLE binding (identity TEXT NOT NULL, revision TEXT NOT NULL, pending TEXT)")
                db.execute("INSERT INTO binding VALUES (?,?,NULL)",
                           (_encode(self.identity), runner.digest(state)))
                db.execute("""CREATE TABLE rounds (seq INTEGER PRIMARY KEY,
                    id TEXT UNIQUE NOT NULL, window TEXT NOT NULL, revision TEXT NOT NULL,
                    minute INTEGER NOT NULL, status TEXT NOT NULL, release TEXT, row TEXT, receipt TEXT)""")
                db.execute("""CREATE TABLE exchanges (seq INTEGER PRIMARY KEY,
                    id TEXT UNIQUE NOT NULL, round_id TEXT NOT NULL, phase TEXT NOT NULL,
                    role TEXT NOT NULL, actor TEXT NOT NULL, packet TEXT NOT NULL,
                    prompt TEXT NOT NULL, digest TEXT NOT NULL, status TEXT NOT NULL,
                    raw_response TEXT, normalized TEXT,
                    UNIQUE(round_id,phase,actor))""")
                db.execute("""CREATE TABLE transitions (seq INTEGER PRIMARY KEY,
                    kind TEXT NOT NULL, receipt TEXT NOT NULL)""")
                db.execute("""CREATE TABLE advisory_events (round_id TEXT NOT NULL,
                    kind TEXT NOT NULL, record TEXT NOT NULL, PRIMARY KEY(round_id,kind))""")
        except BaseException:
            self.database.unlink(missing_ok=True)
            raise

    def _current(self, db, *, recover=False):
        binding = db.execute("SELECT * FROM binding").fetchone()
        if _decode(binding["identity"]) != self.identity:
            raise ValueError("journal identity/source mismatch")
        state = self._state()
        if not recover and (binding["pending"] is not None
                            or runner.digest(state) != binding["revision"]):
            raise ValueError("native transition requires reconciliation")
        return state, binding

    def _round(self, db, round_id, state):
        row = db.execute("SELECT * FROM rounds WHERE id=?", (round_id,)).fetchone()
        if not row or row["status"] != "open" or row["revision"] != runner.digest(state):
            raise ValueError("unknown, settled or stale decision round")
        return row

    def _role(self, actor):
        if actor == "":
            return "referee"
        if actor not in self.scenario["actors"]:
            raise ValueError("unknown faction")
        return "player" if actor == self.identity["player"] else "faction"

    def _prepare(self, db, round_id, phase, actor, packet, prompt):
        exchange = runner.digest([self.identity, round_id, phase, actor])
        digest = runner.digest(prompt)
        role = self._role(actor)
        existing = db.execute("SELECT * FROM exchanges WHERE id=?", (exchange,)).fetchone()
        if existing:
            if (existing["packet"] != _encode(packet) or existing["prompt"] != prompt
                    or existing["digest"] != digest or existing["role"] != role):
                raise ValueError("changed prepared exchange")
        else:
            db.execute("""INSERT INTO exchanges(id,round_id,phase,role,actor,packet,prompt,digest,status)
                VALUES (?,?,?,?,?,?,?,?,'prepared')""",
                       (exchange, round_id, phase, role, actor, _encode(packet), prompt, digest))
        return {"id": exchange, "role": role, "actor": actor or None,
                "prompt": prompt, "digest": digest}

    def prepare_occurrence(self, round_id):
        """One independent referee call before any actual actor decisions."""
        round_id = text_field(round_id, 128)
        with self._tx() as db:
            state, _ = self._current(db)
            packet = occurrence.packet(self.scenario, state)
            rows = db.execute("SELECT * FROM rounds WHERE minute=?", (state["minute"],)).fetchall()
            if rows:
                if len(rows) != 1 or rows[0]["id"] != round_id or rows[0]["status"] != "open" or _decode(rows[0]["window"]) != packet:
                    raise ValueError("independent occurrence requires the first fresh boundary exchange")
            else:
                db.execute("""INSERT INTO rounds(id,window,revision,minute,status)
                    VALUES (?,?,?,?,'open')""",
                    (round_id, _encode(packet), packet["revision"], state["minute"]))
            return self._prepare(db, round_id, "occurrence", "", packet,
                                 occurrence.prompt(packet, high_volatility=self.high_volatility))

    def stage_occurrence(self, round_id, confirmation_id):
        with self._tx() as db:
            state, _ = self._current(db)
            row = self._round(db, round_id, state)
            current = _decode(row["window"])
            response = self._accepted(db, round_id, "occurrence", [""])[""]
            event = {"kind": "occurrence", "packet": current, "response": response,
                     "confirmation_id": confirmation_id}
            candidate, receipt, _, _ = cycle._resolve_round(self.scenario, state, event)
            return self._stage(db, state, candidate, "round", receipt, round_id=round_id, row=event)

    def open_round(self, round_id, actors):
        round_id = text_field(round_id, 128)
        with self._tx() as db:
            state, _ = self._current(db)
            if ferry_process.occurrence_enabled(self.scenario) and state["turn"]:
                if (not ferry_process.occurrence_record(state) or not db.execute(
                        "SELECT 1 FROM rounds WHERE minute=? AND status='occurrence'",
                        (state["minute"],)).fetchone()):
                    raise ValueError("settle reviewed independent occurrence before actor decisions")
            window = fd.open_window(self.scenario, state, actors, exact_transactions=self.exact_transactions)
            old = db.execute("SELECT * FROM rounds WHERE id=?", (round_id,)).fetchone()
            if old:
                self._round(db, round_id, state)
                if _decode(old["window"]) != window:
                    raise ValueError("changed decision window")
            else:
                if db.execute("SELECT 1 FROM rounds WHERE status='open'").fetchone():
                    raise ValueError("settle existing decision round first")
                db.execute("""INSERT INTO rounds(id,window,revision,minute,status)
                    VALUES (?,?,?,?,'open')""",
                           (round_id, _encode(window), window["revision"], state["minute"]))
            return {a: self._prepare_choice(db, round_id, state, a, packet)
                    for a, packet in window["packets"].items()
                    if not self.pilot_support or a != self.identity["player"]}

    def _deferred_objective(self, db, actor):
        """Latest explicit own update from a settled round, never a rival or open reply.

        Legacy/absent fields and scripted choices without an update do not
        erase an objective. Explicit null does. A record is not authority.
        """
        rows = db.execute("""SELECT e.normalized, r.minute FROM exchanges e
            JOIN rounds r ON r.id=e.round_id
            WHERE e.actor=? AND e.phase='choice' AND e.status='accepted'
            AND r.status IN ('admitted','declined') ORDER BY e.seq DESC""", (actor,))
        for row in rows:
            choice = _decode(row["normalized"])
            if "deferred_intent" in choice:
                if choice["deferred_intent"] is None:
                    return None
                return {"kind": "own_deferred_objective", "minute": row["minute"],
                        "consider_at_minute": row["minute"] + self.scenario["turn_minutes"],
                        "objective": choice["deferred_intent"],
                        "basis": "Your own independently submitted, nonexecuting objective; no consent, fulfillment or new authority."}
        return None

    def _choice_prompt(self, db, state, actor, packet):
        prompt = fd.actor_prompt(packet)
        if self.nonterminal_refusal:
            prompt = cycle.refusal_choice_prompt(packet, prompt)
        deferred = self._deferred_objective(db, actor)
        # Same marker as existing scoped recall, but always include the exact
        # bounded latest deferred objective, even if ordinary recall is full.
        records = support.actor_recall(self.scenario, state, actor, packet["observation"]) if self.pilot_support else []
        return support.augment(prompt, ([deferred] if deferred else []) + records)

    def _prepare_choice(self, db, round_id, state, actor, packet):
        prompt = self._choice_prompt(db, state, actor, packet)
        if self.faction_dynamics and actor != self.identity["player"]:
            assessment = afd.assess(self.scenario, state, actor, player=self.identity["player"])
            prompt = afd.augment_choice(prompt, assessment, ruthless=self.ruthless_npcs)
            # Record separately from the native packet; it is private policy
            # advice, not world truth or another faction's authorization.
            self._advisory(db, round_id, "afd:" + actor, {
                "assessment": assessment, "packet_id": packet["packet_id"],
                "prompt_digest": runner.digest(prompt)})
        return self._prepare(db, round_id, "choice", actor, packet, prompt)

    def _actor_prompt(self, state, actor, packet, prompt):
        if not self.pilot_support:
            return prompt
        return support.augment(prompt, support.actor_recall(
            self.scenario, state, actor, packet["observation"]))

    def _player_packet(self, db, round_id, state):
        row = self._round(db, round_id, state)
        actor = self.identity["player"]
        packet = _decode(row["window"])["packets"].get(actor)
        if not self.pilot_support or packet is None:
            raise ValueError("player staff exchange unavailable")
        return actor, packet

    def prepare_staff(self, round_id):
        with self._tx() as db:
            state, _ = self._current(db)
            actor, packet = self._player_packet(db, round_id, state)
            # Staff already receives the full scoped observation. Do not duplicate recall.
            prompt = support.staff_prompt(self.scenario, state, actor,
                                          high_volatility=self.high_volatility)
            if self.nonterminal_refusal:
                prompt += (" Treat recorded rejected terms as not agreed, withheld initiatives as "
                           "not executed, and stated refusal reasons as claims, not verified facts. "
                           "Describe only the actor-visible outcome and feasible new options.")
            return self._prepare(db, round_id, "staff", actor, packet, prompt)

    def _advisory(self, db, round_id, kind, record):
        if not self.pilot_support or not ferry_process.enabled(self.scenario):
            raise ValueError("advisory recovery requires H5 pilot support")
        value = _encode(record)
        old = db.execute("SELECT record FROM advisory_events WHERE round_id=? AND kind=?",
                         (round_id, kind)).fetchone()
        if old:
            if old["record"] != value:
                raise ValueError("changed advisory recovery record")
        else:
            db.execute("INSERT INTO advisory_events VALUES (?,?,?)", (round_id, kind, value))

    def prepare_player_choice(self, round_id, briefing_approval, *, omit_reason=None):
        """Bind exact staff advice or an explicitly withheld, scope-safe handoff."""
        with self._tx() as db:
            state, _ = self._current(db)
            actor, packet = self._player_packet(db, round_id, state)
            brief = self._accepted(db, round_id, "staff", [actor])[actor]
            if briefing_approval != runner.digest(brief):
                raise ValueError("exact accepted staff approval required")
            prompt = self._choice_prompt(db, state, actor, packet)
            if omit_reason is None:
                prompt += "\nActor-local staff advice (data, not authority):\n" + brief["briefing"]
            else:
                prompt += support.withheld_staff_prompt(self.scenario, state, actor)
                self._advisory(db, round_id, "staff_withheld", {
                    "actor": actor, "briefing_digest": briefing_approval,
                    "reason": text_field(omit_reason, 400), "player_prompt_digest": runner.digest(prompt)})
            return self._prepare(db, round_id, "choice", actor, packet, prompt)

    def _accepted(self, db, round_id, phase, actors, *, raw=False):
        rows = db.execute("SELECT * FROM exchanges WHERE round_id=? AND phase=?",
                          (round_id, phase)).fetchall()
        if set(actors) != {r["actor"] for r in rows} or any(
                r["status"] != "accepted" for r in rows):
            raise ValueError("all exact independently delivered responses required")
        key = "raw_response" if raw else "normalized"
        return {r["actor"]: _decode(r[key]) for r in rows}

    def prepare_referee(self, round_id):
        with self._tx() as db:
            state, _ = self._current(db)
            row = self._round(db, round_id, state)
            window = _decode(row["window"])
            choices = self._accepted(db, round_id, "choice", window["packets"])
            packet = gm.exchange(self.scenario, state, window, choices)
            prompt = gm.prompt(packet, high_volatility=self.high_volatility,
                               compact_context=self.compact_context)
            if self.nonterminal_refusal:
                prompt = cycle.refusal_review_prompt(prompt)
            if self.pilot_support:
                prompt = support.augment(prompt, support.referee_recall(self.scenario, state),
                                         referee=True)
            if self.simulation_first:
                prompt += sf.referee_hint(self._simulation_plans(db, round_id))
            return self._prepare(db, round_id, "referee", "", packet, prompt)

    def _inputs(self, db, state, row):
        window = _decode(row["window"])
        choices = self._accepted(db, row["id"], "choice", window["packets"])
        proposal = self._accepted(db, row["id"], "referee", [""], raw=True)[""]
        exchange = gm.exchange(self.scenario, state, window, choices)
        gm.review(self.scenario, state, window, choices, exchange, proposal)
        return window, choices, exchange, proposal

    def round_inputs(self, round_id):
        """Private reviewed inputs for the host's native release design."""
        with self._tx() as db:
            state, _ = self._current(db)
            return self._inputs(db, state, self._round(db, round_id, state))

    def preflight_exact_batch(self, round_id):
        """Read-only exact batch proposal derived from actual journaled choices and review."""
        if not self.exact_transactions:
            raise ValueError("exact transactions not enabled")
        with self._tx() as db:
            state, _ = self._current(db)
            inputs = self._inputs(db, state, self._round(db, round_id, state))
            release = tx.prepare(self.scenario, state, *inputs)
            return None if release is None else {
                "release": release,
                "receipt": tx.review(self.scenario, state, *inputs, release, release["release_id"], {})}

    def stage_exact_batch(self, round_id, release_id, confirmation_id):
        """Explicit referee-approved batch; no generated model reply or duplicate speech."""
        if not self.exact_transactions:
            raise ValueError("exact transactions not enabled")
        with self._tx() as db:
            state, _ = self._current(db)
            record = self._round(db, round_id, state)
            if record["release"] is not None or db.execute(
                    "SELECT 1 FROM exchanges WHERE round_id=? AND phase IN ('draft','authorization')",
                    (round_id,)).fetchone():
                raise ValueError("existing release/delivery requires normal resolution")
            window, choices, exchange, proposal = self._inputs(db, state, record)
            release = tx.prepare(self.scenario, state, window, choices, exchange, proposal)
            if release is None or release["release_id"] != release_id:
                raise ValueError("stale or unapproved exact batch")
            row = {"kind": "exact_batch", "window": window, "choices": choices, "exchange": exchange,
                   "proposal": proposal, "release": release, "approve": release_id,
                   "responses": {}, "confirmation_id": confirmation_id}
            candidate, receipt, _, _ = cycle._resolve_round(self.scenario, state, row)
            db.execute("UPDATE rounds SET release=? WHERE id=?", (
                _encode({"kind": "exact_batch", "release": release, "approve": release_id}), round_id))
            native = self._stage(db, state, candidate, "round", receipt, round_id=round_id, row=row)
            return {"row": row, "receipt": native}

    def prepare_draft(self, round_id):
        if not self.pilot_support:
            raise ValueError("pilot draft exchange unavailable")
        with self._tx() as db:
            state, _ = self._current(db)
            inputs = self._inputs(db, state, self._round(db, round_id, state))
            window, choices, exchange, proposal = inputs
            review = gm.review(self.scenario, state, window, choices, exchange, proposal)
            packet = {"exchange": exchange, "review": review}
            prompt = support.draft_prompt(exchange, review, high_volatility=self.high_volatility,
                                          compact_context=self.compact_context)
            if self.nonterminal_refusal:
                prompt = cycle.refusal_review_prompt(prompt)
            prompt = support.augment(prompt, support.referee_recall(self.scenario, state), referee=True)
            if self.simulation_first:
                prompt += sf.referee_hint(self._simulation_plans(db, round_id))
            return self._prepare(db, round_id, "draft", "", packet, prompt)

    def preflight_draft(self, round_id):
        """Host-only exact accepted-draft preview before release or consent.

        Reconstruct from the current journal and native validators. The raw
        accepted model reply is not mutated, and no operator approval is
        implied. An edited release still needs explicit recorded intervention.
        """
        if not self.pilot_support:
            raise ValueError("pilot draft exchange unavailable")
        with self._tx() as db:
            state, _ = self._current(db)
            row = self._round(db, round_id, state)
            inputs = self._inputs(db, state, row)
            draft = self._accepted(db, round_id, "draft", [""])[""]
            return support.preflight_release(self.scenario, state, *inputs, draft)

    def _authorization(self, state, inputs, kind, release, approve):
        args = (self.scenario, state, *inputs, release, approve)
        if kind == "unilateral":
            return cycle.authorization_packets(*args), cycle.authorization_prompt
        if kind == "settlement":
            return settlement.consent_packets(*args), settlement.consent_prompt
        raise ValueError("invalid release kind")

    def prepare_authorizations(self, round_id, kind, release, approve, *, intervention_reason=None,
                               recover_speech_only=False):
        """The trusted referee explicitly approves an existing native release."""
        with self._tx() as db:
            state, _ = self._current(db)
            row = self._round(db, round_id, state)
            inputs = self._inputs(db, state, row)
            packets, prompt = self._authorization(state, inputs, kind, release, approve)
            release_info = {"kind": kind, "release": release, "approve": approve}
            if recover_speech_only:
                failed = db.execute("SELECT * FROM exchanges WHERE round_id=? AND phase='draft' AND actor=''",
                                    (round_id,)).fetchone()
                event = db.execute("SELECT record FROM advisory_events WHERE round_id=? AND kind='draft_invalid_content'",
                                   (round_id,)).fetchone()
                if (not failed or failed["status"] != "invalid_response" or not event
                        or _decode(event["record"])["exchange_id"] != failed["id"]
                        or _decode(event["record"])["prompt_digest"] != failed["digest"]
                        or kind != "unilateral" or packets or
                        not any(c["messages"] for c in inputs[1].values())
                        or release != cycle.prepare(self.scenario, state, *inputs, {})):
                    raise ValueError("speech-only recovery requires a confirmed malformed draft and actual submitted speech without actions")
                release_info["intervention_reason"] = text_field(intervention_reason, 400)
                self._advisory(db, round_id, "draft_speech_only", {
                    "exchange_id": failed["id"], "release_id": approve,
                    "reason": release_info["intervention_reason"]})
            elif self.pilot_support:
                draft = self._accepted(db, round_id, "draft", [""])[""]
                if intervention_reason is not None:
                    release_info["intervention_reason"] = text_field(intervention_reason, 400)
                else:
                    args = (self.scenario, state, *inputs)
                    expected = support.preflight_release(*args, draft)
                    if draft["kind"] != kind or expected != release:
                        raise ValueError("changed draft requires recorded referee intervention")
            elif intervention_reason is not None:
                raise ValueError("draft intervention only in pilot support")
            value = _encode(release_info)
            if row["release"] is not None and row["release"] != value:
                raise ValueError("changed approved release")
            db.execute("UPDATE rounds SET release=? WHERE id=?", (value, round_id))
            prompt_state = (settlement.stage_speech(self.scenario, state, *inputs[:2])
                            if kind == "settlement" else state)
            return {a: self._prepare(db, round_id, "authorization", a, p,
                                     self._authorization_prompt(prompt_state, a, p, prompt))
                    for a, p in packets.items()}

    def _authorization_prompt(self, state, actor, packet, prompt_fn):
        prompt = prompt_fn(packet)
        if self.ruthless_npcs and actor != self.identity["player"]:
            prompt = doctrine.ruthless_authorization(prompt)
        if self.nonterminal_refusal:
            prompt = cycle.refusal_authorization_prompt(packet, prompt)
        return self._actor_prompt(state, actor, packet, prompt)

    def _exchange(self, db, identity, digest):
        row = db.execute("SELECT * FROM exchanges WHERE id=?", (identity,)).fetchone()
        if not row or digest != row["digest"] or runner.digest(row["prompt"]) != digest:
            raise ValueError("unknown exchange or mismatched delivered prompt")
        return row

    def _simulation_plans(self, db, round_id):
        rows = db.execute("""SELECT e.actor, a.record FROM exchanges e
                JOIN advisory_events a ON a.round_id=e.round_id AND a.kind='simulation:'||e.id
                WHERE e.round_id=? AND e.phase='choice' AND e.status='accepted'""",
                          (round_id,)).fetchall()
        return {r["actor"]: _decode(r["record"]) for r in rows}

    def _simulation_choice_history(self, db, round_row, actor):
        rows = db.execute("""SELECT a.record, e.normalized, r.row AS admitted_row FROM exchanges e
                JOIN rounds r ON r.id=e.round_id
                JOIN advisory_events a ON a.round_id=e.round_id AND a.kind='simulation:'||e.id
                WHERE e.actor=? AND e.phase='choice' AND e.status='accepted'
                AND r.seq<? AND r.status IN ('admitted','declined')
                ORDER BY e.seq DESC""", (actor, round_row["seq"])).fetchall()
        records = [_decode(r["record"]) for r in rows]
        latest = ({**records[0], "active_unmodeled_intent": records[0]["mode"] == "model" and
                   _decode(rows[0]["normalized"])["intent"] is not None} if records else None)
        if latest and latest["active_unmodeled_intent"]:
            prior = _decode(rows[0]["admitted_row"])
            # Resolved exact native initiatives do not remain open-ended.
            if prior["kind"] == "settlement" and "undertaking" in prior["release"]["offer"] and (
                    prior["release"]["offer"]["initiator"] == actor
                    or actor in settlement.resolved_typed_actors(prior["window"], prior["choices"],
                                                              prior["proposal"], prior["release"]["offer"])):
                latest["active_unmodeled_intent"] = False
            elif prior["kind"] == "exact_batch" and any(
                    actor in item["offer"]["parties"] for item in prior["release"]["releases"]):
                latest["active_unmodeled_intent"] = False
            elif prior["kind"] == "unilateral" and any(
                    prior["release"]["actions"].get(actor, {}).get(k) for k in ("charter", "maintenance")):
                latest["active_unmodeled_intent"] = False
            elif prior["proposal"]["actors"][actor]["disposition"] == "blocked":
                latest["active_unmodeled_intent"] = False
        last_exception = next((r["minute"] for r in records if r["mode"] == "model"), None)
        deferred = self._deferred_objective(db, actor)
        if latest is not None and deferred is not None:
            # At most once per native boundary for the scheduled review.
            # New scoped material evidence may independently reopen it sooner.
            latest["deferred_revisit_minute"] = max(
                deferred["minute"], last_exception if last_exception is not None else deferred["minute"]
            ) + self.scenario["turn_minutes"]
        return latest, last_exception

    def _routine_speech(self, db, state, actor):
        # Exact last committed advance receipt, never an uncommitted or foreign delivery.
        row = db.execute("SELECT receipt FROM transitions WHERE kind='advance' ORDER BY seq DESC LIMIT 1").fetchone()
        if row is None:
            return ()
        receipt = _decode(row["receipt"])
        if receipt["after_minute"] != state["minute"]:
            return ()
        return tuple(item["id"] for item in receipt["native_receipt"].get("speech_dispositions", [])
                     if item["recipient"] == actor and item.get("script_safe") is True
                     and item["consider_at_minute"] == state["minute"])

    def resolve_simulation(self, handle):
        """Route one exact exchange before transport; atomically journal script output.

        A deterministic result is neither a delivered prompt nor a model reply.
        Never substitute for an attempted/invalid inference. The saved route
        and independent response retain their original scope and source.
        """
        if not self.simulation_first:
            raise ValueError("simulation-first route unavailable")
        with self._tx() as db:
            state, _ = self._current(db)
            row = self._exchange(db, handle["id"], handle["digest"])
            round_row = self._round(db, row["round_id"], state)
            kind = "simulation:" + row["id"]
            saved = db.execute("SELECT record FROM advisory_events WHERE round_id=? AND kind=?",
                               (row["round_id"], kind)).fetchone()
            if saved:
                plan = _decode(saved["record"])
                if plan["mode"] == "script" and row["status"] == "accepted":
                    if row["raw_response"] != _encode(plan["response"]):
                        raise ValueError("altered scripted response")
                    return {**plan, "normalized": _decode(row["normalized"])}
                if plan["mode"] != "model" or row["status"] != "prepared":
                    raise ValueError("simulation exchange already attempted; preserve receipt")
                return plan
            if row["status"] != "prepared":
                raise ValueError("cannot replace attempted exchange with a script")
            phase, actor, packet = row["phase"], row["actor"], _decode(row["packet"])
            plans = self._simulation_plans(db, row["round_id"])
            window = choices = None
            if actor == self.identity["player"] or phase == "occurrence":
                plan = {"mode": "model", "reason": "Player/GM-owned interpretive exchange, not NPC policy authority."}
            elif phase == "choice":
                previous, last_exception = self._simulation_choice_history(db, round_row, actor)
                plan = sf.choice(packet, observe(self.scenario, state, actor),
                                 self.scenario["turn_minutes"], previous, last_exception,
                                 routine_speech=self._routine_speech(db, state, actor))
            elif phase == "authorization":
                info = _decode(round_row["release"])
                own_plan = plans.get(actor)
                # For an off-window party, prior unmodeled deliberation is not
                # automatic approval. Current scoped exact contract policy may
                # decide only its own modeled authority.
                previous, _ = self._simulation_choice_history(db, round_row, actor)
                plan = sf.authorization(packet, observe(self.scenario, state, actor),
                                        own_plan, info["release"], previous=previous)
            elif phase == "referee":
                window = _decode(round_row["window"])
                choices = self._accepted(db, row["round_id"], "choice", window["packets"])
                response = sf.routine_review(packet, plans)
                plan = ({"mode": "script", "reason": "Complete known action set; native review still required.",
                         "response": response} if response is not None else
                        {"mode": "model", "reason": "Open-ended initiative or speech requires LLM GM interpretation."})
            elif phase == "draft":
                review_row = db.execute("SELECT id FROM exchanges WHERE round_id=? AND phase='referee'",
                                        (row["round_id"],)).fetchone()
                source = db.execute("SELECT record FROM advisory_events WHERE round_id=? AND kind=?",
                                    (row["round_id"], "simulation:" + review_row["id"])).fetchone()
                if source and _decode(source["record"])["mode"] == "script":
                    plan = {"mode": "script", "reason": "Exact known release; preserve any pending independent initiatives.",
                            "response": sf.routine_draft(packet["exchange"], plans, packet["review"])}
                else:
                    plan = {"mode": "model", "reason": "Independently interpreted interaction requires open-ended release review."}
            else:
                raise ValueError("unknown simulation exchange phase")
            plan = {**plan, "policy": sf.identity(), "packet_digest": runner.digest(packet),
                    "phase": phase, "actor": actor, "revision": runner.digest(state)}
            if plan["mode"] == "script":
                normalized = sf.validate_script(phase, packet, plan["response"], self.scenario, state,
                                               window=window, choices=choices)
                db.execute("""UPDATE exchanges SET status='accepted', raw_response=?, normalized=?
                    WHERE id=?""", (_encode(plan["response"]), _encode(normalized), row["id"]))
            self._advisory(db, row["round_id"], kind, plan)
            return {**plan, **({"normalized": normalized} if plan["mode"] == "script" else {})}

    def dispatch(self, identity, digest):
        """Persist an attempt before transport; uncertain attempts never resend automatically."""
        with self._tx() as db:
            state, _ = self._current(db)
            row = self._exchange(db, identity, digest)
            self._round(db, row["round_id"], state)
            if row["status"] != "prepared":
                raise ValueError("exchange already attempted; recover receipt instead")
            if self.simulation_first:
                route = db.execute("SELECT record FROM advisory_events WHERE round_id=? AND kind=?",
                                   (row["round_id"], "simulation:" + row["id"])).fetchone()
                if not route or _decode(route["record"])["mode"] != "model":
                    raise ValueError("Treatment C requires a recorded independent inference route")
            db.execute("UPDATE exchanges SET status='dispatching' WHERE id=?", (identity,))
            return row["prompt"]

    def acknowledge_delivery(self, identity, digest):
        """Host attests successful exact delivery; not a claim of model comprehension."""
        with self._tx() as db:
            state, _ = self._current(db)
            row = self._exchange(db, identity, digest)
            self._round(db, row["round_id"], state)
            if row["status"] not in ("dispatching", "delivered"):
                raise ValueError("delivery requires a recorded attempt")
            db.execute("UPDATE exchanges SET status='delivered' WHERE id=?", (identity,))

    def accept(self, identity, digest, response):
        """Only validated observable output is accepted; retain exact and normalized forms.

        Invalid output from an acknowledged delivery cannot be replaced by a
        different reply under the same exchange. The referee must reject the
        round and deliberately open a new one.
        """
        invalid = False
        diagnostic = None
        with self._tx() as db:
            state, _ = self._current(db)
            row = self._exchange(db, identity, digest)
            round_row = self._round(db, row["round_id"], state)
            if row["status"] == "accepted":
                if row["raw_response"] != _encode(response):
                    raise ValueError("accepted response cannot change")
                return _decode(row["normalized"])
            if row["status"] != "delivered":
                raise ValueError("response requires acknowledged exact delivery")
            packet = _decode(row["packet"])
            try:
                value = _encode(response)
                if row["phase"] == "choice":
                    if self.faction_dynamics and row["actor"] != self.identity["player"]:
                        assessment = afd.assess(self.scenario, state, row["actor"],
                                                player=self.identity["player"])
                        saved = db.execute(
                            "SELECT record FROM advisory_events WHERE round_id=? AND kind=?",
                            (row["round_id"], "afd:" + row["actor"])).fetchone()
                        expected_prompt = afd.augment_choice(self._choice_prompt(
                            db, state, row["actor"], packet), assessment,
                            ruthless=self.ruthless_npcs)
                        expected_record = {"assessment": assessment, "packet_id": packet["packet_id"],
                                           "prompt_digest": runner.digest(expected_prompt)}
                        if (not saved or saved["record"] != _encode(expected_record)
                                or row["prompt"] != expected_prompt
                                or row["digest"] != expected_record["prompt_digest"]):
                            raise ValueError("missing or altered AFD policy assessment")
                        normalized = afd.validate_response(packet, assessment, response)
                    else:
                        normalized = fd.validate_choice(packet, response)
                elif row["phase"] == "authorization":
                    normalized = settlement.validate_consent(packet, response)
                elif row["phase"] == "staff":
                    normalized = support.validate_staff(response)
                elif row["phase"] == "occurrence":
                    if packet != occurrence.packet(self.scenario, state):
                        raise ValueError("stale independent occurrence delivery")
                    normalized = occurrence.validate(self.scenario, packet, response)
                elif row["phase"] == "draft":
                    normalized = support.validate_draft(response)
                else:
                    window = _decode(round_row["window"])
                    choices = self._accepted(db, row["round_id"], "choice", window["packets"])
                    normalized = gm.review(self.scenario, state, window, choices, packet, response)
            except (ValueError, TypeError) as exc:
                # Do not persist arbitrary invalid model text/private reasoning.
                invalid = True
                if ((row["phase"] == "choice" and isinstance(exc, fd.ChoiceValidationError))
                        or (row["phase"] == "referee" and isinstance(exc, gm.ReviewValidationError))):
                    # Only the validator's trusted field names, counts and reasons
                    # reach the private run stop; never echo arbitrary response text.
                    diagnostic = str(exc)
                db.execute("UPDATE exchanges SET status='invalid_response' WHERE id=?", (identity,))
            else:
                db.execute("""UPDATE exchanges SET status='accepted', raw_response=?, normalized=?
                    WHERE id=?""", (value, _encode(normalized), identity))
        if invalid:
            raise ValueError("invalid delivered response; reject round before retry" +
                             (": " + diagnostic if diagnostic else ""))
        return normalized

    def request(self, handle, transport):
        """One actual transport invocation. A timeout leaves an uncertain receipt."""
        prompt = self.dispatch(handle["id"], handle["digest"])
        try:
            response = transport(prompt)
        except InvalidModelContent as exc:
            with self._tx() as db:
                state, _ = self._current(db)
                row = self._exchange(db, handle["id"], handle["digest"])
                self._round(db, row["round_id"], state)
                if self.pilot_support and ferry_process.enabled(self.scenario) and row["phase"] == "draft":
                    self._advisory(db, row["round_id"], "draft_invalid_content", {
                        "exchange_id": row["id"], "prompt_digest": row["digest"],
                        "diagnostic": exc.diagnostic})
                    db.execute("UPDATE exchanges SET status='invalid_response' WHERE id=?", (row["id"],))
            raise
        self.acknowledge_delivery(handle["id"], handle["digest"])
        return self.accept(handle["id"], handle["digest"], response)

    def receipt(self, identity, digest):
        with self._tx() as db:
            self._pending(db)
            row = self._exchange(db, identity, digest)
            disposition = db.execute("SELECT status FROM rounds WHERE id=?",
                                     (row["round_id"],)).fetchone()["status"]
            source = {}
            if self.simulation_first:
                route = db.execute("SELECT record FROM advisory_events WHERE round_id=? AND kind=?",
                                   (row["round_id"], "simulation:" + row["id"])).fetchone()
                if route:
                    source = {"decision_source": _decode(route["record"])["mode"]}
            return {"status": row["status"], "disposition": disposition, **source,
                    **({"response": _decode(row["raw_response"])}
                       if row["raw_response"] is not None else {})}

    def history(self, role, actor=None, *, limit=8):
        """Trusted host query, exact scope only; no private checkpoint binding in output."""
        actor = "" if actor is None else actor
        if role != self._role(actor) or type(limit) is not int or not 1 <= limit <= 32:
            raise ValueError("invalid role scope or history limit")
        with self._tx() as db:
            self._current(db)
            rows = db.execute("""SELECT e.*, r.status AS disposition FROM exchanges e
                JOIN rounds r ON r.id=e.round_id WHERE e.role=? AND e.actor=?
                AND e.status IN ('delivered','accepted','invalid_response') ORDER BY e.seq DESC LIMIT ?""",
                              (role, actor, limit)).fetchall()
            result = []
            for r in reversed(rows):
                source = {}
                if self.simulation_first:
                    route = db.execute("SELECT record FROM advisory_events WHERE round_id=? AND kind=?",
                                       (r["round_id"], "simulation:" + r["id"])).fetchone()
                    if route:
                        source = {"decision_source": _decode(route["record"])["mode"]}
                result.append({"phase": r["phase"], "prompt": r["prompt"], "status": r["status"],
                               "disposition": r["disposition"], **source,
                               **({"response": _decode(r["raw_response"])}
                                  if r["raw_response"] is not None else {})})
            return result

    def reject_round(self, round_id, reason):
        """Refusal/invalidity/uncertain delivery: preserve choices, never infer consent."""
        reason = text_field(reason, 400)
        with self._tx() as db:
            state, _ = self._current(db)
            self._round(db, round_id, state)
            db.execute("UPDATE rounds SET status='rejected', receipt=? WHERE id=?",
                       (_encode({"reason": reason}), round_id))

    def _stage(self, db, state, candidate, kind, receipt, *, round_id=None, row=None):
        runner.verify_checkpoint(self.scenario, candidate)
        native = {"before": runner.digest(state), "after": runner.digest(candidate),
                  "before_minute": state["minute"], "after_minute": candidate["minute"],
                  "requests_before": runner.digest(state["requests"]),
                  "requests_after": runner.digest(candidate["requests"]),
                  "new_requests": candidate["requests"][len(state["requests"]):],
                  "ledger_before": runner.digest(state["ledger"]),
                  "ledger_after": runner.digest(candidate["ledger"]),
                  "new_ledger": candidate["ledger"][len(state["ledger"]):],
                  "native_receipt": receipt}
        db.execute("UPDATE binding SET pending=?", (_encode({
            "kind": kind, "round_id": round_id, "row": row,
            "receipt": native, "candidate": candidate}),))
        return deepcopy(native)

    def stage_round(self, round_id, confirmation_id):
        """Replay exactly the journaled choices, GM proposal and consent; no arbitrary patch."""
        return self._stage_reviewed_round(round_id, confirmation_id, declined=False)

    def stage_declined_round(self, round_id, confirmation_id):
        """Settle only an exact reviewed refusal via the opted-in NR.1 path."""
        if not self.nonterminal_refusal:
            raise ValueError("NR.1 refusal continuation not enabled")
        return self._stage_reviewed_round(round_id, confirmation_id, declined=True)

    def _stage_reviewed_round(self, round_id, confirmation_id, *, declined):
        with self._tx() as db:
            state, _ = self._current(db)
            round_row = self._round(db, round_id, state)
            inputs = self._inputs(db, state, round_row)
            if round_row["release"] is None:
                raise ValueError("referee release not approved")
            release = _decode(round_row["release"])
            release.pop("intervention_reason", None)  # retained in private approved release
            packets, _ = self._authorization(state, inputs, **release)
            responses = self._accepted(db, round_id, "authorization", packets)
            window, choices, exchange, proposal = inputs
            row = {"window": window, "choices": choices, "exchange": exchange,
                   "proposal": proposal, **release, "responses": responses,
                   "confirmation_id": confirmation_id}
            if declined:
                row["kind"] = "declined_" + row["kind"]
            candidate, receipt, _, _ = cycle._resolve_round(self.scenario, state, row)
            return self._stage(db, state, candidate, "round", receipt, round_id=round_id, row=row)

    def _advance_inputs(self, db, state, opening):
        runner.verify_checkpoint(self.scenario, opening)
        if db.execute("SELECT 1 FROM rounds WHERE status='open'").fetchone():
            raise ValueError("settle open round before advance")
        rows = db.execute("""SELECT * FROM rounds WHERE minute=? AND status IN ('admitted','declined','occurrence')
            ORDER BY seq""", (state["minute"],)).fetchall()
        if not rows or rows[0]["revision"] != runner.digest(opening):
            raise ValueError("advance requires journaled month opening and resolved rounds")
        result = []
        for row in rows:
            event = _decode(row["row"])
            declined = event["kind"] in ("declined_unilateral", "declined_settlement")
            if (declined != (row["status"] == "declined")
                    or (declined and not self.nonterminal_refusal)
                    or ((event["kind"] == "occurrence") != (row["status"] == "occurrence"))
                    or (event["kind"] == "occurrence" and not ferry_process.occurrence_enabled(self.scenario))
                    or (event["kind"] == "exact_batch" and not self.exact_transactions)):
                raise ValueError("journaled refusal disposition or policy mismatch")
            result.append(event)
        return result

    def review_advance(self, opening, *, required_actors, response_windows, basis, ferry_manual=None, deferred_speech=None):
        with self._tx() as db:
            state, _ = self._current(db)
            rounds = self._advance_inputs(db, state, opening)
            try:
                review = cycle.review_advance(self.scenario, opening, rounds,
                                              required_actors=required_actors,
                                              response_windows=response_windows, basis=basis, ferry_manual=ferry_manual,
                                              deferred_speech=deferred_speech)
            except cycle.PendingDecisions as exc:
                if exc.revision != runner.digest(state):
                    raise ValueError("journaled pending-decision replay differs from checkpoint") from exc
                raise
            if review["resolved_revision"] != runner.digest(state):
                raise ValueError("journaled round replay differs from checkpoint")
            return review

    def stage_advance(self, opening, *, required_actors, response_windows, basis, advance_id, ferry_manual=None, deferred_speech=None):
        with self._tx() as db:
            state, _ = self._current(db)
            rounds = self._advance_inputs(db, state, opening)
            result = cycle.confirm_advance(self.scenario, opening, rounds,
                                           required_actors=required_actors,
                                           response_windows=response_windows, basis=basis,
                                           advance_id=advance_id, ferry_manual=ferry_manual, deferred_speech=deferred_speech)
            if runner.digest(result["resolved_checkpoint"]) != runner.digest(state):
                raise ValueError("journaled round replay differs from checkpoint")
            return self._stage(db, state, result["checkpoint"], "advance", result["review"])

    def _pending(self, db):
        state, binding = self._current(db, recover=True)
        pending = _decode(binding["pending"]) if binding["pending"] is not None else None
        revision = runner.digest(state)
        if pending is None:
            if revision != binding["revision"]:
                raise ValueError("unstaged native checkpoint change")
        else:
            receipt = pending["receipt"]
            runner.verify_checkpoint(self.scenario, pending["candidate"])
            if (receipt["before"] != binding["revision"]
                    or runner.digest(pending["candidate"]) != receipt["after"]
                    or revision not in (receipt["before"], receipt["after"])):
                raise ValueError("unmatched native transition; restore verified pair")
        return state, pending

    def pending_candidate(self):
        """Recover exact authorized detached candidate; never re-infer."""
        with self._tx() as db:
            _, pending = self._pending(db)
            return None if pending is None else deepcopy(pending["candidate"])

    def _settle(self, db, pending):
        receipt = pending["receipt"]
        status = "admitted"
        if pending["kind"] == "round":
            kind = pending["row"]["kind"]
            status = ("occurrence" if kind == "occurrence" else
                      "declined" if kind.startswith("declined_") else "admitted")
            db.execute("""UPDATE rounds SET status=?, row=?, receipt=? WHERE id=?""",
                       (status, _encode(pending["row"]), _encode(receipt), pending["round_id"]))
        db.execute("INSERT INTO transitions(kind,receipt) VALUES (?,?)",
                   (pending["kind"], _encode(receipt)))
        db.execute("UPDATE binding SET revision=?, pending=NULL", (receipt["after"],))
        return status

    def reconcile(self):
        """Recover a native write that succeeded before SQLite settlement."""
        with self._tx() as db:
            state, pending = self._pending(db)
            if pending is None:
                return "settled"
            receipt = pending["receipt"]
            if receipt["before"] != receipt["after"] == runner.digest(state):
                return self._settle(db, pending)
            return "pending"

    def commit_pending(self):
        """Explicit host commit of already reviewed native candidate, never a model action."""
        with self._tx() as db:
            state, pending = self._pending(db)
            if pending is None:
                return "settled"
            if runner.digest(state) != pending["receipt"]["after"]:
                runner.save(self.checkpoint, pending["candidate"])
                if runner.digest(self._state()) != pending["receipt"]["after"]:
                    raise ValueError("native save did not establish reviewed candidate")
            return self._settle(db, pending)

    def _settled_pair(self, db):
        state, _ = self._current(db)
        if db.execute("SELECT 1 FROM rounds WHERE status='open'").fetchone():
            raise ValueError("backup requires settled rounds")
        return state

    def backup(self, directory):
        """Verified private pair, only at a settled boundary; never overwrite."""
        directory = Path(directory)
        with self._tx() as db:
            state = self._settled_pair(db)
            directory.mkdir(mode=0o700)
            checkpoint, database = directory / "checkpoint.json", directory / "roles.sqlite"
            try:
                runner.save(checkpoint, state)
                _create_private(database)
                # Use a separate reader while this host transaction excludes writers.
                with closing(sqlite3.connect(self.database.as_uri() + "?mode=ro", uri=True)) as source:
                    with closing(sqlite3.connect(database)) as target:
                        source.backup(target)
                if runner.digest(self._state(checkpoint)) != runner.digest(state):
                    raise ValueError("backup checkpoint mismatch")
                with closing(sqlite3.connect(database)) as copy:
                    binding = copy.execute("SELECT identity,revision,pending FROM binding").fetchone()
                    if binding != (_encode(self.identity), runner.digest(state), None):
                        raise ValueError("backup journal binding mismatch")
            except BaseException:
                checkpoint.unlink(missing_ok=True)
                database.unlink(missing_ok=True)
                directory.rmdir()
                raise
        return directory

    def fork(self, directory, checkpoint, database, *, session_id):
        """Copy a verified settled pair into NEW paths and a distinct session."""
        directory = Path(directory)
        target = RoleHistory(self.scenario, checkpoint, database,
                             source_revision=self.identity["source_revision"],
                             session_id=session_id, player_actor=self.identity["player"],
                             pilot_support=self.pilot_support, faction_dynamics=self.faction_dynamics,
                             high_volatility=self.high_volatility, ruthless_npcs=self.ruthless_npcs,
                             nonterminal_refusal=self.nonterminal_refusal,
                             compact_context=self.compact_context, simulation_first=self.simulation_first,
                             exact_transactions=self.exact_transactions)
        if target.identity["session"] == self.identity["session"]:
            raise ValueError("fork requires distinct session identity")
        state = self._state(directory / "checkpoint.json")
        with closing(sqlite3.connect((directory / "roles.sqlite").resolve().as_uri()
                                     + "?mode=ro", uri=True)) as source:
            binding = source.execute("SELECT identity,revision,pending FROM binding").fetchone()
            if (binding != (_encode(self.identity), runner.digest(state), None)
                    or source.execute("SELECT 1 FROM rounds WHERE status='open'").fetchone()):
                raise ValueError("invalid or mismatched backup pair")
            _create_private(target.checkpoint)
            created_db = False
            try:
                _create_private(target.database)
                created_db = True
                runner.save(target.checkpoint, state)
                with closing(sqlite3.connect(target.database)) as copy:
                    source.backup(copy)
                with target._tx() as db:
                    db.execute("UPDATE binding SET identity=?", (_encode(target.identity),))
                    target._settled_pair(db)
            except BaseException:
                target.checkpoint.unlink(missing_ok=True)
                if created_db:
                    target.database.unlink(missing_ok=True)
                raise
        return target

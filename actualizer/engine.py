"""Finite deterministic reference semantics for Actualizer A1/A2, not AGE runtime."""
from collections import deque
from dataclasses import dataclass
import json


class ConfigError(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise ConfigError(message)


def fields(obj, required, optional=()):
    require(type(obj) is dict, "expected object")
    require(set(required) <= obj.keys() <= set(required) | set(optional),
            f"invalid fields: {list(obj)}; expected {required}, optional {optional}")


def member(value, domain):
    return any(type(value) is type(v) and value == v for v in domain)


def integer(value):
    return type(value) is int


@dataclass(frozen=True)
class State:
    time: int
    values: tuple


class Model:
    def __init__(self, config):
        fields(config, ("version", "id", "horizon", "domains", "initial", "actions", "events", "goal"),
               ("failure", "description"))
        require(integer(config["version"]) and config["version"] == 1, "unsupported version")
        require(type(config["id"]) is str and bool(config["id"]), "invalid id")
        require(integer(config["horizon"]) and config["horizon"] > 0, "invalid horizon")
        self.id = config["id"]
        self.horizon = config["horizon"]
        self.domains = config["domains"]
        require(type(self.domains) is dict and bool(self.domains), "missing domains")
        self.keys = tuple(sorted(self.domains))
        for k, d in self.domains.items():
            require(type(k) is str and bool(k) and k != "time", "invalid property id")
            require(type(d) is list and bool(d), f"invalid domain {k}")
            require(all(type(v) in (int, bool, str) and type(v) is type(d[0]) for v in d),
                    f"mixed or unsupported domain {k}")
            require(len(set(d)) == len(d), f"duplicate domain value {k}")
        require(type(config["initial"]) is dict and set(config["initial"]) == set(self.keys),
                "initial state must define exactly the domains")
        self.initial = self.state(0, config["initial"])
        self.goal = config["goal"]
        self.failure = config.get("failure", {"any": []})
        self.check_pred(self.goal)
        self.check_pred(self.failure)
        self.actions = {}
        require(type(config["actions"]) is list, "actions must be list")
        for a in config["actions"]:
            fields(a, ("id", "duration", "requires", "effects"), ("cost", "clue"))
            require(type(a["id"]) is str and bool(a["id"]) and a["id"] not in self.actions,
                    "invalid/duplicate action id")
            require(integer(a["duration"]) and a["duration"] > 0, "invalid duration")
            self.check_pred(a["requires"])
            self.check_effects(a["effects"])
            costs = a.get("cost", {})
            require(type(costs) is dict, "invalid cost map")
            for k, n in costs.items():
                d = self.domain(k)
                require(integer(d[0]) and min(d) >= 0 and integer(n) and n > 0, "invalid resource cost")
            require("clue" not in a or type(a["clue"]) is str, "invalid clue")
            self.actions[a["id"]] = a
        self.events = []
        require(type(config["events"]) is list, "events must be list")
        ids = set()
        for e in config["events"]:
            fields(e, ("id", "at", "requires", "effects"))
            require(type(e["id"]) is str and bool(e["id"]) and e["id"] not in ids,
                    "invalid/duplicate event id")
            ids.add(e["id"])
            require(integer(e["at"]) and 1 <= e["at"] <= self.horizon, "invalid event time")
            self.check_pred(e["requires"])
            self.check_effects(e["effects"])
            self.events.append(e)
        # Stable declaration order for events at the same time.
        self.events.sort(key=lambda e: e["at"])

    def domain(self, key):
        require(type(key) is str and key in self.domains, f"unknown property {key}")
        return self.domains[key]

    def state(self, time, values):
        require(integer(time) and 0 <= time <= self.horizon, "invalid time")
        for k in self.keys:
            require(member(values[k], self.domains[k]), f"out of domain: {k}={values[k]!r}")
        return State(time, tuple(values[k] for k in self.keys))

    def view(self, state):
        return dict(zip(self.keys, state.values))

    def check_pred(self, p):
        require(type(p) is dict and len(p) == 1, "invalid predicate")
        op, arg = next(iter(p.items()))
        if op in ("all", "any"):
            require(type(arg) is list, "all/any need list")
            for child in arg:
                self.check_pred(child)
        elif op == "not":
            self.check_pred(arg)
        elif op in ("eq", "ge", "le"):
            require(type(arg) is list and len(arg) == 2, "invalid comparison")
            k, value = arg
            d = self.domain(k)
            if op == "eq":
                require(member(value, d), f"invalid equality value for {k}")
            else:
                require(integer(d[0]) and integer(value), "numeric comparison requires integers")
        else:
            raise ConfigError(f"unknown predicate {op}")

    def pred(self, p, values):
        op, arg = next(iter(p.items()))
        if op == "all":
            return all(self.pred(c, values) for c in arg)
        if op == "any":
            return any(self.pred(c, values) for c in arg)
        if op == "not":
            return not self.pred(arg, values)
        k, v = arg
        if op == "eq":
            return type(values[k]) is type(v) and values[k] == v
        if op == "ge":
            return values[k] >= v
        return values[k] <= v

    def check_effects(self, effects):
        require(type(effects) is list, "effects must be list")
        for effect in effects:
            require(type(effect) is dict and len(effect) == 1, "invalid effect")
            op, arg = next(iter(effect.items()))
            require(op in ("set", "add") and type(arg) is list and len(arg) == 2,
                    "unknown or malformed effect")
            k, v = arg
            d = self.domain(k)
            require(member(v, d) if op == "set" else integer(d[0]) and integer(v),
                    f"invalid effect for {k}")

    def effects(self, values, effects):
        for effect in effects:
            op, (k, v) = next(iter(effect.items()))
            values[k] = v if op == "set" else values[k] + v
            require(member(values[k], self.domains[k]), f"effect out of domain: {k}")

    def status(self, state):
        values = self.view(state)
        if self.pred(self.failure, values):
            return "failure"
        if self.pred(self.goal, values):
            return "goal"
        return "failure" if state.time == self.horizon else "active"

    def available(self, state):
        if self.status(state) != "active":
            return []
        values = self.view(state)
        return [aid for aid, a in self.actions.items()
                if state.time + a["duration"] <= self.horizon
                and self.pred(a["requires"], values)
                and all(values[k] >= n and member(values[k] - n, self.domains[k])
                        for k, n in a.get("cost", {}).items())]

    def step(self, state, action_id):
        """Costs at start, completion effects before same-tick events, failure wins ties.
        Intermediate terminal events interrupt the action (costs remain spent).
        Predicates checked at start; no implicit recheck or free movement.
        """
        require(action_id in self.available(state), f"unavailable action {action_id}")
        a = self.actions[action_id]
        values = self.view(state)
        for k, n in a.get("cost", {}).items():
            values[k] -= n
        end = state.time + a["duration"]
        fired = []
        for t in range(state.time + 1, end + 1):
            if t == end:
                self.effects(values, a["effects"])
            for e in self.events:
                if e["at"] == t and self.pred(e["requires"], values):
                    self.effects(values, e["effects"])
                    fired.append(e["id"])
            result = self.state(t, values)
            if self.status(result) != "active":
                break
        return result, tuple(fired)

    def replay(self, actions):
        state = self.initial
        trace = []
        for aid in actions:
            state, events = self.step(state, aid)
            trace.append({"action": aid, "time": state.time, "state": self.view(state),
                          "events": list(events), "status": self.status(state)})
        return {"status": self.status(state), "trace": trace, "time": state.time,
                "state": self.view(state)}


def solve(model, max_states=100000):
    """BFS minimizes action count, not time. Finite exact search over declared state."""
    require(integer(max_states) and max_states > 0, "invalid search budget")
    initial = model.initial
    parents = {initial: None}
    frontier = deque([initial])
    expanded = 0
    while frontier:
        state = frontier.popleft()
        if model.status(state) == "goal":
            actions = []
            cursor = state
            while parents[cursor] is not None:
                cursor, aid = parents[cursor]
                actions.append(aid)
            actions.reverse()
            witness = model.replay(actions)
            require(witness["status"] == "goal" and witness["state"] == model.view(state)
                    and witness["time"] == state.time, "replay mismatch")
            return {"status": "witness", "actions": actions, "expanded": expanded,
                    "discovered": len(parents), "replay": witness}
        if model.status(state) != "active":
            continue
        if expanded >= max_states:
            return {"status": "unknown", "expanded": expanded, "discovered": len(parents)}
        expanded += 1
        for aid in model.available(state):
            successor, _ = model.step(state, aid)
            if successor not in parents:
                parents[successor] = (state, aid)
                frontier.append(successor)
    return {"status": "infeasible", "expanded": expanded, "discovered": len(parents)}


def load(path):
    with open(path, encoding="utf-8") as stream:
        return Model(json.load(stream))

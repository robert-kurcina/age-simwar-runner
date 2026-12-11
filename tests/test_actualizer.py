import copy
from pathlib import Path
import unittest

from actualizer.engine import Model, ConfigError, load, solve
from actualizer.analysis import analyze

FIXTURES = Path(__file__).resolve().parents[1] / "actualizer" / "fixtures"


def fixture(name):
    return load(FIXTURES / (name + ".json"))


def tiny():
    return {"version": 1, "id": "tiny", "horizon": 3,
            "domains": {"done": [False, True], "lost": [False, True],
                        "power": [0, 1]},
            "initial": {"done": False, "lost": False, "power": 1},
            "actions": [{"id": "finish", "duration": 2,
                         "requires": {"eq": ["done", False]},
                         "cost": {"power": 1},
                         "effects": [{"set": ["done", True]}]}],
            "events": [{"id": "loss", "at": 2,
                        "requires": {"not": {"eq": ["done", True]}},
                        "effects": [{"set": ["lost", True]}]}],
            "goal": {"eq": ["done", True]}}


class ActualizerTests(unittest.TestCase):
    def test_bird_witness_and_guard(self):
        m = fixture("bird")
        result = solve(m)
        self.assertEqual(result["status"], "witness")
        self.assertEqual(result["replay"]["state"]["snake"], "gone")
        self.assertEqual(result["replay"], m.replay(result["actions"]))
        s, _ = m.step(m.initial, "take_cage")
        self.assertNotIn("capture", m.available(s))
        with self.assertRaises(ConfigError):
            m.step(s, "capture")
        loss = m.replay(["take_cage", "drop_rod", "capture", "go_snake", "feed"])
        self.assertEqual(loss["status"], "failure")

    def test_order_and_budget(self):
        m = Model(tiny())
        s, events = m.step(m.initial, "finish")
        self.assertEqual(events, ())
        self.assertFalse(m.view(s)["lost"])
        self.assertEqual(m.view(s)["power"], 0)
        self.assertEqual(m.status(s), "goal")
        self.assertEqual(m.available(s), [])

    def test_intermediate_terminal_interrupt(self):
        cfg = tiny()
        cfg["events"][0]["at"] = 1
        cfg["failure"] = {"eq": ["lost", True]}
        m = Model(cfg)
        r = m.replay(["finish"])
        self.assertEqual(r["status"], "failure")
        self.assertEqual(r["time"], 1)
        self.assertFalse(r["state"]["done"])
        self.assertEqual(r["state"]["power"], 0)
        self.assertEqual(r["trace"][0]["events"], ["loss"])

    def test_failure_wins_tie_and_declared_event_order(self):
        cfg = tiny()
        cfg["events"] = [
            {"id": "first", "at": 2, "requires": {"all": []},
             "effects": [{"set": ["lost", True]}]},
            {"id": "second", "at": 2, "requires": {"eq": ["lost", True]},
             "effects": [{"set": ["lost", False]}]}]
        cfg["failure"] = {"eq": ["lost", False]}
        cfg["initial"]["lost"] = True
        m = Model(cfg)
        result = m.replay(["finish"])
        self.assertEqual(result["trace"][0]["events"], ["first", "second"])
        self.assertEqual(result["status"], "failure")
        self.assertTrue(result["state"]["done"])

    def test_unknown_vs_infeasible(self):
        m = fixture("bird")
        self.assertEqual(solve(m, 1)["status"], "unknown")
        self.assertEqual(analyze(m, 1)["status"], "unknown")
        cfg = tiny()
        cfg["initial"]["power"] = 0
        m = Model(cfg)
        self.assertEqual(solve(m)["status"], "infeasible")
        self.assertEqual(analyze(m)["dead_end_states"], 1)

    def test_invalid_configuration(self):
        for mutate in (
            lambda c: c["actions"][0].update(requires={"eq": ["missing", True]}),
            lambda c: c["actions"][0].update(requires={"bogus": []}),
            lambda c: c["actions"][0].update(effects=[{"set": ["power", 5]}]),
            lambda c: c["initial"].update(power=True),
            lambda c: c["actions"][0].update(duration=0),
            lambda c: c["actions"].append(copy.deepcopy(c["actions"][0])),
        ):
            cfg = tiny()
            mutate(cfg)
            with self.assertRaises(ConfigError):
                Model(cfg)

    def test_dynamic_domain_error_not_silently_pruned(self):
        cfg = tiny()
        cfg["actions"][0]["effects"] = [{"add": ["power", -1]}]
        with self.assertRaises(ConfigError):
            solve(Model(cfg))

    def test_harrow_original(self):
        m = fixture("harrow_point")
        result = solve(m)
        self.assertEqual(result["status"], "witness")
        self.assertEqual(result["replay"], m.replay(result["actions"]))
        clean = {"all": [{"eq": [key, False]} for key in
                         ("archive_lost", "researcher_lost", "major_incident")]}
        report = analyze(m, clean=clean)
        self.assertEqual(report["status"], "complete")
        self.assertEqual(report["earliest_goal_time"], 10)
        self.assertGreater(report["preferred_goal_states"], 0)
        self.assertTrue({f"L{i:02d}{suffix}" for i in range(1, 10)
                         for suffix in "ABC"} <= set(report["actions_on_preferred_routes"]))
        # A complete clean route with both charges spent.
        route = ["L01C", "L02A", "L04B", "L06C", "L07A", "L03B",
                 "receiver_off", "L05A", "L08C", "L09B"]
        replay = m.replay(route)
        self.assertEqual(replay["status"], "goal")
        self.assertEqual(replay["time"], 13)
        self.assertEqual(replay["state"]["energy"], 0)
        self.assertTrue(m.pred(clean, replay["state"]))

    def test_harrow_revised_timeout_and_abort(self):
        m = fixture("harrow_point_revised")
        s, _ = m.step(m.initial, "receiver_off")
        self.assertNotIn("L02A", m.available(s))
        self.assertNotIn("L05A", m.available(s))
        aborted = m.replay(["abort"])
        self.assertEqual(aborted["status"], "failure")
        self.assertTrue(aborted["state"]["withdrawn"])
        timed = m.replay(["wait"] * 15)
        self.assertEqual(timed["status"], "failure")
        self.assertTrue(timed["state"]["archive_lost"])
        self.assertTrue(timed["state"]["researcher_lost"])
        self.assertTrue(timed["state"]["major_incident"])
        self.assertEqual(m.replay(["wait"] * 15), timed)


if __name__ == "__main__":
    unittest.main()

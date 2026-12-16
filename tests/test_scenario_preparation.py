"""Legacy discovery and invocation adapter; implementation in strategic.tests.cases_scenario_preparation."""
import unittest

if __name__ == "__main__" and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from strategic.tests.cases_scenario_preparation import *  # re-export existing test cases and helpers
from strategic.tests import cases_scenario_preparation as _implementation


def __getattr__(name):
    return getattr(_implementation, name)


if __name__ == "__main__":
    unittest.main()

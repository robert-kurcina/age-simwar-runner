"""Legacy discovery and invocation adapter; implementation in narrative.tests.cases_native_mortality_qualification."""
import unittest

if __name__ == "__main__" and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from narrative.tests.cases_native_mortality_qualification import *  # re-export existing test cases and helpers
from narrative.tests import cases_native_mortality_qualification as _implementation


def __getattr__(name):
    return getattr(_implementation, name)


if __name__ == "__main__":
    unittest.main()

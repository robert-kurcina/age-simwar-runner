"""Discovery adapter; implementation in strategic.tests.cases_simulation_first."""
import unittest

if __name__ == "__main__" and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from strategic.tests.cases_simulation_first import SimulationFirstTests

if __name__ == "__main__":
    unittest.main()

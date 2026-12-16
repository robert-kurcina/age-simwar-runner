"""Legacy unittest discovery and invocation adapter for the Actualizer suite."""
import unittest

if __name__ == "__main__" and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from actualizer.tests.cases import ActualizerTests, FIXTURES, fixture, tiny

if __name__ == "__main__":
    unittest.main()

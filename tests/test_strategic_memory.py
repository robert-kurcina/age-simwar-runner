"""Root unittest discovery for Strategic-owned memory regression cases."""
import unittest

if __name__ == "__main__" and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from strategic.tests.cases_strategic_memory import StrategicMemoryTests


if __name__ == "__main__":
    unittest.main()

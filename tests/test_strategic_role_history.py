"""Root unittest discovery for Strategic-owned role journal regression cases."""
import unittest

if __name__ == "__main__" and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from strategic.tests.cases_strategic_role_history import StrategicRoleHistoryTests


if __name__ == "__main__":
    unittest.main()

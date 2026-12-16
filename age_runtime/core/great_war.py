"""Compatibility alias; implementation is in strategic.runtime.great_war."""
import sys
from strategic.runtime import great_war as _implementation

if __name__ == "__main__":
    _implementation.main()
else:
    sys.modules[__name__] = _implementation

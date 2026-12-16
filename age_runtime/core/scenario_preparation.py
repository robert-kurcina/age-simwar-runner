"""Compatibility alias; implementation is in strategic.runtime.scenario_preparation."""
import sys
from strategic.runtime import scenario_preparation as _implementation

if __name__ == "__main__":
    _implementation.main()
else:
    sys.modules[__name__] = _implementation

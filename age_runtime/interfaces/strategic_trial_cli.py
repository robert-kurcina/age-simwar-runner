"""Compatibility alias; implementation is in strategic.runtime.strategic_trial_cli."""
import sys
from strategic.runtime import strategic_trial_cli as _implementation

if __name__ == "__main__":
    _implementation.main()
else:
    sys.modules[__name__] = _implementation

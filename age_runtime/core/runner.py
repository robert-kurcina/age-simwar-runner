"""Compatibility alias; implementation is in strategic.runtime.runner."""
import sys
from strategic.runtime import runner as _implementation

if __name__ == "__main__":
    raise SystemExit(_implementation.main())
else:
    sys.modules[__name__] = _implementation

"""Compatibility alias; implementation is in strategic.runtime.strategic_agent_pilot."""
import sys
from strategic.runtime import strategic_agent_pilot as _implementation

if __name__ == "__main__":
    raise SystemExit(_implementation.main())
else:
    sys.modules[__name__] = _implementation

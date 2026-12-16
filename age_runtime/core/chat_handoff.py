"""Compatibility alias; implementation is in strategic.runtime.chat_handoff."""
import sys
from strategic.runtime import chat_handoff as _implementation

if __name__ == "__main__":
    raise SystemExit(_implementation.main())
else:
    sys.modules[__name__] = _implementation
